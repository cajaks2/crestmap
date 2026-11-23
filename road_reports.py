"""Short-lived, clearly labeled community road-condition reports."""

import datetime as dt
import hashlib
import math
import secrets
from collections import Counter

from comments import client_ip_from_headers, hash_ip, placeholder, strip_html, is_postgres
from geo_bounds import coordinates_in_region_bounds
from temperature import PRIORITY_POINTS, ROAD_POINTS


CATEGORIES = {
    "ice": "Black ice",
    "water": "Water across road",
    "snow": "Snow or slush",
    "debris": "Rock or debris",
    "accident": "Accident or crash",
    "other": "Other road hazard",
}
REPORT_ACTIONS = ("created", "thumbs_up", "thumbs_down", "owner_removed",
                  "auto_hidden", "admin_hidden", "admin_deleted")
ROAD_REPORT_ACTIONS_TOTAL = Counter()
MIN_DOWNVOTES_TO_HIDE = 3
MIN_NET_DOWNVOTES_TO_HIDE = 2
DURATIONS_HOURS = (2, 6, 12, 24, 48, 72)
OBSERVED_MINUTES_AGO = (0, 15, 30, 60, 120)
MAX_NOTE_LENGTH = 240
MAX_LOCATION_LENGTH = 80
MAX_ROAD_DISTANCE_MILES = 2.0


class RoadReportError(ValueError):
    def __init__(self, message, code="invalid_report"):
        super().__init__(message)
        self.code = code


def ensure_schema(conn):
    if is_postgres(conn):
        conn.execute("""
            CREATE TABLE IF NOT EXISTS road_reports (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                region TEXT NOT NULL,
                category TEXT NOT NULL,
                location_note TEXT,
                note TEXT,
                latitude DOUBLE PRECISION NOT NULL,
                longitude DOUBLE PRECISION NOT NULL,
                observed_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                duration_hours INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                ip_hash TEXT,
                delete_token_hash TEXT,
                user_agent TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS road_report_confirmations (
                report_id BIGINT NOT NULL REFERENCES road_reports(id) ON DELETE CASCADE,
                ip_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                vote INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (report_id, ip_hash)
            )
        """)
    else:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS road_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                region TEXT NOT NULL,
                category TEXT NOT NULL,
                location_note TEXT,
                note TEXT,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                observed_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                duration_hours INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                ip_hash TEXT,
                delete_token_hash TEXT,
                user_agent TEXT
            );
            CREATE TABLE IF NOT EXISTS road_report_confirmations (
                report_id INTEGER NOT NULL REFERENCES road_reports(id) ON DELETE CASCADE,
                ip_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                vote INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (report_id, ip_hash)
            );
        """)
    if is_postgres(conn):
        conn.execute("ALTER TABLE road_reports ADD COLUMN IF NOT EXISTS delete_token_hash TEXT")
        conn.execute("ALTER TABLE road_report_confirmations ADD COLUMN IF NOT EXISTS vote INTEGER NOT NULL DEFAULT 1")
    elif not any(row["name"] == "delete_token_hash" for row in conn.execute("PRAGMA table_info(road_reports)")):
        conn.execute("ALTER TABLE road_reports ADD COLUMN delete_token_hash TEXT")
    if not is_postgres(conn) and not any(
            row["name"] == "vote" for row in conn.execute("PRAGMA table_info(road_report_confirmations)")):
        conn.execute("ALTER TABLE road_report_confirmations ADD COLUMN vote INTEGER NOT NULL DEFAULT 1")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_road_reports_active ON road_reports(region, status, expires_at)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_road_reports_rate ON road_reports(ip_hash, created_at)")
    conn.commit()


def _now(now=None):
    return now or dt.datetime.now(dt.timezone.utc)


def _iso(value):
    return value.isoformat(timespec="seconds")


def _distance_miles(first_lat, first_lon, second_lat, second_lon):
    lat1, lat2 = math.radians(first_lat), math.radians(second_lat)
    dlat = lat2 - lat1
    dlon = math.radians(second_lon - first_lon)
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 3958.8 * 2 * math.asin(min(1, math.sqrt(a)))


def _check_location(region, latitude, longitude):
    if region not in ROAD_POINTS or not coordinates_in_region_bounds(latitude, longitude, region):
        raise RoadReportError("Choose a location within the selected map region.", "outside_region")
    samples = PRIORITY_POINTS.get(region, ()) + ROAD_POINTS[region]
    if not any(_distance_miles(latitude, longitude, lat, lon) <= MAX_ROAD_DISTANCE_MILES
               for _name, lat, lon in samples):
        raise RoadReportError("Place the pin near a mapped road.", "away_from_road")


def _rate_limit(conn, ip_hash, now):
    if not ip_hash:
        raise RoadReportError("Could not verify this submission. Please try again.", "missing_client")
    ph = placeholder(conn)
    for minutes, limit in ((10, 3), (24 * 60, 10)):
        since = _iso(now - dt.timedelta(minutes=minutes))
        row = conn.execute(
            f"SELECT COUNT(*) AS count FROM road_reports WHERE ip_hash = {ph} AND created_at >= {ph}",
            (ip_hash, since),
        ).fetchone()
        if int(dict(row)["count"]) >= limit:
            raise RoadReportError("Too many reports recently. Please try later.", "rate_limited")


def _clean_text(value, maximum):
    value = strip_html(value)
    if len(value) > maximum:
        raise RoadReportError(f"Text must be {maximum} characters or fewer.", "too_long")
    return value or None


def _public(row):
    row = dict(row)
    return {key: row[key] for key in (
        "id", "region", "category", "location_note", "note", "latitude", "longitude",
        "observed_at", "created_at", "expires_at", "duration_hours", "confirmation_count",
        "downvote_count",
    )}


def list_active_reports(conn, region, now=None):
    if region not in ROAD_POINTS:
        raise RoadReportError("Unknown region.", "invalid_region")
    ph = placeholder(conn)
    rows = conn.execute(f"""
        SELECT r.id, r.region, r.category, r.location_note, r.note, r.latitude, r.longitude,
               r.observed_at, r.created_at, r.expires_at, r.duration_hours,
               (SELECT COUNT(*) FROM road_report_confirmations c WHERE c.report_id = r.id AND c.vote = 1)
                   AS confirmation_count,
               (SELECT COUNT(*) FROM road_report_confirmations c WHERE c.report_id = r.id AND c.vote = -1)
                   AS downvote_count
        FROM road_reports r
        WHERE r.region = {ph} AND r.status = 'active' AND r.expires_at > {ph}
        ORDER BY r.created_at DESC LIMIT 200
    """, (region, _iso(_now(now)))).fetchall()
    return [_public(row) for row in rows]


def get_active_report(conn, region, report_id, now=None):
    """Return one public report for a share link while it remains active."""
    if region not in ROAD_POINTS or not str(report_id).isdigit():
        return None
    report_id = int(report_id)
    if not 0 < report_id <= 9223372036854775807:
        return None
    ph = placeholder(conn)
    row = conn.execute(f"""
        SELECT r.id, r.region, r.category, r.location_note, r.note, r.latitude, r.longitude,
               r.observed_at, r.created_at, r.expires_at, r.duration_hours,
               (SELECT COUNT(*) FROM road_report_confirmations c WHERE c.report_id = r.id AND c.vote = 1)
                   AS confirmation_count,
               (SELECT COUNT(*) FROM road_report_confirmations c WHERE c.report_id = r.id AND c.vote = -1)
                   AS downvote_count
        FROM road_reports r
        WHERE r.id = {ph} AND r.region = {ph} AND r.status = 'active' AND r.expires_at > {ph}
    """, (report_id, region, _iso(_now(now)))).fetchone()
    return _public(row) if row else None


def submit_report(conn, payload, headers, client_host="", now=None):
    if not isinstance(payload, dict):
        raise RoadReportError("JSON body must be an object.", "invalid_json")
    if str(payload.get("website") or "").strip():
        raise RoadReportError("Report rejected.", "honeypot")
    region = str(payload.get("region") or "").strip()
    category = str(payload.get("category") or "").strip()
    if category not in CATEGORIES:
        raise RoadReportError("Choose a road condition.", "invalid_category")
    try:
        latitude = float(payload.get("latitude"))
        longitude = float(payload.get("longitude"))
        duration = int(payload.get("duration_hours"))
        observed_minutes = int(payload.get("observed_minutes_ago", 0))
    except (TypeError, ValueError):
        raise RoadReportError("Choose a valid location and report time.", "invalid_fields") from None
    if not all(map(math.isfinite, (latitude, longitude))):
        raise RoadReportError("Choose a valid location.", "invalid_location")
    _check_location(region, latitude, longitude)
    if duration not in DURATIONS_HOURS or observed_minutes not in OBSERVED_MINUTES_AGO:
        raise RoadReportError("Choose an available report time and duration.", "invalid_duration")
    if observed_minutes >= duration * 60:
        raise RoadReportError("Choose a duration longer than the time since you saw it.", "invalid_duration")
    note = _clean_text(payload.get("note"), MAX_NOTE_LENGTH)
    location_note = _clean_text(payload.get("location_note"), MAX_LOCATION_LENGTH)
    user_agent = _clean_text(headers.get("user-agent"), 500)
    ip_hash = hash_ip(client_ip_from_headers(headers, client_host))
    created = _now(now)
    _rate_limit(conn, ip_hash, created)
    observed = created - dt.timedelta(minutes=observed_minutes)
    expires = observed + dt.timedelta(hours=duration)
    delete_token = secrets.token_urlsafe(32)
    delete_token_hash = hashlib.sha256(delete_token.encode("utf-8")).hexdigest()
    ph = placeholder(conn)
    params = (region, category, location_note, note, latitude, longitude,
              _iso(observed), _iso(created), _iso(expires), duration, ip_hash,
              delete_token_hash, user_agent)
    sql = f"""
        INSERT INTO road_reports (region, category, location_note, note, latitude, longitude,
            observed_at, created_at, expires_at, duration_hours, ip_hash, delete_token_hash, user_agent)
        VALUES ({', '.join([ph] * len(params))})
    """
    if is_postgres(conn):
        report_id = conn.execute(sql + " RETURNING id", params).fetchone()["id"]
    else:
        report_id = conn.execute(sql, params).lastrowid
    rows = list_active_reports(conn, region, now=created)
    return {**next(row for row in rows if row["id"] == report_id), "delete_token": delete_token}


def remove_report(conn, report_id, delete_token):
    """Remove a report from the public map with its one-time private owner key."""
    if not isinstance(delete_token, str) or len(delete_token) > 200:
        raise RoadReportError("This browser cannot remove that report.", "not_owner")
    token_hash = hashlib.sha256(delete_token.encode("utf-8")).hexdigest()
    ph = placeholder(conn)
    row = conn.execute(
        f"SELECT delete_token_hash, region, category FROM road_reports WHERE id = {ph} AND status = 'active'",
        (report_id,),
    ).fetchone()
    if not row or not row["delete_token_hash"] or not secrets.compare_digest(row["delete_token_hash"], token_hash):
        raise RoadReportError("This browser cannot remove that report.", "not_owner")
    conn.execute(
        f"UPDATE road_reports SET status = 'removed', location_note = NULL, note = NULL, "
        f"delete_token_hash = NULL WHERE id = {ph}", (report_id,),
    )
    return {"region": row["region"], "category": row["category"]}


def confirm_report(conn, report_id, headers, client_host="", now=None):
    return _vote_report(conn, report_id, headers, client_host, now, 1)


def flag_report(conn, report_id, headers, client_host="", now=None):
    return _vote_report(conn, report_id, headers, client_host, now, -1)


def _vote_report(conn, report_id, headers, client_host, now, vote):
    ip_hash = hash_ip(client_ip_from_headers(headers, client_host))
    if not ip_hash:
        raise RoadReportError("Could not verify this vote.", "missing_client")
    now = _now(now)
    ph = placeholder(conn)
    row = conn.execute(
        f"SELECT * FROM road_reports WHERE id = {ph} AND status = 'active' AND expires_at > {ph}"
        + (" FOR UPDATE" if is_postgres(conn) else ""),
        (report_id, _iso(now)),
    ).fetchone()
    if not row:
        raise RoadReportError("This report is no longer active.", "not_found")
    report = dict(row)
    if report["ip_hash"] == ip_hash:
        raise RoadReportError("You cannot vote on your own report.", "own_report")
    earlier = conn.execute(
        f"SELECT vote FROM road_report_confirmations WHERE report_id = {ph} AND ip_hash = {ph}",
        (report_id, ip_hash),
    ).fetchone()
    if earlier and earlier["vote"] == vote:
        code = "already_confirmed" if vote == 1 else "already_flagged"
        raise RoadReportError("You already gave this report that vote.", code)
    if earlier:
        conn.execute(
            f"UPDATE road_report_confirmations SET vote = {ph}, created_at = {ph} "
            f"WHERE report_id = {ph} AND ip_hash = {ph}",
            (vote, _iso(now), report_id, ip_hash),
        )
    else:
        conn.execute(
            f"INSERT INTO road_report_confirmations (report_id, ip_hash, created_at, vote) "
            f"VALUES ({ph}, {ph}, {ph}, {ph})",
            (report_id, ip_hash, _iso(now), vote),
        )
    if vote == 1:
        extended = min(now + dt.timedelta(hours=report["duration_hours"]),
                       dt.datetime.fromisoformat(report["created_at"])
                       + dt.timedelta(hours=max(48, report["duration_hours"])))
        if extended > dt.datetime.fromisoformat(report["expires_at"]):
            conn.execute(f"UPDATE road_reports SET expires_at = {ph} WHERE id = {ph}",
                         (_iso(extended), report_id))
    else:
        counts = conn.execute(
            f"SELECT SUM(CASE WHEN vote = 1 THEN 1 ELSE 0 END) AS upvotes, "
            f"SUM(CASE WHEN vote = -1 THEN 1 ELSE 0 END) AS downvotes "
            f"FROM road_report_confirmations WHERE report_id = {ph}", (report_id,),
        ).fetchone()
        upvotes, downvotes = int(counts["upvotes"] or 0), int(counts["downvotes"] or 0)
        if downvotes >= MIN_DOWNVOTES_TO_HIDE and downvotes - upvotes >= MIN_NET_DOWNVOTES_TO_HIDE:
            conn.execute(f"UPDATE road_reports SET status = 'hidden' WHERE id = {ph}", (report_id,))
            return {"id": report_id, "region": report["region"], "category": report["category"],
                    "confirmation_count": upvotes, "downvote_count": downvotes, "hidden": True}
    rows = list_active_reports(conn, report["region"], now=now)
    return next(row for row in rows if row["id"] == report_id)


def moderation_rows(conn, limit=100):
    rows = conn.execute("""
        SELECT r.*,
               (SELECT COUNT(*) FROM road_report_confirmations c WHERE c.report_id = r.id AND c.vote = 1)
                   AS confirmation_count,
               (SELECT COUNT(*) FROM road_report_confirmations c WHERE c.report_id = r.id AND c.vote = -1)
                   AS downvote_count
        FROM road_reports r ORDER BY r.created_at DESC LIMIT %s
    """ % int(limit)).fetchall()
    return [dict(row) for row in rows]


def hide_report(conn, report_id):
    ph = placeholder(conn)
    row = conn.execute(f"SELECT region, category FROM road_reports WHERE id = {ph} AND status = 'active'",
                       (report_id,)).fetchone()
    if not row:
        return None
    conn.execute(f"UPDATE road_reports SET status = 'hidden' WHERE id = {ph}", (report_id,))
    return {"region": row["region"], "category": row["category"]}


def delete_report_admin(conn, report_id):
    ph = placeholder(conn)
    row = conn.execute(f"SELECT region, category FROM road_reports WHERE id = {ph}",
                       (report_id,)).fetchone()
    if not row:
        return None
    conn.execute(f"DELETE FROM road_reports WHERE id = {ph}", (report_id,))
    return {"region": row["region"], "category": row["category"]}


def active_report_counts(conn, now=None):
    ph = placeholder(conn)
    rows = conn.execute(
        f"SELECT region, category, COUNT(*) AS count FROM road_reports "
        f"WHERE status = 'active' AND expires_at > {ph} GROUP BY region, category",
        (_iso(_now(now)),),
    ).fetchall()
    return {(row["region"], row["category"]): int(row["count"]) for row in rows}
