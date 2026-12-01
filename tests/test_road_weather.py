import datetime as dt
import io
import json
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

import app
import road_weather as weather
from app import WebSettings, create_app
from generate_live_map import build_html


NOW = 1788550000


def forecast_row(*, temperature=42.0, probability=70, rain=0.08, snow=0.0, freezing=2500,
                 freezing_unit="m"):
    times = [NOW + (index + 1) * 3600 for index in range(weather.FORECAST_HOURS)]
    return {
        "elevation": 1800,
        "hourly_units": {"temperature_2m": "°F", "rain": "inch", "snowfall": "inch",
                         "freezing_level_height": freezing_unit},
        "hourly": {
            "time": times,
            "temperature_2m": [temperature] * len(times),
            "precipitation_probability": [probability] * len(times),
            "rain": [rain] * len(times),
            "snowfall": [snow] * len(times),
            "freezing_level_height": [freezing] * len(times),
        },
    }


def forecast_payload(region="forest", **values):
    return [forecast_row(**values) for _ in weather.forecast_points(region)]


def setup_function():
    weather._cache.clear()
    weather._retry_after.clear()


def test_forecasts_classify_rain_snow_and_possible_ice():
    rain = weather.parse_forecasts(forecast_payload(rain=0.04), "forest", NOW)
    snow = weather.parse_forecasts(
        forecast_payload(temperature=32, rain=0, snow=0.08, freezing=1750), "forest", NOW
    )
    ice = weather.parse_forecasts(
        forecast_payload(temperature=31, rain=0, probability=55, freezing=1750), "forest", NOW
    )
    assert rain and {point["hazard"] for point in rain} == {"rain"}
    assert snow and {point["hazard"] for point in snow} == {"snow"}
    assert ice and {point["hazard"] for point in ice} == {"ice"}
    for point in (rain[0], snow[0], ice[0]):
        assert len(point["temperature_forecast"]) == weather.FORECAST_HOURS
        assert point["temperature_forecast"][0]["temperature_f"] in (42.0, 32.0, 31.0)
    assert rain[0]["starts_at"] == dt.datetime.fromtimestamp(NOW, dt.timezone.utc).isoformat()
    assert rain[0]["ends_at"] == dt.datetime.fromtimestamp(NOW + weather.FORECAST_HOURS * 3600, dt.timezone.utc).isoformat()
    assert rain[0]["periods"] == [{
        "starts_at": dt.datetime.fromtimestamp(NOW, dt.timezone.utc).isoformat(),
        "ends_at": dt.datetime.fromtimestamp(NOW + weather.FORECAST_HOURS * 3600, dt.timezone.utc).isoformat(),
    }]


def test_snow_requires_supported_road_conditions_in_same_hour():
    warm = weather.parse_forecasts(
        forecast_payload(temperature=49.9, rain=0.9, snow=0.47,
                         freezing=8661, freezing_unit="ft"), "forest", NOW
    )
    assert warm and {point["hazard"] for point in warm} == {"rain"}
    assert warm[0]["snow_inches"] == 0

    cold = weather.parse_forecasts(
        forecast_payload(temperature=36, rain=0, snow=0.08,
                         freezing=6600, freezing_unit="ft"), "forest", NOW
    )
    assert cold and {point["hazard"] for point in cold} == {"snow"}
    assert cold[0]["minimum_freezing_level_m"] == 2011.7


def test_snow_and_ice_conditions_must_overlap_precipitation_hour():
    payload = forecast_payload(temperature=50, rain=0, snow=0)
    for row in payload:
        row["hourly"]["snowfall"][0] = 0.08
        row["hourly"]["temperature_2m"][1] = 30
        row["hourly"]["freezing_level_height"][1] = 1700
        row["hourly"]["precipitation_probability"][1] = 0
    assert weather.parse_forecasts(payload, "forest", NOW) == []


def test_dry_forecasts_do_not_add_map_markers():
    points = weather.parse_forecasts(
        forecast_payload("malibu", probability=10, rain=0, snow=0), "malibu", NOW
    )
    assert points == []


def test_low_probability_modeled_rain_is_shown_as_possible():
    points = weather.parse_forecasts(
        forecast_payload("forest", probability=15, rain=0.01), "forest", NOW
    )
    assert points and {point["hazard"] for point in points} == {"rain_possible"}


def test_forecast_keeps_separate_rain_periods():
    payload = forecast_payload("malibu", probability=10, rain=0, snow=0)
    for row in payload:
        row["hourly"]["precipitation_probability"][1] = 70
        row["hourly"]["rain"][1] = 0.05
        row["hourly"]["precipitation_probability"][4] = 70
        row["hourly"]["rain"][4] = 0.05
    point = weather.parse_forecasts(payload, "malibu", NOW)[0]
    assert len(point["periods"]) == 2


def test_forecast_retains_recent_modeled_rain():
    payload = forecast_payload("malibu", probability=10, rain=0, snow=0)
    for row in payload:
        row["hourly"]["time"] = [NOW - 7200, NOW - 3600, NOW, NOW + 3600, NOW + 7200, NOW + 10800]
        row["hourly"]["precipitation_probability"][:2] = [80, 80]
        row["hourly"]["rain"][:2] = [0.1, 0.1]
    points = weather.parse_forecasts(payload, "malibu", NOW)
    assert points and {point["hazard"] for point in points} == {"rain_recent"}
    assert points[0]["temperature_forecast"][0]["valid_at"] == dt.datetime.fromtimestamp(
        NOW + 3600, dt.timezone.utc).isoformat()


def test_hourly_precipitation_timestamp_is_end_of_hour():
    payload = forecast_payload("forest", probability=10, rain=0, snow=0)
    for row in payload:
        row["hourly"]["time"][0] = NOW
        row["hourly"]["rain"][0] = 0.1
    point = weather.parse_forecasts(payload, "forest", NOW)[0]
    assert point["hazard"] == "rain_recent"
    assert point["starts_at"] == dt.datetime.fromtimestamp(NOW - 3600, dt.timezone.utc).isoformat()
    assert point["ends_at"] == dt.datetime.fromtimestamp(NOW, dt.timezone.utc).isoformat()


def test_alerts_are_filtered_to_region_and_weather_events():
    result = weather.parse_alerts({"features": [
        {"properties": {"id": "one", "event": "Winter Storm Warning", "areaDesc": "Los Angeles County", "severity": "Severe", "headline": "Heavy snow expected"}},
        {"properties": {"id": "two", "event": "Fire Weather Watch", "areaDesc": "San Diego County", "severity": "Moderate", "headline": "Elsewhere"}},
    ]}, "forest")
    assert [alert["event"] for alert in result] == ["Winter Storm Warning"]


def test_coastal_alerts_do_not_appear_on_forest_map():
    payload = {"features": [{"properties": {
        "id": "coast", "event": "Coastal Flood Advisory",
        "areaDesc": "Los Angeles County", "headline": "Minor coastal flooding",
    }}]}
    assert weather.parse_alerts(payload, "forest") == []
    assert [alert["event"] for alert in weather.parse_alerts(payload, "malibu")] == ["Coastal Flood Advisory"]


def test_current_coastal_advisory_precedes_upcoming_watch():
    now = dt.datetime.fromtimestamp(NOW, dt.timezone.utc)
    earlier = (now - dt.timedelta(hours=1)).isoformat()
    later = (now + dt.timedelta(days=2)).isoformat()
    ended = (now - dt.timedelta(minutes=1)).isoformat()
    payload = {"features": [
        {"properties": {"id": "watch", "event": "Coastal Flood Watch",
                        "areaDesc": "Malibu Coast; Los Angeles County Beaches", "severity": "Moderate",
                        "onset": later, "ends": (now + dt.timedelta(days=3)).isoformat()}},
        {"properties": {"id": "advisory", "event": "Coastal Flood Advisory",
                        "areaDesc": "Malibu Coast; Los Angeles County Beaches", "severity": "Minor",
                        "onset": earlier, "ends": later}},
        {"properties": {"id": "old", "event": "Coastal Flood Warning",
                        "areaDesc": "Malibu Coast; Los Angeles County Beaches", "onset": earlier, "ends": ended}},
    ]}
    alerts = weather.parse_alerts(payload, "malibu", now)
    assert [alert["id"] for alert in alerts] == ["advisory", "watch"]
    assert alerts[0]["onset"] == earlier
    assert alerts[0]["ends"] == later


def test_load_batches_forecasts_and_keeps_key_server_side(monkeypatch):
    calls = []
    def fetch(request, timeout):
        calls.append(request.full_url)
        if "api.weather.gov" in request.full_url:
            return io.BytesIO(b'{"features": []}')
        return io.BytesIO(json.dumps(forecast_payload()).encode())
    monkeypatch.setattr(weather.time, "time", lambda: NOW)
    monkeypatch.setattr(weather, "urlopen", fetch)
    monkeypatch.setenv("OPEN_METEO_API_KEY", "synthetic-key")
    result = weather.load_road_weather("forest")
    assert weather.load_road_weather("forest") == result
    open_meteo_url = urlsplit(calls[0])
    params = parse_qs(open_meteo_url.query)
    assert open_meteo_url.hostname == "customer-api.open-meteo.com"
    assert params["forecast_hours"] == [str(weather.FORECAST_HOURS + 1)]
    assert params["past_hours"] == [str(weather.RECENT_RAIN_HOURS)]
    assert "synthetic-key" not in json.dumps(result)
    assert len(calls) == 2


def test_endpoint_and_map_layer_menu(tmp_path, monkeypatch):
    result = {
        "region": "forest", "source": "NWS and Open-Meteo", "points": [], "alerts": [],
        "forecast_hours": 6, "fetched_at": dt.datetime.fromtimestamp(NOW, dt.timezone.utc).isoformat(),
    }
    monkeypatch.setattr(app, "load_road_weather", lambda region: result)
    with TestClient(create_app(WebSettings(database=tmp_path / "map.sqlite", base_path="/map"))) as client:
        response = client.get("/map/api/v1/road-weather?region=forest")
        assert response.status_code == 200
        assert response.json() == result
        assert response.headers["Cache-Control"] == "public, max-age=60"
    rendered = build_html([], "2026-09-06T10:00:00-07:00", 72, region="forest", base_path="/map")
    assert 'class="map-layer-menu"' in rendered
    assert '<details class="map-incident-key"><summary aria-label="Icon and color key">Icon &amp; color key</summary>' in rendered
    for label in ("Crash", "Hazard", "Closure", "Fire", "Medical aid", "Roadwork", "Other"):
        assert f"</span>{label}</span>" in rendered
    for label in ("Active CHP", "Reported WildWeb", "Cleared / archived"):
        assert label in rendered
    assert "Archived reports may simply be no longer listed" in rendered
    assert 'data-road-weather-layer-toggle' in rendered
    assert 'const endpoint = "/map/api/v1/road-weather"' in rendered
    assert "Rain · snow · ice by elevation" in rendered
    assert rendered.index('class="map-layer-menu"') > rendered.index('<main id="map">')
    header_menu = rendered[rendered.index('<details class="view-menu">'):rendered.index('</details></div>', rendered.index('<details class="view-menu">'))]
    assert "Air temperature" not in header_menu
    assert "Fire cameras" not in header_menu
    assert "Fire cameras" in rendered
    assert ".road-weather-label.is-rain span" in rendered
    assert ".road-weather-label.is-rain_recent span" in rendered
    assert '"RAIN?"' in rendered
    assert '"WET"' in rendered
    assert "recentAgeHours" in rendered
    assert "fadeProgress" in rendered
    assert "point.hazard.toUpperCase()" in rendered
    assert 'className: "road-weather-map-popup"' in rendered
    assert 'maxWidth: 280, offset: [0,-14]' in rendered
    assert "hazardWindow" in rendered
    assert '"Expected rain"' in rendered
    assert "Forecast checked through" in rendered
    assert "Modeled recent rainfall, not a rain-gauge" in rendered
    assert 'point.hazard === "rain_recent" ? recentDetail : forecastDetail' in rendered
    assert 'Hourly air temperature forecast' in rendered
    assert 'temperature_forecast' in rendered
    assert 'iconSize: [40,19], iconAnchor: [20,10]' in rendered
    assert 'document.createElement("button")' in rendered
    assert 'className = "road-weather-alert-details"' in rendered
    assert 'if (!enabled || inFlight || document.hidden) return;' in rendered
    assert 'window.setInterval(refresh, 15 * 60 * 1000);' in rendered
    assert 'window.addEventListener("online", refresh);' in rendered
    assert "Tap for details" in rendered
    assert "border-radius: 999px" in rendered
    assert 'start.getTime() <= now && now < end.getTime() ? "Now"' in rendered
    assert "bindTooltip(label" not in rendered
    assert "Hourly forecast guidance may shift" in rendered
    assert "if (popupOpen) return" in rendered
    assert 'marker.on("popupopen"' in rendered
    assert 'if (menu.open && !menu.contains(event.target))' in rendered
