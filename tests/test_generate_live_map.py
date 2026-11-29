import datetime as dt
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

import pytest

from generate_live_map import (
    MALIBU_OFFLINE_ROADS,
    build_about_html,
    build_history_html,
    build_html,
    build_summary_html,
    include_linked_incident,
    incident_embed_metadata,
    incident_location_lines,
    incident_status,
    is_motorcycle_crash,
    load_incident_by_key,
    load_incidents,
    summary_trend_bins,
)
from mile_markers import CREST_FRACTIONAL_POSTMILES, MILE_MARKERS
from incident_marker_icons import INCIDENT_MARKER_SVGS, ICON_SOURCE_NAMES
from scrape_chp_traffic import (
    connect_database,
    insert_observation,
    mark_cleared,
    upsert_active_event,
)
from serve_live_map import load_metric_status


def incident_row(event_key, status, latest_observed_at, incident_no):
    return {
        "event_key": event_key,
        "center": "LACC",
        "incident_date": "2026-05-31",
        "incident_no": incident_no,
        "observed_at": latest_observed_at,
        "updated_as_of": "5/31/2026 8:00 AM",
        "incident_time": "7:36 AM",
        "type": "Traffic Hazard" if status == "active" else "Disabled Vehicle",
        "location": "Angeles Forest Hwy",
        "location_desc": "Mile marker 12",
        "area": "Antelope Valley",
        "latitude": 34.31,
        "longitude": -118.12,
        "matched_keywords": "angeles forest",
        "details_hash": f"hash-{incident_no}",
        "detail_entries": [{"time": "7:37 AM", "entry_no": "0001", "text": f"{status} detail"}],
    }


def test_incident_icon_pack_has_valid_svg_for_each_map_category():
    assert ICON_SOURCE_NAMES == {
        "collision": "car_crash",
        "motorcycle": "Font Awesome Free motorcycle",
        "fatality": "hexagon",
        "sig_alert": "custom octagon alert",
        "hazard": "warning",
        "closure": "block",
        "fire": "local_fire_department",
        "medical": "medical_services",
        "roadwork": "construction",
        "other": "help",
    }
    for kind, svg in INCIDENT_MARKER_SVGS.items():
        root = ET.fromstring(svg)
        assert root.attrib["viewBox"] == "0 -960 960 960"
        assert root.attrib["fill"] == "currentColor"
        assert len(root.findall("path")) == (2 if kind in {"fatality", "sig_alert"} else 1)
        if kind == "sig_alert":
            assert root.findall("path")[1].attrib["d"] == "M440-730h80v320h-80Zm0 400h80v80h-80Z"
        if kind == "motorcycle":
            bike = root.find("g")
            assert bike is not None
            assert bike.attrib["transform"] == "translate(25 -610) scale(1.08)"
            transform = re.fullmatch(
                r"translate\(([-\d.]+) ([-\d.]+)\) scale\(([-\d.]+)\)",
                bike.attrib["transform"],
            )
            assert transform is not None
            left, top, scale = map(float, transform.groups())
            assert 0 < left and left + 640 * scale < 960
            assert -960 < top and top + 512 * scale < 0
            assert len(bike.findall("path")) == 1
            assert len(root.findall("path")) == 1
            badge = root.find("path").attrib["d"]
            assert badge.startswith("M680-480")
            assert badge[len("M680-480"):] in INCIDENT_MARKER_SVGS["collision"]


def test_incident_embed_metadata_uses_traffic_note_or_location_detail():
    incident = {
        "type": "SIG Alert",
        "location": "Angeles Forest Hwy / Big Tujunga Canyon Rd",
        "incident_date": "2026-11-08",
        "incident_time": "1:52 PM",
        "location_desc": "",
        "detail_entries": [
            {"section": "Unit Information", "text": "Unit At Scene"},
            {"section": "Detail Information", "text": "[2] NB AND SB LANES CLOSED DUE TO TC [Shared]"},
        ],
    }
    assert incident_embed_metadata(incident) == (
        "SIG Alert · Angeles Forest Hwy / Big Tujunga Canyon Rd",
        "CHP report from Nov 8, 2026 at 1:52 PM. NB AND SB LANES CLOSED DUE TO TC",
    )

    incident["detail_entries"] = [{"section": "Detail Information", "text": "Call 626-555-0100 for blocked lane"}]
    incident["location_desc"] = "Near mile marker 12"
    assert incident_embed_metadata(incident)[1].endswith("Near mile marker 12")

    incident.update({
        "type": "1182-Trfc Collision-No Inj",
        "location": "Mt Wilson Red Box Rd / Angeles Crest Hwy",
        "location_desc": "MT WILSON RED BOX JNO MM 2.00",
        "detail_entries": [{"section": "Detail Information", "text": "[10] 98-62 NEG BLOCKING"}],
    })
    assert incident_embed_metadata(incident) == (
        "Traffic collision — no injuries reported · Mt Wilson Red Box Rd / Angeles Crest Hwy",
        "CHP report from Nov 8, 2026 at 1:52 PM.",
    )


def test_mile_marker_snapshot_covers_crest_and_forest_corridors():
    crest_miles = [point[0] for point in MILE_MARKERS["crest"]]
    forest_miles = [point[0] for point in MILE_MARKERS["forest"]]
    big_tujunga_miles = [point[0] for point in MILE_MARKERS["big_tujunga"]]
    upper_big_tujunga_miles = [point[0] for point in MILE_MARKERS["upper_big_tujunga"]]
    glendora_mountain_miles = [point[0] for point in MILE_MARKERS["glendora_mountain"]]
    glendora_ridge_miles = [point[0] for point in MILE_MARKERS["glendora_ridge"]]
    highway_39_miles = [point[0] for point in MILE_MARKERS["highway_39"]]
    mount_baldy_miles = [point[0] for point in MILE_MARKERS["mount_baldy"]]

    assert crest_miles == list(range(25, 83))
    assert [round(point[0] * 10) for point in CREST_FRACTIONAL_POSTMILES] == [
        tenth for tenth in range(250, 821) if tenth % 10
    ]
    assert [point[0] for point in CREST_FRACTIONAL_POSTMILES if len(point) == 4] == [
        25.3, 25.4, 25.5, 25.6, 25.7, 25.8, 25.9,
    ]
    assert forest_miles == sorted(forest_miles)
    assert forest_miles[0] == 0.34
    assert forest_miles[-1] == 24.98
    assert 16.09 in forest_miles
    assert len(big_tujunga_miles) == 54
    assert (big_tujunga_miles[0], big_tujunga_miles[-1]) == (0.04, 9.94)
    assert len(upper_big_tujunga_miles) == 91
    assert (upper_big_tujunga_miles[0], upper_big_tujunga_miles[-1]) == (0.02, 9.0)
    assert 4.66 in upper_big_tujunga_miles
    assert 6.99 not in upper_big_tujunga_miles
    assert len(glendora_mountain_miles) == 99
    assert (glendora_mountain_miles[0], glendora_mountain_miles[-1]) == (0.16, 14.0)
    assert len(glendora_ridge_miles) == 100
    assert (glendora_ridge_miles[0], glendora_ridge_miles[-1]) == (0.16, 11.93)
    assert len(highway_39_miles) == 158
    assert (highway_39_miles[0], highway_39_miles[-1]) == (17.14, 38.4)
    assert len(mount_baldy_miles) == 54
    assert (mount_baldy_miles[0], mount_baldy_miles[-1]) == (0.42, 6.3)
    assert 5.18 not in mount_baldy_miles


def test_offline_malibu_basemap_covers_principal_corridors_with_small_local_geometry():
    assert set(MALIBU_OFFLINE_ROADS) == {
        "Pacific Coast Highway",
        "Topanga Canyon Boulevard",
        "Malibu Canyon / Las Virgenes",
        "Kanan Road",
        "Yerba Buena Road",
        "Little Sycamore Canyon Road",
        "Mulholland Highway",
        "Decker Road",
        "Encinal Canyon Road",
        "Latigo Canyon Road",
        "Tuna Canyon Road",
    }
    points = [point for lines in MALIBU_OFFLINE_ROADS.values() for line in lines for point in line]
    assert 140 <= len(points) <= 180
    assert all(33.98 <= latitude <= 34.35 for latitude, _ in points)
    assert all(-119.10 <= longitude <= -118.44 for _, longitude in points)


def test_load_incidents_returns_active_first_with_detail_entries(tmp_path):
    database = tmp_path / "chp.sqlite"
    conn = connect_database(database)
    now = dt.datetime.now().astimezone()
    active = incident_row("LACC|2026-05-31|0805", "active", now.isoformat(timespec="seconds"), "0805")
    cleared = incident_row(
        "LACC|2026-05-31|0801",
        "cleared",
        (now - dt.timedelta(minutes=5)).isoformat(timespec="seconds"),
        "0801",
    )

    upsert_active_event(conn, cleared)
    insert_observation(conn, cleared, "active")
    mark_cleared(conn, cleared, now.isoformat(timespec="seconds"))
    upsert_active_event(conn, active)
    insert_observation(conn, active, "active")
    conn.commit()
    conn.close()

    incidents = load_incidents(database, 72)

    assert [incident["event_key"] for incident in incidents] == [
        "LACC|2026-05-31|0805",
        "LACC|2026-05-31|0801",
    ]
    assert incidents[0]["status"] == "active"
    assert incidents[0]["detail_entries"] == active["detail_entries"]
    assert incidents[1]["status"] == "cleared"
    assert incidents[1]["detail_entries"] == cleared["detail_entries"]
    assert load_incident_by_key(database, cleared["event_key"])["detail_entries"] == cleared["detail_entries"]


def test_build_html_labels_wildweb_report_without_claiming_it_is_active_or_cleared(tmp_path):
    database = tmp_path / "wildweb.sqlite"
    conn = connect_database(database)
    row = incident_row(
        "wildweb|CAANCC|report-1",
        "reported",
        dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "CAANF-3487",
    )
    row.update(
        {
            "center": "CAANCC",
            "source": "wildweb",
            "source_event_id": "report-1",
            "source_status": "listed",
            "source_url": "https://www.wildwebe.net/incidents?dc_Name=CAANCC",
            "source_reported_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "status": "reported",
            "latitude": None,
            "longitude": None,
            "coordinate_confidence": "missing",
        }
    )
    upsert_active_event(conn, row)
    insert_observation(conn, row, "reported")
    conn.commit()
    conn.close()

    incidents = load_incidents(database, 72)
    html = build_html(incidents, dt.datetime.now().astimezone().isoformat(timespec="seconds"), 72, app_version="test")

    assert incidents[0]["status"] == "reported"
    assert incidents[0]["source"] == "wildweb"
    assert "1 WildWeb" not in html
    assert "0 active · 1 in 72h · 0 mapped" in html
    assert "Crestmap Forest Incidents (0 active CHP, 1 in 72h)" in html
    assert "reportedText" not in html
    assert '<span class="region-active-count" aria-label="0 active incidents">0</span>' in html
    assert "const reportedCount = Number(regionStatuses[region].reported_count || 0);" not in html
    assert '<span class="source-pill">${escapeHtml(sourceText)}</span>' in html
    assert 'listed: "Reported"' in html
    assert "No coordinates exposed by ${escapeHtml(sourceText)}" in html
    assert "function incidentDescription(incident)" in html
    assert "function incidentLocationLines(incident)" in html
    assert '<span class="incident-location-primary">${escapeHtml(locationLines.primary)}</span>' in html
    assert '<div class="detail-location-primary">${escapeHtml(locationLines.primary)}</div>' in html
    assert "<dt>Loc Desc</dt>" not in html
    assert "wildWebReportedVisualAge" not in html
    assert "--incident-age-saturation" not in html
    assert 'button.className = "incident"' in html
    assert 'data-wildweb-toggle' in html
    assert 'crestmap-wildweb-reports' in html
    assert 'displayedIncidents.forEach((incident) =>' in html
    assert '"medical":"<svg viewBox=\\"0 -960 960 960\\" fill=\\"currentColor\\"' in html
    assert 'fill="#c63735"' not in html
    assert ".incident-marker.is-cleared .incident-marker-core" in html
    assert "opacity: 0.88;" not in html


def test_incident_location_lines_prioritize_roads_for_chp_and_descriptions_for_wildweb():
    chp = {
        "source": "chp",
        "type": "Traffic Hazard",
        "location": "I210 W / Angeles Crest Hwy",
        "location_desc": "OFR",
    }
    wildweb = {
        "source": "wildweb",
        "type": "Miscellaneous",
        "location": "Angeles Forest Hwy MM 16.09",
        "location_desc": "PUBLIC ASSIST",
    }

    assert incident_location_lines(chp) == ("I210 W / Angeles Crest Hwy", "OFR")
    assert incident_location_lines(wildweb) == ("PUBLIC ASSIST", "Angeles Forest Hwy MM 16.09")


@pytest.mark.parametrize(
    ("incident", "expected"),
    [
        ({"type": "Motor Vehicle Accident", "location_desc": "MC DOWN"}, True),
        ({"type": "Traffic Collision", "detail_entries": [{"text": "VEH VS M/C"}]}, True),
        ({"type": "Motorcycle Accident"}, True),
        ({"type": "Medical Aid", "location_desc": "MC DOWN"}, False),
        ({"type": "Traffic Collision", "location_desc": "MCCALL ROAD"}, False),
        ({"type": "Traffic Collision", "detail_entries": [{"text": "CAR VS GUARDRAIL"}]}, False),
    ],
)
def test_motorcycle_crash_requires_crash_type_and_explicit_motorcycle_mention(incident, expected):
    assert is_motorcycle_crash(incident) is expected


def test_load_incidents_sorts_wildweb_by_source_report_time_not_poll_time(tmp_path):
    database = tmp_path / "recency.sqlite"
    conn = connect_database(database)
    now = dt.datetime.now().astimezone()

    old_active = incident_row(
        "LACC|old-active",
        "active",
        (now - dt.timedelta(hours=36)).isoformat(timespec="seconds"),
        "1000",
    )
    recent_cleared = incident_row(
        "LACC|recent-cleared",
        "cleared",
        (now - dt.timedelta(hours=1)).isoformat(timespec="seconds"),
        "1001",
    )
    polled_wildweb = incident_row(
        "wildweb|CAANCC|older-report",
        "reported",
        now.isoformat(timespec="seconds"),
        "CAANF-1002",
    )
    polled_wildweb.update(
        {
            "center": "CAANCC",
            "source": "wildweb",
            "source_event_id": "older-report",
            "source_status": "listed",
            "source_reported_at": (now - dt.timedelta(hours=12)).isoformat(timespec="seconds"),
            "status": "reported",
        }
    )

    for row, status in (
        (old_active, "active"),
        (recent_cleared, "active"),
        (polled_wildweb, "reported"),
    ):
        upsert_active_event(conn, row)
        insert_observation(conn, row, status)
    conn.execute(
        "UPDATE events SET status = 'cleared', cleared_at = ? WHERE event_key = ?",
        (recent_cleared["observed_at"], recent_cleared["event_key"]),
    )
    conn.commit()
    conn.close()

    incidents = load_incidents(database, 72)

    assert [incident["event_key"] for incident in incidents] == [
        old_active["event_key"],
        recent_cleared["event_key"],
        polled_wildweb["event_key"],
    ]


def test_archived_wildweb_uses_report_time_for_history_window_and_metrics(tmp_path):
    database = tmp_path / "wildweb-window.sqlite"
    conn = connect_database(database)
    now = dt.datetime.now().astimezone()
    for name, report_age, status in (
        ("old-archived", 120, "archived"),
        ("recent-archived", 12, "archived"),
        ("old-reported", 120, "reported"),
    ):
        row = incident_row(f"wildweb|CAANCC|{name}", status, now.isoformat(timespec="seconds"), name)
        row.update({
            "center": "CAANCC",
            "source": "wildweb",
            "source_event_id": name,
            "source_status": "listed",
            "source_reported_at": (now - dt.timedelta(hours=report_age)).isoformat(timespec="seconds"),
            "status": "reported",
        })
        upsert_active_event(conn, row)
        insert_observation(conn, row, "reported")
        if status == "archived":
            conn.execute(
                "UPDATE events SET status = 'archived', source_status = 'aged_out', cleared_at = ? WHERE event_key = ?",
                (now.isoformat(timespec="seconds"), row["event_key"]),
            )
    conn.commit()

    incidents = load_incidents(database, 72, conn=conn)
    metrics = load_metric_status(conn, 72)
    conn.close()

    assert {incident["source_event_id"] for incident in incidents} == {"recent-archived"}
    assert metrics["total_count"] == 1
    assert metrics["mapped_count"] == 1
    assert metrics["reported_count"] == 0


def test_wildweb_ages_to_archived_but_stays_in_selected_window(tmp_path):
    database = tmp_path / "wildweb-dedup.sqlite"
    conn = connect_database(database)
    now = dt.datetime.now().astimezone()
    for name, age, location in (
        ("original", 2, "ANGELES CREST HWY MM 33"),
        ("duplicate", 2, "  angeles  crest hwy mm 33 "),
        ("different-place", 2, "ANGELES CREST HWY MM 34"),
        ("stale", 30, "ANGELES CREST HWY MM 35"),
        ("expired", 2, "ANGELES CREST HWY MM 36"),
    ):
        row = incident_row(f"wildweb|CAANCC|{name}", "reported", now.isoformat(timespec="seconds"), name)
        row.update({
            "center": "CAANCC",
            "source": "wildweb",
            "source_event_id": name,
            "source_status": "listed",
            "status": "reported",
            "source_reported_at": (now - dt.timedelta(hours=age)).isoformat(timespec="seconds"),
            "type": "Miscellaneous",
            "location_desc": "ROAD HAZARD",
            "location": location,
        })
        upsert_active_event(conn, row)
        insert_observation(conn, row, "reported")
        if name == "expired":
            conn.execute(
                "UPDATE events SET first_seen = ? WHERE event_key = ?",
                ((now - dt.timedelta(hours=9)).isoformat(timespec="seconds"), row["event_key"]),
            )
    conn.commit()

    incidents = load_incidents(database, 72, conn=conn)
    metrics = load_metric_status(conn, 72)
    stored_count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    conn.close()

    assert {incident["source_event_id"] for incident in incidents} == {"original", "different-place", "stale", "expired"}
    assert {incident["source_event_id"] for incident in load_incidents(database, 24)} == {"original", "different-place", "expired"}
    expired = next(incident for incident in incidents if incident["source_event_id"] == "expired")
    assert expired["status"] == "archived"
    assert expired["source_status"] == "aged_out"
    assert load_incident_by_key(database, expired["event_key"])["status"] == "archived"
    assert metrics["reported_count"] == 3
    assert metrics["total_count"] == 4
    assert stored_count == 5


def test_chp_shared_detail_only_collapses_same_dispatch(tmp_path):
    database = tmp_path / "chp-dedup.sqlite"
    conn = connect_database(database)
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    for name, detail, location, latitude, incident_time in (
        ("original", "[1] VEHICLE BLOCKING THE RIGHT LANE", "Angeles Forest Hwy", 34.31, "7:36 AM"),
        ("duplicate", "[1] VEHICLE BLOCKING THE RIGHT LANE", " angeles  forest hwy ", 34.31, "7:46 AM"),
        ("different-detail", "[1] VEHICLE BLOCKING THE LEFT LANE", "Angeles Forest Hwy", 34.31, "7:36 AM"),
        ("different-place", "[1] VEHICLE BLOCKING THE RIGHT LANE", "Angeles Crest Hwy", 34.31, "7:36 AM"),
        ("different-coordinates", "[1] VEHICLE BLOCKING THE RIGHT LANE", "Angeles Forest Hwy", 34.40, "7:36 AM"),
        ("different-time", "[1] VEHICLE BLOCKING THE RIGHT LANE", "Angeles Forest Hwy", 34.31, "8:36 AM"),
    ):
        row = incident_row(f"LACC|2026-05-31|{name}", "active", now, name)
        row["location"] = location
        row["latitude"] = latitude
        row["incident_time"] = incident_time
        row["detail_entries"] = [{"section": "Detail Information", "time": "7:37 AM", "entry_no": "1", "text": detail}]
        upsert_active_event(conn, row)
        insert_observation(conn, row, "active")
    conn.commit()

    incidents = load_incidents(database, 72, conn=conn)
    metrics = load_metric_status(conn, 72)
    stored_count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    conn.close()

    assert {incident["incident_no"] for incident in incidents} == {
        "original", "different-detail", "different-place", "different-coordinates", "different-time"
    }
    assert metrics["active_count"] == 5
    assert metrics["total_count"] == 5
    assert stored_count == 6


def test_load_incident_by_key_finds_incident_outside_window(tmp_path):
    database = tmp_path / "chp.sqlite"
    conn = connect_database(database)
    old_seen = (dt.datetime.now().astimezone() - dt.timedelta(days=45)).isoformat(timespec="seconds")
    old = incident_row("LACC|2026-05-31|1883", "cleared", old_seen, "1883")

    upsert_active_event(conn, old)
    insert_observation(conn, old, "active")
    conn.execute(
        """
        UPDATE events
        SET status = 'cleared',
            first_seen = ?,
            last_seen = ?,
            cleared_at = ?,
            latest_observed_at = ?
        WHERE event_key = ?
        """,
        (old_seen, old_seen, old_seen, old_seen, old["event_key"]),
    )
    conn.commit()
    conn.close()

    assert load_incidents(database, 72) == []
    linked = load_incident_by_key(database, old["event_key"])
    incidents = include_linked_incident([], linked)

    assert linked["event_key"] == old["event_key"]
    assert linked["detail_entries"] == old["detail_entries"]
    assert incidents[0]["_linked_outside_window"] is True
    assert incident_status(incidents, 72)["total_count"] == 0


def test_build_html_does_not_count_linked_incident_in_window_total():
    current = incident_row("LACC|2026-05-31|0805", "cleared", "2026-05-31T08:00:00-07:00", "0805")
    linked = incident_row("LACC|2026-05-30|1883", "cleared", "2026-05-30T08:00:00-07:00", "1883")
    linked["_linked_outside_window"] = True

    html = build_html([linked, current], "2026-05-31T08:05:00-07:00", 72, app_version="test-1")

    assert "0 active · 1 in 72h · 1 mapped" in html
    assert "Linked" in html
    assert "Back to ${escapeHtml(formatRangeLabel(currentDataStatus.hours))}" in html


def test_build_html_adds_directional_alertcalifornia_camera_layer():
    html = build_html(
        [],
        "2026-09-02T10:00:00-07:00",
        72,
        region="malibu",
    )

    assert 'data-camera-layer-toggle' in html
    assert 'ALERTCalifornia cameras' in html
    assert 'document.querySelector("[data-camera-layer-toggle]")' in html
    assert 'id="camera-layer-toggle"' not in html
    assert "https://cameras.alertcalifornia.org/public-camera-data/all_cameras-v3.json" in html
    assert "function cameraFromFeature(feature)" in html
    assert "function offsetCollocatedCameras(cameraList)" in html
    assert "camera.display_offset_x = (index - (group.length - 1) / 2) * 28" in html
    assert "function cameraIcon(camera, selected = false)" in html
    assert '<circle class="camera-marker-center" cx="15" cy="15" r="8.2"' in html
    assert 'd="M15 1 21.5 13 15 10.5 8.5 13Z"' in html
    assert 'class="camera-marker-glyph"' in html
    assert "transform: rotate(var(--camera-bearing, 0deg))" in html
    assert "function cameraDisplayLatLng(camera)" in html
    assert "const displayPosition = cameraDisplayLatLng(camera)" in html
    assert "function cameraSectorLatLngs(camera)" in html
    assert 'pane: "cameraFov"' in html
    assert 'pane: "cameraMarkers"' in html
    assert "function selectCamera(camera, options = {})" in html
    assert "ALERTCalifornia | UC San Diego" in html
    assert "Open source" not in html
    assert 'class="camera-image-link" data-camera-image-link' in html
    assert 'class="camera-image-link" data-camera-image-link hidden' in html
    assert 'data-camera-image src=' not in html
    assert 'if (!selectedCamera || !cameraIsOnline(selectedCamera) || cameraImageRequest) return;' in html
    assert 'if (request.image.decode) await request.image.decode();' in html
    assert 'image.replaceWith(request.image);' in html
    assert 'Camera image could not load. Retrying automatically' in html
    assert 'title="Open full-size image"' in html
    assert "imageLink.href = refreshedImageUrl;" in html
    assert 'id="camera-lightbox"' in html
    assert "function openCameraLightbox(camera, imageUrl, trigger = null)" in html
    assert "function openMediaLightbox(" in html
    assert "function closeCameraLightbox()" in html
    assert 'data-camera-lightbox-video' in html
    assert '.camera-lightbox-video[hidden]' in html
    assert 'data-comment-media-open' in html
    assert 'data-media-kind="video"' in html
    assert 'data-media-kind="image"' in html
    assert 'window.crestmapTrack?.("comment_media_open"' in html
    assert "setupMediaLightbox();" in html
    assert "bindCameraImageLightbox(camera);" in html
    assert 'event.key === "Escape"' in html
    assert "appShell.inert = true" in html
    assert "Imagery is displayed without cropping or alteration." in html
    assert 'window.localStorage.setItem("crestmap-camera-layer"' in html
    assert "const cameraMetadataRefreshMs = 5 * 60 * 1000" in html
    assert 'cache: "no-store"' in html
    assert "function refreshCameraDataIfStale()" in html
    assert 'document.addEventListener("visibilitychange"' in html
    assert 'window.addEventListener("focus", refreshCameraDataIfStale)' in html
    assert 'url.searchParams.set("camera", camera.id)' in html
    assert 'url.searchParams.delete("camera")' in html
    assert "setupCameraLayer();" in html


def test_speed_camera_sites_are_separate_from_fire_cameras():
    malibu_html = build_html([], "2026-10-27T10:00:00-07:00", 72, region="malibu")
    forest_html = build_html([], "2026-10-27T10:00:00-07:00", 72, region="forest")

    assert 'data-speed-camera-layer-toggle' in malibu_html
    assert 'data-speed-camera-layer-toggle' in forest_html
    assert 'Los Angeles County programs' in forest_html
    assert 'Los Angeles County programs' in malibu_html
    assert 'const cameraEndpoint = "/api/v1/speed-cameras"' in forest_html
    assert "services.arcgis.com" not in forest_html
    assert 'malibuSites.forEach' in forest_html
    assert 'data-camera-layer-toggle' in malibu_html
    assert 'class="speed-camera-warning" d="M12 2 22 20H2Z"' in malibu_html
    assert 'class="speed-camera-glyph"' in malibu_html
    assert 'class="speed-camera-lens"' in malibu_html
    assert '.speed-camera-site.is-planned .speed-camera-warning { fill: #f7d04b; }' in malibu_html
    assert 'Approximate intersection; exact camera position is unpublished.' in malibu_html
    assert 'LADOT planned mounting point; installed position may differ.' in malibu_html
    assert 'Glendale: ${name}' in forest_html
    assert 'Proposed; activation unconfirmed' in forest_html
    assert "Approximate block from Glendale's impact report; exact camera position is unpublished." in forest_html
    assert 'glendaleSites.forEach' in forest_html
    assert 'glendaleSites.forEach' in malibu_html
    assert 'longBeachSites.forEach' in forest_html
    assert 'longBeachSites.forEach' in malibu_html
    assert 'Published corridor; activation varies' in forest_html
    assert 'const cameraEndpoint = "/api/v1/speed-cameras"' in malibu_html
    assert 'Enforces ${escapeHtml(direction)} traffic' in malibu_html
    assert '"crestmap-speed-camera-layer"' in malibu_html


def test_load_incidents_clears_out_of_bounds_coordinates(tmp_path):
    database = tmp_path / "chp.sqlite"
    conn = connect_database(database)
    row = incident_row(
        "LACC|2026-05-31|0805",
        "active",
        dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "0805",
    )
    row["latitude"] = 34.129
    row["longitude"] = -117.91

    upsert_active_event(conn, row)
    insert_observation(conn, row, "active")
    conn.commit()
    conn.close()

    incidents = load_incidents(database, 72)

    assert incidents[0]["latitude"] is None
    assert incidents[0]["longitude"] is None


def test_load_incidents_filters_to_forest_region_by_default(tmp_path):
    database = tmp_path / "chp.sqlite"
    conn = connect_database(database)
    forest = incident_row(
        "LACC|2026-05-31|0805",
        "active",
        dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "0805",
    )
    malibu = incident_row(
        "LACC|2026-05-31|0806",
        "active",
        dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "0806",
    )
    malibu.update(
        {
            "region": "malibu",
            "location": "Pacific Coast Hwy / Malibu Canyon Rd",
            "latitude": 34.035,
            "longitude": -118.68,
            "matched_keywords": "pacific coast hwy;malibu canyon",
        }
    )

    upsert_active_event(conn, forest)
    insert_observation(conn, forest, "active")
    upsert_active_event(conn, malibu)
    insert_observation(conn, malibu, "active")
    conn.commit()
    conn.close()

    forest_incidents = load_incidents(database, 72)
    malibu_incidents = load_incidents(database, 72, region="malibu")
    malicious_region_incidents = load_incidents(database, 72, region="malibu'; DROP TABLE events; --")

    assert [incident["event_key"] for incident in forest_incidents] == [forest["event_key"]]
    assert [incident["event_key"] for incident in malibu_incidents] == [malibu["event_key"]]
    assert [incident["event_key"] for incident in malicious_region_incidents] == [forest["event_key"]]
    assert malibu_incidents[0]["latitude"] == 34.035
    assert malibu_incidents[0]["longitude"] == -118.68


def test_stored_highway_incident_is_absent_from_forest_list_and_direct_link(tmp_path):
    database = tmp_path / "chp.sqlite"
    conn = connect_database(database)
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    highway = incident_row("LACC|2026-09-30|1230", "active", now, "1230")
    highway.update({
        "location": "I210 E / Sr2 S",
        "location_desc": "EB 210 TO SB2 CON",
        "latitude": 34.207547,
        "longitude": -118.217736,
        "matched_keywords": "sr2;sr 2",
    })
    forest = incident_row("LACC|2026-09-30|1231", "active", now, "1231")
    for row in (highway, forest):
        upsert_active_event(conn, row)
        insert_observation(conn, row, "active")
    conn.commit()
    conn.close()

    assert [row["event_key"] for row in load_incidents(database, 72)] == [forest["event_key"]]
    assert load_incident_by_key(database, highway["event_key"]) is None


def test_summary_uses_malibu_road_buckets_for_malibu_region():
    incidents = [
        {
            **incident_row("LACC|2026-05-31|0805", "cleared", "2026-05-31T08:00:00-07:00", "0805"),
            "region": "malibu",
            "type": "Trfc Collision-No Inj",
            "location": "Pacific Coast Hwy / Malibu Canyon Rd",
            "location_desc": "",
            "area": "West Valley",
            "latitude": 34.035,
            "longitude": -118.68,
        },
        {
            **incident_row("LACC|2026-05-31|0806", "cleared", "2026-05-31T08:00:00-07:00", "0806"),
            "region": "malibu",
            "type": "Trfc Collision-Unkn Inj",
            "location": "Topanga Canyon Blvd / Piuma Rd",
            "location_desc": "",
            "area": "West Valley",
            "latitude": 34.09,
            "longitude": -118.62,
        },
    ]
    summary_html = build_summary_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        region="malibu",
        filters={"type": "family:collision"},
    )

    assert "Crestmap Malibu Incidents" in summary_html
    assert "Pacific Coast Hwy" in summary_html
    assert "Topanga Canyon" in summary_html
    assert "Other forest roads" not in summary_html


def test_summary_trend_uses_weekly_and_monthly_bins_for_long_windows():
    generated_at = "2026-11-07T12:00:00-05:00"
    incidents = [
        {"incident_date": "2026-05-31"},
        {"incident_date": "2026-06-01"},
        {"incident_date": "2026-10-01"},
        {"incident_date": "2026-11-01"},
    ]
    mode, weekly, trimmed = summary_trend_bins(incidents, incidents, generated_at, 2160)
    assert mode == "week"
    assert not trimmed
    assert len(weekly) <= 14
    assert sum(item["count"] for item in weekly) == 2
    assert all(item["days"] > 0 for item in weekly)

    mode, monthly, trimmed = summary_trend_bins(incidents, incidents, generated_at, 8760)
    assert mode == "month"
    assert trimmed
    assert [item["label"] for item in monthly] == [
        "May 2026", "June 2026", "July 2026", "August 2026",
        "September 2026", "October 2026", "November 2026",
    ]
    assert [item["count"] for item in monthly] == [1, 1, 0, 0, 0, 1, 1]
    assert monthly[-1]["days"] < 8


def test_offline_snapshot_helpers_cover_cache_validation_failure_and_recovery():
    node = shutil.which("node")
    if not node:
        pytest.skip("node is required for client-side offline helper tests")
    rendered = build_html([], "2026-09-01T12:00:00-07:00", 72)
    match = re.search(
        r"// OFFLINE_DATA_HELPERS_START(?P<script>.*?)// OFFLINE_DATA_HELPERS_END",
        rendered,
        re.DOTALL,
    )
    assert match
    harness = match.group("script") + r"""
const assert = require("node:assert/strict");
const payload = { incidents: [{ event_key: "one" }], status: { hours: 72 } };
const record = incidentSnapshotRecord(payload, {
  region: "forest", hours: 72, savedAt: "2026-09-01T18:00:00Z"
});
assert.equal(record.key, "forest:72");
assert.equal(record.saved_at, "2026-09-01T18:00:00Z");
assert.equal(isUsableIncidentSnapshot(record, { region: "forest", hours: 72 }), true);
assert.equal(isUsableIncidentSnapshot(record, { region: "malibu", hours: 72 }), false);
assert.equal(incidentSnapshotRecord({ incidents: [] }, { region: "forest", hours: 72 }), null);
assert.deepEqual(
  connectionStateFor({ online: false, requestFailed: true, hasSnapshot: true }),
  { state: "offline", hasSnapshot: true }
);
assert.deepEqual(
  connectionStateFor({ online: true, checking: true, hasSnapshot: true }),
  { state: "reconnecting", hasSnapshot: true }
);
assert.deepEqual(
  connectionStateFor({ online: true, requestFailed: true, hasSnapshot: true }),
  { state: "unavailable", hasSnapshot: true }
);
assert.deepEqual(
  connectionStateFor({ online: true, requestFailed: false, hasSnapshot: true }),
  { state: "online", hasSnapshot: true }
);
"""
    subprocess.run([node, "-e", harness], check=True, capture_output=True, text=True)


def test_build_html_embeds_counts_and_escaped_incident_data():
    incidents = [
        {
            "event_key": "LACC|2026-05-31|0805",
            "incident_no": "0805",
            "incident_time": "7:36 AM",
            "type": "Traffic <Hazard>",
            "location": "Angeles Forest Hwy",
            "location_desc": "Mile marker 12",
            "area": "Antelope Valley",
            "status": "active",
            "first_seen": "2026-05-31T08:00:00-07:00",
            "last_seen": "2026-05-31T08:00:00-07:00",
            "cleared_at": None,
            "latitude": 34.31,
            "longitude": -118.12,
            "detail_entries": [
                {
                    "section": "Detail Information",
                    "time": "7:37 AM",
                    "entry_no": "0001",
                    "text": "Tow requested",
                },
                {
                    "section": "Unit Information",
                    "time": "7:39 AM",
                    "entry_no": "0002",
                    "text": "Unit Assigned",
                },
            ],
        },
        {
            "event_key": "LACC|2026-05-31|0801",
            "incident_no": "0801",
            "incident_time": "7:10 AM",
            "type": "Disabled Vehicle",
            "location": "Big Tujunga Canyon Rd",
            "location_desc": "",
            "area": "Altadena",
            "status": "cleared",
            "first_seen": "2026-05-31T07:15:00-07:00",
            "last_seen": "2026-05-31T07:25:00-07:00",
            "cleared_at": "2026-05-31T07:25:00-07:00",
            "latitude": None,
            "longitude": None,
            "detail_entries": [],
        },
    ]
    incidents[0]["comment_count"] = 2
    incidents[0]["media_count"] = 1

    html = build_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        base_path="/",
        public_url="https://crestmap.us/",
        region_statuses={
            "forest": {"active_count": 1},
            "malibu": {"active_count": 0},
        },
        app_version="test-1",
    )

    assert "Crestmap Forest Incidents (1 active CHP, 2 in 72h)" in html
    assert 'http-equiv="Cache-Control"' not in html
    assert '<meta name="description" content="Live and historical CHP traffic incidents and WildWeb dispatch reports' in html
    assert '<meta property="og:description" content="Live and historical CHP traffic incidents and WildWeb dispatch reports' in html
    assert '<meta name="robots" content="index,follow,max-image-preview:large">' in html
    assert '<link rel="canonical" href="https://crestmap.us/">' in html
    assert '<link rel="icon" href="https://crestmap.us/favicon.svg?active=1&amp;v=' in html
    assert '<meta property="og:title" content="Crestmap Forest Incidents (1 active CHP, 2 in 72h)">' in html
    assert '<meta property="og:image" content="https://crestmap.us/og-image.png">' in html
    assert '<meta property="og:image:type" content="image/png">' in html
    assert '<meta name="twitter:card" content="summary_large_image">' in html
    assert '<script type="application/ld+json">' in html
    assert "googletagmanager.com/gtag/js" not in html
    assert '"@type": "WebApplication"' in html
    assert '"applicationCategory": "MapApplication"' in html
    assert '"@type": "Dataset"' in html
    assert "Crestmap forest incident history" in html
    assert 'name="push_source" value="chp"' in html
    assert 'name="push_source" value="wildweb"' in html
    assert "WildWeb reports" in html
    assert 'const sources = selected("push_source")' in html
    assert "scrollbar-width: thin" in html
    assert "view-menu" in html
    assert 'header-archive-link' not in html
    assert '<span class="view-menu-label">Archive</span>' in html
    assert 'href="/summary?hours=72&amp;region=forest"' in html
    assert 'href="/history?hours=72&amp;region=forest"' in html
    assert 'id="incident-list-shell"' in html
    assert 'id="incident-search"' in html
    assert 'id="incident-list-handle"' in html
    assert 'placeholder="Road, place, type, or incident #"' in html
    assert "function applyIncidentSearch()" in html
    assert "function incidentMatchesSearch(incident, query)" in html
    assert "function syncIncidentMarkersToSearch" in html
    assert "syncIncidentMarkersToSearch(query);" in html
    assert "matchesSearch && layerAllowsMarker" in html
    assert "function incidentActivityHtml(incident)" in html
    assert 'class="incident-activity-item"' in html
    assert 'class="incident-activity-separator"' in html
    assert 'content: "Community";' in html
    assert 'border: 1px solid #c99a42;' in html
    assert 'background: #fff8e8;' in html
    assert "updateIncidentActivity(incident, comments);" in html
    assert ".incident[hidden] {\n      display: none !important;" in html
    assert 'bindListDrag(listHandle)' in html
    assert "flex-basis: clamp(150px, 23svh, 200px)" in html
    assert "min-height: 150px" in html
    assert 'id="scroll-incidents"' in html
    assert 'id="scroll-incidents-top"' in html
    assert "has-more-below #scroll-incidents" in html
    assert "show-scroll-to-top #scroll-incidents-top" in html
    assert "function updateListScrollCue" in html
    assert "function scrollIncidentListDown" in html
    assert "function scrollIncidentListToTop" in html
    assert 'id="map-sheet-close"' in html
    assert "Collapse details" not in html
    assert "data-default-view" in html
    assert "linked-pill" in html
    assert "This linked incident is outside the selected" in html
    assert "Loading linked incident…" in html
    assert "preserveMissingLinkedIncident: true" in html
    assert "height: 45svh" in html
    assert "bottom: max(32px, calc(env(safe-area-inset-bottom) + 22px))" in html
    assert '#app[data-map-sheet="expanded"] .mobile-map-toolbar' in html
    assert "function revealPoint" in html
    assert "map.panBy([p.x - x, p.y - y], {animate: true, duration: .28" in html
    assert "const targetY = Math.max" not in html
    assert "pointercancel" in html
    assert "selected-pill" not in html
    assert ".incident .incident-heading .source-pill" in html
    assert "background: #d4e6d5" in html
    assert "background: #dbe5d5" in html
    assert "#map.is-loading::after" not in html
    assert "#map.tiles-ready .leaflet-tile-pane" not in html
    assert 'id="region-switch-loading" class="region-switch-loading"' in html
    assert 'rememberRegionSwitch(targetRegion, label)' in html
    assert 'window.sessionStorage.removeItem("crestmap-region-switch-loading")' in html
    assert 'Math.max(0, 650 - (Date.now() - regionSwitchShownAt))' in html
    assert "data-share-incident" in html
    assert 'class="share-incident"' in html and ">Share</button>" in html
    assert 'typeof navigator.share === "function"' in html
    assert 'if (error?.name === "AbortError") return;' in html
    assert "navigator.clipboard.writeText" in html
    assert "function incidentUrl" in html
    assert 'scrollIncidentsButton?.addEventListener("click", scrollIncidentListDown)' in html
    assert '#scroll-incidents-top {\n      display: none;' in html
    assert 'const visibleIncidents = [...list.querySelectorAll(".incident")].filter((button) => !button.hidden);' in html
    assert 'scrollIncidentsTopButton.style.top = `${listTop + 7}px`' in html
    assert 'list.addEventListener("scroll", updateListScrollCue' in html
    assert "mask-image: linear-gradient(to bottom" in html
    assert "overscroll-behavior: contain" in html
    assert "background: #fbfcf8" in html
    assert "border-bottom: 1px solid #e2e6de" in html
    assert "align-items: center" in html
    assert "justify-content: center" in html
    assert '<details id="about-panel" class="about-panel" open>' not in html
    assert "<summary>About this map</summary>" not in html
    assert 'window.localStorage.getItem("chp-about-panel")' not in html
    assert 'window.localStorage.setItem("chp-about-panel"' not in html
    assert '<nav class="range-tabs" aria-label="History range">' in html
    assert '<nav class="view-tabs" aria-label="View navigation">' not in html
    assert '<nav class="region-tabs" aria-label="Region">' in html
    assert '<a class="region-tab is-active" href="/?hours=72&amp;region=forest" aria-current="page"><span>Forest</span><span class="region-active-count" aria-label="1 active incident">1</span></a>' in html
    assert '<a class="region-tab" href="/?hours=72&amp;region=malibu"><span>Malibu</span><span class="region-active-count" aria-label="0 active incidents">0</span></a>' in html
    assert "region-active-count" in html
    assert 'data-incident-layer-toggle' in html
    assert 'localStorage.getItem("crestmap-incident-layer")' in html
    assert "if (incidentLayerVisible || incident.event_key === revealedIncidentKey) marker.addTo(map)" in html
    assert "markers.size && !incidentLayerVisible && options.userInitiated" in html
    assert "eventKey === revealedIncidentKey" in html
    assert '<a class="range-tab is-active" href="?hours=72&amp;region=forest" aria-current="page">72h</a>' in html
    assert '<a class="range-tab" href="?hours=720&amp;region=forest">30d</a>' in html
    assert "1 active · 2 in 72h · 1 mapped" in html
    assert 'Updated <time id="generated-at" datetime="2026-05-31T08:05:00-07:00">' in html
    assert "Online — data checked" in html
    assert "const initialDataStatus" in html
    assert '"region": "forest"' in html
    assert 'const statusEndpoint = "/status.json"' in html
    assert 'const incidentsEndpoint = "/incidents.json"' in html
    assert 'const currentRegion = "forest"' in html
    assert "let incidents = []" in html
    assert "initializeIncidentData()" in html
    assert 'url.searchParams.set("v", version)' in html
    assert "window.location.reload" not in html
    assert 'const appVersion = "test-1"' in html
    assert "reloadForAppVersion(latest.app_version)" in html
    assert 'reloadUrl.searchParams.set("app_version", latestVersion)' in html
    assert "window.location.replace(reloadUrl.href)" in html
    assert "Traffic <Hazard>" not in html
    assert "Traffic \\u003cHazard" not in html
    assert "function formatGeneratedAt" in html
    assert 'element.getAttribute("datetime")' in html
    assert "function setLastScrape" in html
    assert "function formatIncidentWhen" in html
    assert 'new URLSearchParams(window.location.search).get("incident")' in html
    assert 'url.searchParams.set("incident", incident.event_key)' in html
    assert 'url.searchParams.set("region", currentRegion)' in html
    assert "function ensureCurrentRegionUrl" in html
    assert "ensureCurrentRegionUrl();" in html
    assert "function updateIncidentUrl" in html
    assert "const linkedIncident = incidentFromUrl();" in html
    assert "const selectedIncident = linkedIncident;" in html
    assert "preservedIncident" not in html
    assert "mobileViewport.matches ? null : incidents[0]" not in html
    assert '!new URLSearchParams(window.location.search).has("incident")' in html
    assert "revealList: Boolean(linkedIncident)" in html
    assert "updateUrl: options.updateUrl !== false" in html
    assert "${escapeHtml(formatIncidentWhen(incident))}" in html
    assert "Detail Information" in html
    assert "Unit Information" in html
    assert "detail-subsection" in html
    assert ".detail-header {\n      display: block;" in html
    assert "justify-content: flex-start;\n      gap: 8px;\n      flex-wrap: wrap;\n      margin-top: 10px;" in html
    assert html.index("${detailEntries ?") < html.index("<h3>Comments</h3>")
    assert html.index("<h3>Comments</h3>") < html.index("${trailingEntries ?")
    assert "data-hidden-details-toggle" in html
    assert "const adminMode = false" in html

    aircraft_html = build_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        aircraft_tracking_enabled=True,
    )
    assert 'data-aircraft-layer-toggle' in aircraft_html
    assert "Rescue helicopters" in aircraft_html
    assert 'const aircraftEndpoint = "/api/v1/aircraft"' in aircraft_html
    assert "function fetchAircraftData" in aircraft_html
    assert "Mission not confirmed" not in aircraft_html
    assert 'viewBox="0 0 32 24"' in aircraft_html
    assert "&#128641;" not in aircraft_html
    assert 'className: "aircraft-map-popup"' in aircraft_html
    assert "offset: [0, -14]" in aircraft_html
    assert "const aircraftTrails = new Map()" in aircraft_html
    assert '.aircraft-marker.is-stale' in aircraft_html
    assert 'Number(aircraft.age_seconds || 0) > 300 ? " is-stale"' in aircraft_html
    assert "L.polyline(trailPoints" in aircraft_html
    assert "opacity: 0.42" in aircraft_html
    assert "smoothFactor: 1.25" in aircraft_html

    admin_html = build_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        admin_mode=True,
    )
    assert "const adminMode = true" in admin_html
    assert "Checking hidden..." in admin_html
    assert "No hidden details" in admin_html
    assert "Show hidden (${entries.length})" in admin_html
    assert "/api/v1/incidents" in admin_html
    assert "/admin/incidents" not in admin_html
    assert 'id="stale-notice"' in html
    assert 'id="stale-notice-text"' in html
    assert 'id="dismiss-stale-notice"' in html
    assert 'id="connection-status" data-state="online"' in html
    assert "Offline — showing data saved" in html
    assert "Reconnecting — showing data saved" in html
    assert "Crestmap unavailable — showing data saved" in html
    assert "no saved incident data for this view" in html
    assert 'window.addEventListener("offline"' in html
    assert 'window.addEventListener("online"' in html
    assert 'const INCIDENT_SNAPSHOT_DATABASE = "crestmap-offline-data"' in html
    assert "openIncidentSnapshotDatabase" in html
    assert "readIncidentSnapshot(context)" in html
    assert "saveIncidentSnapshot(payload" in html
    assert "initializeIncidentData();" in html
    assert "incident API returned an invalid snapshot" in html
    assert "renderOfflineBasemap();" in html
    assert 'map.createPane("offlineBasemap")' in html
    assert 'baseLayer.on("tileerror"' in html
    assert 'className: "offline-basemap-road"' in html
    assert 'const offlineRegionOutline = [[34.15,-118.36]' in html
    assert 'id="auto-refresh-enabled"' in html
    assert "Auto refresh" in html
    assert "refresh-options" not in html
    assert "chp-auto-refresh" in html
    assert "autoRefreshToggle.checked" in html
    assert "autoRefreshToggle.addEventListener" in html

    analytics_html = build_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        google_analytics_id="G-TEST123",
    )
    assert "Google tag (gtag.js)" in analytics_html
    assert "https://www.googletagmanager.com/gtag/js?id=G-TEST123" in analytics_html
    assert 'gtag(\'config\', "G-TEST123", common);' in analytics_html

    malibu_html = build_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        region="malibu",
    )
    assert "Crestmap Malibu Incidents" in malibu_html
    assert 'href="/summary?hours=72&amp;region=malibu"' in malibu_html
    assert 'const currentRegion = "malibu"' in malibu_html
    assert '"Pacific Coast Highway"' in malibu_html
    assert '"Malibu Canyon / Las Virgenes"' in malibu_html
    assert 'const offlineRegionOutline = [[33.99,-119.1]' in malibu_html
    assert "restoredMapView ? [restoredMapView.latitude, restoredMapView.longitude] : [34.09, -118.78]" in malibu_html
    assert "restoredMapView ? [restoredMapView.latitude, restoredMapView.longitude] : [34.32, -118.12]" not in malibu_html
    assert 'window.sessionStorage.setItem("crestmap-region-handoff"' in malibu_html
    assert 'map.on("dragstart", () => { manualPan = true; });' in malibu_html
    assert 'url.searchParams.set("region", targetRegion);' in malibu_html
    assert 'url.searchParams.delete("incident");' in malibu_html
    assert "Automatically reload when new incident data is available" in html
    assert "let dismissed = false" in html
    assert "async () =>" in html
    assert "fetch(url" in html
    assert "latest.version !== currentDataStatus.version" in html
    assert "await fetchIncidentData" in html
    assert "New incident data is available." in html
    assert "Background status checks are not confirming current data." in html
    assert "function setCheckedAt" in html
    assert 'dismissButton.addEventListener("click"' in html
    assert "function setupStaleRefresh" in html
    assert "healthAgeMs > 180000" in html
    assert 'document.addEventListener("visibilitychange"' in html
    assert 'window.addEventListener("pageshow"' in html
    assert "event.persisted" in html
    assert "function setupStaleRefresh" in html
    assert "refreshAfterResume" in html
    assert "lastResumeRefreshAt < 15000" in html
    assert "function focusedCommentFormFor" in html
    assert "preserveFocusedComment: true" in html
    assert "detailsPanel.dataset.selectedIncidentKey === incident.event_key" in html
    assert 'window.addEventListener("crestmap:detailclose"' in html
    assert "if (selectedCamera) clearCameraSelection();" in html
    assert 'marker.setZIndexOffset(incidentMarkerZIndexOffset(incident))' in html
    assert '<label class="comment-field">' in html
    assert 'Contact <span class="comment-field-hint">(optional, not public)</span>' in html
    assert 'placeholder="Email or phone"' in html
    assert "@media (max-width: 420px)" in html
    assert "function escapeHtml" in html
    assert "no map pin" in html
    assert "window.chpLiveMap" in html
    assert 'data-mile-markers-toggle' in html
    assert "const roadwayMileMarkers" in html
    assert "function renderMileMarkers" in html
    assert "if (!step) return points" in html
    assert "More detail as you zoom" in html
    assert "if (step === null) return" in html
    assert 'map.on("zoomend", renderMileMarkers)' in html
    assert 'pane: "mileMarkers"' in html
    assert 'big_tujunga: "BT"' in html
    assert 'upper_big_tujunga: "UBT"' in html
    assert 'glendora_mountain: "GMR"' in html
    assert 'glendora_ridge: "GRR"' in html
    assert 'highway_39: "SR39"' in html
    assert 'mount_baldy: "MB"' in html
    assert '${roadLabel} ${label}' in html
    assert ".mile-marker-content" in html
    assert ".mile-marker-content::before" not in html
    assert "font-size: 8px" in html
    assert "box-shadow: none" in html
    assert "Mileposts: Caltrans/LACPW" not in html
    assert "#map .leaflet-control-attribution" in html
    assert "bottom: max(32px, calc(env(safe-area-inset-bottom) + 22px))" in html
    assert "new ResizeObserver(measureToolbar)" in html
    assert "setupMileMarkerLayer();" in html
    assert 'id="locate-user"' in html
    assert 'aria-label="Show my location"' in html
    assert 'id="location-status"' in html
    assert "function setupUserLocation" in html
    assert "navigator.geolocation.watchPosition" in html
    assert "navigator.geolocation.clearWatch" in html
    assert 'window.localStorage.setItem("crestmap-location-tracking", "enabled")' not in html
    assert 'window.localStorage.getItem("crestmap-location-tracking") === "enabled"' not in html
    assert 'button.addEventListener("click", startLocationTracking)' in html
    assert "Restoring location tracking" not in html
    assert 'navigator.permissions.query({ name: "geolocation" })' in html
    assert 'permission.state !== "granted"' in html
    assert "if (firstFix && userLocationRequested)" in html
    assert "function pauseUserLocationFollowing" in html
    assert 'map.on("dragstart", pauseUserLocationFollowing)' in html
    assert 'map.on("dblclick", pauseUserLocationFollowing)' in html
    assert 'mapEl.addEventListener("wheel", pauseUserLocationFollowing' in html
    assert 'mapEl.addEventListener("touchmove", pauseUserLocationFollowing' in html
    assert "event.preventDefault();\n          pauseUserLocationFollowing();" in html
    assert "if (options.userInitiated) {\n        pauseUserLocationFollowing();" in html
    assert "userLocationMarker.setLatLng(coordinates)" in html
    assert "userAccuracyCircle.setRadius(accuracy)" in html
    assert "map.panTo(coordinates" in html
    assert 'pane: "userLocation"' in html
    assert "user-location-marker" in html
    assert "accuracy <= 5000" in html
    assert "map.flyTo(coordinates" in html
    assert "setupUserLocation();" in html
    assert "touch-action: none" in html
    assert "-webkit-tap-highlight-color: transparent" in html
    assert "svg.leaflet-zoom-animated" in html
    assert ".leaflet-zoom-anim .leaflet-zoom-animated" in html
    assert "transition: transform 0.25s cubic-bezier(0, 0, 0.25, 1)" in html
    assert "@media (max-width: 760px)" in html
    assert "padding: 8px 12px 8px;" in html
    assert ".view-menu {\n        display: block;" in html
    assert ".view-tabs {\n        display: none;" in html
    assert "flex-basis: clamp(150px, 23svh, 200px);" in html
    assert "height: 45svh;" in html
    assert "tap: true" in html
    assert "touchZoom: true" in html
    assert "doubleClickZoom: true" in html
    assert "keyboard: false" in html
    assert "preferCanvas: false" in html
    assert "scrollWheelZoom: !desktopPointer" in html
    assert "setupDesktopWheelZoom();" in html
    assert "if (event.ctrlKey) return;" in html
    assert "L.DomEvent.getWheelDelta(event)" in html
    assert "map.setZoomAround(wheelPoint, map.getZoom() + Math.sign(delta) * step, { animate: false });" in html
    assert "wheelDebounceTime: 15" in html
    assert "wheelPxPerZoomLevel: 12" in html
    assert "function setupTrackpadPinchZoom()" in html
    assert 'if (nativeGestureStartZoom !== null || !event.ctrlKey || !event.deltaY) return;' in html
    assert 'Math.max(0.75, Math.abs(delta) * 0.35)' in html
    assert 'mapEl.addEventListener("gesturestart"' in html
    assert 'mapEl.addEventListener("gesturechange"' in html
    assert "Math.log2(event.scale) * 3.5" in html
    assert 'capture: true, passive: false' in html
    assert "setupTrackpadPinchZoom();" in html
    assert "markerZoomAnimation: true" in html
    assert 'const compactMapRendering = window.matchMedia("(max-width: 1000px)").matches' in html
    assert "fadeAnimation: !compactMapRendering" in html
    assert "keepBuffer: compactMapRendering ? 3 : 8" in html
    assert "updateWhenIdle: compactMapRendering" in html
    assert "updateWhenZooming: !compactMapRendering" in html
    assert "function markerIcon" in html
    assert 'label.includes("1144-fatality") ? "fatality"' in html
    assert ': /sig\\s?alert/.test(label) ? "sig_alert"' in html
    assert ': incident.motorcycle_crash ? "motorcycle"' in html
    assert ': /collision|hit and run|motor vehicle accident|fatality/.test(label) ? "collision"' in html
    assert 'is-${category}' in html
    assert '"fatality":"<svg viewBox=\\"0 -960 960 960\\" fill=\\"currentColor\\"' in html
    assert 'M382-690h255v75H465v102h148v75H465v168h-83Z' in html
    assert '<span class="map-key-icon-item">' in html
    assert 'Fatality</span>' in html
    assert 'SIG Alert</span>' in html
    assert 'Motorcycle crash</span>' in html
    assert '"motorcycle":"<svg viewBox=\\"0 -960 960 960\\" fill=\\"currentColor\\"' in html
    assert '"fire":"<svg viewBox=\\"0 -960 960 960\\" fill=\\"currentColor\\"' in html
    assert 'fill="#c63735"' not in html
    assert 'width: 36px;' in html
    assert 'width: 26px;' in html
    assert 'class="incident-marker-core">${glyph}</span>' in html
    assert 'is-wildweb-aged-out' not in html
    assert 'is-wildweb-no-longer-listed' not in html
    assert "const size = 44;" in html
    assert "const size = selected ? 28 : 22" not in html
    assert "position: absolute;" in html
    assert "incident-marker-dot" in html
    assert ".incident-marker .incident-marker-dot { inset: 11px; }" not in html
    assert ".incident-marker:focus-visible { outline: 2px solid #245939; outline-offset: 2px; border-radius: 9px; }" in html
    assert ".incident-marker.is-selected .incident-marker-core" in html
    assert ".incident-marker.is-pulsing .incident-marker-dot::after" in html
    assert "@keyframes selected-marker-pulse" in html
    assert "selected ? \"is-selected\" : \"\"" in html
    assert "pulsing ? \"is-pulsing\" : \"\"" in html
    assert "selected && options.pulse" in html
    assert "function bindMarkerInteraction" in html
    assert "L.DomEvent.disableClickPropagation(element)" not in html
    assert 'L.DomEvent.on(element, "click dblclick contextmenu", L.DomEvent.stopPropagation)' in html
    assert 'L.DomEvent.on(element, "touchend", selectFromMarker)' in html
    assert 'L.DomEvent.on(element, "pointerup", selectFromMarker)' in html
    assert 'selectIncident(incident, { pan: false, revealDetails: true, pulse: true, userInitiated: true });' in html
    assert "L.marker([incident.latitude, incident.longitude]" in html
    assert "L.circleMarker" not in html
    assert "function setupDoubleTapZoom" in html
    assert "setupDoubleTapZoom();" in html
    assert "if (zoom < 11.5) return null;" in html
    assert "if (zoom < 12.5) return 5;" in html
    assert "if (zoom < 13.5) return 2;" in html
    assert "if (zoom < 14.5) return 1;" in html
    assert "if (zoom < 16) return 0.5;" in html
    assert "if (zoom < 17.5) return 0.2;" in html
    assert "if (zoom < 15) return 0.5;" in html
    assert "if (zoom < 16) return 0.25;" in html

    malibu_html = build_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        region="malibu",
    )
    assert 'data-mile-markers-toggle aria-pressed="true"' not in malibu_html
    assert "const roadwayMileMarkers = {};" in malibu_html

    summary_html = build_summary_html(incidents, "2026-05-31T08:05:00-07:00", 72)
    assert "Summary - Crestmap Forest Incidents" in summary_html
    assert "Busiest Roads" in summary_html
    assert "Incident Types" in summary_html
    assert "Incidents over Time" in summary_html
    assert "Time of Day" in summary_html
    assert "Fri, May 29</th><td>0" in summary_html
    assert "Sat, May 30</th><td>0" in summary_html
    assert "Sun, May 31" in summary_html
    assert 'class="summary-trend-mobile"' in summary_html
    assert "View exact period counts" in summary_html
    assert "Morning" in summary_html
    assert "2</strong><span>Matching incidents" in summary_html
    assert 'class="summary-filter-panel"' in summary_html
    assert 'class="ranked-list"' in summary_html
    assert 'class="ranked-row"' in summary_html
    assert 'class="bar-column"' not in summary_html
    assert 'placeholder="Search road, place, type, area, or incident #"' in summary_html
    assert '<span>Road</span><select class="filter" name="road">' in summary_html
    assert '<span>Type</span><select class="filter" name="type">' in summary_html
    assert '<span>Status</span><select class="filter" name="status">' in summary_html
    assert '<span>Map visibility</span><select class="filter" name="mapped">' in summary_html
    assert '<option value="family:collision">Traffic collisions / accidents</option>' in summary_html
    assert "Latest Matching Incidents" in summary_html
    assert "Show on map" in summary_html
    assert '<nav class="range-tabs" aria-label="History range">' in summary_html
    assert '<a class="range-tab is-active" href="?hours=72&amp;region=forest" aria-current="page">72h</a>' in summary_html
    assert '<a class="range-tab" href="?hours=2160&amp;region=forest">90d</a>' in summary_html
    assert '<a class="range-tab" href="?hours=8760&amp;region=forest">1y</a>' in summary_html
    assert '<nav class="view-tabs" aria-label="View navigation">' not in summary_html

    collision_incidents = [
        {**incidents[0], "type": "Trfc Collision-Unkn Inj", "event_key": "LACC|2026-05-31|0810"},
        {**incidents[1], "type": "Traffic Hazard", "event_key": "LACC|2026-05-31|0811"},
    ]
    filtered_summary_html = build_summary_html(
        collision_incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        filters={"type": "family:collision"},
    )
    assert "1 of 2 incidents" in filtered_summary_html
    assert '<option value="family:collision" selected>Traffic collisions / accidents</option>' in filtered_summary_html
    assert "Trfc Collision-Unkn Inj" in filtered_summary_html
    assert "<strong>Traffic Hazard</strong>" not in filtered_summary_html
    assert '<a class="range-tab is-active" href="?hours=72&amp;region=forest&amp;type=family%3Acollision" aria-current="page">72h</a>' in filtered_summary_html

    searched_summary_html = build_summary_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        filters={"q": "Angeles", "status": "active", "mapped": "mapped"},
    )
    assert "1 of 2 incidents" in searched_summary_html
    assert 'value="Angeles"' in searched_summary_html
    assert '<option value="active" selected>Active CHP</option>' in searched_summary_html
    assert '<option value="mapped" selected>Map pins only</option>' in searched_summary_html
    assert "Traffic &lt;Hazard&gt;" in searched_summary_html
    assert "<strong>Disabled Vehicle</strong>" not in searched_summary_html
    assert "q=Angeles&amp;status=active&amp;mapped=mapped" in searched_summary_html

    history_html = build_history_html(incidents, "2026-05-31T08:05:00-07:00", 72)
    assert "History - Crestmap Forest Incidents" in history_html
    assert "Search road, type, incident number" in history_html
    assert "2 of 2 results" in history_html
    assert '<select class="filter" name="road" aria-label="Road filter">' in history_html
    assert '<select class="filter" name="type" aria-label="Incident type filter">' in history_html
    assert '<select class="filter" name="status" aria-label="Status filter">' in history_html
    assert '<select class="filter" name="mapped" aria-label="Map pin filter">' in history_html
    assert "Apply filters" in history_html
    assert "Show on map" in history_html
    assert 'href="/?hours=72&amp;region=forest&amp;incident=LACC%7C2026-05-31%7C0805">Show on map</a>' in history_html
    assert '<nav class="range-tabs" aria-label="History range">' in history_html
    assert '<input type="hidden" name="region" value="forest">' in history_html
    assert '<a class="range-tab is-active" href="?hours=72&amp;region=forest" aria-current="page">72h</a>' in history_html
    assert '<nav class="view-tabs" aria-label="View navigation">' not in history_html

    filtered_history_html = build_history_html(
        incidents,
        "2026-05-31T08:05:00-07:00",
        72,
        filters={"status": "active", "mapped": "mapped"},
    )
    assert "1 of 2 results" in filtered_history_html
    assert "Traffic &lt;Hazard&gt;" in filtered_history_html
    assert "<strong>Disabled Vehicle</strong>" not in filtered_history_html
    assert '<option value="active" selected>Active CHP</option>' in filtered_history_html
    assert '<option value="mapped" selected>Mapped only</option>' in filtered_history_html

    about_html = build_about_html(incidents, "2026-05-31T08:05:00-07:00", 72)
    assert "About - Crestmap Forest Incidents" in about_html
    assert "What This Is" in about_html
    assert "Update Cadence" in about_html
    assert "CHP media XML feed" in about_html
    assert "Camera source" in about_html
    assert '<a href="https://cameras.alertcalifornia.org/" rel="noopener">ALERTCalifornia</a> | UC San Diego' in about_html
    assert "Air-temperature source" in about_html
    assert '<a href="https://open-meteo.com/" rel="noopener">Open-Meteo</a> elevation-adjusted model estimates and six-hour forecasts.' in about_html
    assert "Mile-marker sources" in about_html
    assert "https://postmile.dot.ca.gov/" in about_html
    assert "https://dpw.gis.lacounty.gov/dpw/rest/services/road/MapServer/0" in about_html
    assert '<a class="range-tab is-active" href="?hours=72&amp;region=forest" aria-current="page">72h</a>' in about_html
    assert '<nav class="view-tabs" aria-label="View navigation">' not in about_html
    assert "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" in html
    assert "basemaps.cartocdn.com/light_all" not in html
    assert "restoredMapView ? [restoredMapView.latitude, restoredMapView.longitude] : [34.32, -118.12]" in html
    assert 'function resetView()' in html
    assert 'id="reset-map-view"' not in html
    assert 'if (!restoredMapView && !new URLSearchParams(location.search).has("incident")' in html
    assert json.dumps(incidents, ensure_ascii=False) not in html


def test_incident_status_ignores_observation_timestamp_for_version():
    first = [
        {
            **incident_row("LACC|2026-05-31|0805", "active", "2026-05-31T08:00:00-07:00", "0805"),
            "status": "active",
            "latest_observed_at": "2026-05-31T08:00:00-07:00",
        }
    ]
    second = [dict(first[0], latest_observed_at="2026-05-31T08:01:00-07:00")]

    first_status = incident_status(first, 72)
    second_status = incident_status(second, 72)

    assert first_status["active_count"] == 1
    assert first_status["total_count"] == 1
    assert first_status["mapped_count"] == 1
    assert first_status["data_updated_at"] == "2026-05-31T08:00:00-07:00"
    assert first_status["version"] == second_status["version"]


def test_incident_status_changes_when_incident_content_changes():
    first = [
        {
            **incident_row("LACC|2026-05-31|0805", "active", "2026-05-31T08:00:00-07:00", "0805"),
            "status": "active",
            "latest_observed_at": "2026-05-31T08:00:00-07:00",
        }
    ]
    second = [dict(first[0], details_hash="new-detail-hash")]

    assert incident_status(first, 72)["version"] != incident_status(second, 72)["version"]
