"""A broad road-area freezing caution, separate from detected road ice."""

import datetime as dt
import math


CURRENT_MAX_AGE_SECONDS = 60 * 60
FORECAST_LOOKAHEAD_SECONDS = 6 * 60 * 60
RECENT_LOOKBACK_SECONDS = 48 * 60 * 60
FREEZING_F = 32


def _time(value):
    try:
        parsed = dt.datetime.fromisoformat(value)
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        return None


def freezing_caution(temperature_payload, now=None):
    """Use fresh road-location air temperatures; never claim pavement was measured."""
    now = now or dt.datetime.now(dt.timezone.utc)
    current = []
    recent = []
    forecast = []
    for point in temperature_payload.get("points", []):
        if not point.get("road") or point.get("kind") != "estimate":
            continue
        valid_at = _time(point.get("valid_at"))
        if valid_at is None or not -15 * 60 <= (now - valid_at).total_seconds() <= CURRENT_MAX_AGE_SECONDS:
            continue
        value = point.get("temperature_f")
        location = {"latitude": point.get("latitude"), "longitude": point.get("longitude")}
        if (isinstance(value, (int, float))
                and math.isfinite(value) and value <= FREEZING_F):
            current.append({"name": point["name"], "temperature_f": value,
                            "valid_at": valid_at.isoformat(), "kind": "modeled", **location})
        recent_hours = []
        for hour in point.get("recent_freezing", []):
            recent_at = _time(hour.get("valid_at"))
            recent_value = hour.get("temperature_f")
            if (recent_at is not None and isinstance(recent_value, (int, float))
                    and math.isfinite(recent_value) and recent_value <= FREEZING_F
                    and 0 <= (now - recent_at).total_seconds() <= RECENT_LOOKBACK_SECONDS):
                recent_hours.append((recent_at, recent_value))
        if recent_hours:
            most_recent = max(recent_hours, key=lambda item: item[0])
            recent.append({"name": point["name"], "temperature_f": most_recent[1],
                           "valid_at": most_recent[0].isoformat(), "kind": "recent", **location})
        for hour in point.get("forecast", []):
            valid_at = _time(hour.get("valid_at"))
            value = hour.get("temperature_f")
            if (valid_at is not None and isinstance(value, (int, float))
                    and math.isfinite(value) and value <= FREEZING_F
                    and 0 < (valid_at - now).total_seconds() <= FORECAST_LOOKAHEAD_SECONDS):
                forecast.append({"name": point["name"], "temperature_f": value,
                                 "valid_at": valid_at.isoformat(), "kind": "forecast", **location})
                break
    if current:
        selected = sorted(current, key=lambda point: point["temperature_f"])
        status = "current"
    elif recent:
        selected = sorted(recent, key=lambda point: point["valid_at"], reverse=True)
        status = "recent"
    elif forecast:
        selected = sorted(forecast, key=lambda point: point["valid_at"])
        status = "forecast"
    else:
        selected = []
        status = "none"
    forecast = sorted(forecast, key=lambda point: point["valid_at"])
    return {"region": temperature_payload.get("region"), "status": status,
            "count": len(selected), "points": selected,
            "forecast_points": forecast,
            "checked_at": now.isoformat(timespec="seconds")}
