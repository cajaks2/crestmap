"""Subtle road weather forecast overlay for the Leaflet map."""

import json


ROAD_WEATHER_CSS = """
    .road-weather-label { background: transparent; border: 0; }
    .road-weather-label span {
      display: flex; align-items: center; justify-content: center;
      box-sizing: border-box; width: 100%; height: 100%; padding: 2px 4px;
      border: 1px solid rgba(255,255,255,.96); border-radius: 5px; color: #fff;
      box-shadow: 0 0 0 1px currentColor, 0 1px 4px rgba(20,31,24,.28);
      font: 800 8px/11px -apple-system,BlinkMacSystemFont,sans-serif; letter-spacing: .04em;
      text-align: center; text-shadow: none;
    }
    .road-weather-label.is-rain { color: #337a96; }
    .road-weather-label.is-rain span { background: rgba(51,122,150,.92); }
    .road-weather-label.is-rain_possible { color: #628c9c; }
    .road-weather-label.is-rain_possible span { background: rgba(98,140,156,.82); }
    .road-weather-label.is-rain_recent { color: #788b91; }
    .road-weather-label.is-rain_recent span { background: rgba(120,139,145,.76); }
    .road-weather-label.is-snow { color: #6a67a0; }
    .road-weather-label.is-snow span { background: rgba(106,103,160,.94); }
    .road-weather-label.is-ice { color: #596b7d; }
    .road-weather-label.is-ice span { background: rgba(89,107,125,.94); }
    .road-weather-popup { color: #414940; font: 13px/1.55 -apple-system,BlinkMacSystemFont,sans-serif; }
    .road-weather-popup strong { color: #263122; font-size: 16px; }
    .road-weather-popup small { display: block; margin-top: 7px; max-width: 240px; }
    .road-weather-popup .temperature-popup__forecast { margin-top: 9px; }
    .road-weather-map-popup { position: absolute; padding-bottom: 10px; text-align: left; }
    .road-weather-map-popup .leaflet-popup-content-wrapper {
      background: #fbfcf8; border: 1px solid #c8cec3; border-radius: 10px;
      box-shadow: 0 4px 18px rgba(24,32,38,.22); padding: 1px;
    }
    .road-weather-map-popup .leaflet-popup-content { margin: 16px 24px 16px 16px; }
    .road-weather-map-popup .leaflet-popup-close-button {
      position: absolute; top: 5px; right: 6px; width: 24px; height: 24px;
      color: #596253; text-align: center; text-decoration: none; font: 20px/24px sans-serif;
    }
    .road-weather-map-popup .leaflet-popup-tip-container {
      position: absolute; bottom: 0; left: 50%; margin-left: -10px; width: 20px; height: 11px;
      overflow: hidden; pointer-events: none;
    }
    .road-weather-map-popup .leaflet-popup-tip {
      width: 12px; height: 12px; margin: -6px auto 0; transform: rotate(45deg);
      background: #fbfcf8; border: 1px solid #c8cec3;
    }
    .road-weather-alert-shell { display: flex; align-items: center; box-sizing: border-box;
      border: 1px solid #8796a2; border-radius: 9px; background: rgba(251,252,248,.96);
      color: #465767; box-shadow: 0 2px 8px rgba(24,32,38,.16); }
    .road-weather-alert-shell[hidden] { display: none; }
    .road-weather-alert { flex: 1; min-width: 0; height: 100%; padding: 0 8px; border: 0;
      background: transparent; color: inherit; cursor: pointer; text-align: left;
      font: 700 10px/14px -apple-system,BlinkMacSystemFont,sans-serif;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .road-weather-alert .nws-short, .road-weather-alert .nws-tiny { display: none; }
    #map.map-alert-compact .road-weather-alert .nws-long { display: none; }
    #map.map-alert-compact .road-weather-alert .nws-short { display: inline; }
    #map.map-alert-tiny .road-weather-alert .nws-short { display: none; }
    #map.map-alert-tiny .road-weather-alert .nws-tiny { display: inline; }
    .road-weather-alert-dismiss { flex: none; width: 30px; height: 30px; padding: 0; margin-right: 3px;
      border: 0; border-radius: 6px; background: transparent; color: #536977;
      cursor: pointer; font: 20px/30px sans-serif; }
    .road-weather-alert-dismiss:hover, .road-weather-alert-dismiss:focus-visible { background: #dfedf3; }
    .road-weather-alert-details {
      position: absolute; left: 56px; right: 56px; top: 54px; z-index: 1002;
      padding: 12px 14px; border: 1px solid rgba(56,74,62,.22); border-radius: 11px;
      background: rgba(251,252,248,.98); color: #414940; box-shadow: 0 6px 20px rgba(24,32,38,.2);
      font: 12px/1.45 -apple-system,BlinkMacSystemFont,sans-serif;
    }
    .road-weather-alert-details strong { display: block; padding-right: 22px; color: #263122; font-size: 14px; }
    .road-weather-alert-details span { display: block; margin-top: 4px; }
    .road-weather-alert-details button {
      position: absolute; top: 5px; right: 6px; width: 28px; height: 28px; padding: 0; border: 0;
      color: #596253; background: transparent; cursor: pointer; font: 20px/28px sans-serif;
    }
"""


def road_weather_script(endpoint):
    return ROAD_WEATHER_JS.replace("__ROAD_WEATHER_ENDPOINT__", json.dumps(endpoint))


ROAD_WEATHER_JS = r"""
    (() => {
      const endpoint = __ROAD_WEATHER_ENDPOINT__;
      const button = document.querySelector("[data-road-weather-layer-toggle]");
      if (!button) return;
      const pane = map.createPane("roadWeather");
      pane.style.zIndex = "440"; // Above temperatures and mile labels, below incidents and cameras.
      const layer = L.layerGroup().addTo(map);
      let enabled = true;
      try { enabled = localStorage.getItem("crestmap-road-weather") !== "hidden"; } catch (_) {}
      let state = "idle";
      let points = [];
      let alerts = [];
      let inFlight = false;
      let popupOpen = false;
      const dismissKey = `crestmap-nws-dismissed-v1-${currentRegion}`;
      let dismissedAlerts = null;
      try { dismissedAlerts = JSON.parse(localStorage.getItem(dismissKey) || 'null'); } catch (_) {}
      const alertShell = document.createElement("div");
      alertShell.className = "road-weather-alert-shell";
      alertShell.hidden = true;
      const alertBadge = document.createElement("button");
      alertBadge.type = "button";
      alertBadge.className = "road-weather-alert";
      alertBadge.setAttribute("aria-expanded", "false");
      const alertDismiss = document.createElement("button");
      alertDismiss.type = "button";
      alertDismiss.className = "road-weather-alert-dismiss";
      alertDismiss.setAttribute("aria-label", "Dismiss NWS weather alerts for six hours");
      alertDismiss.textContent = "×";
      alertShell.append(alertBadge, alertDismiss);
      map.getContainer().appendChild(alertShell);
      const alertDetails = document.createElement("div");
      alertDetails.className = "road-weather-alert-details";
      alertDetails.hidden = true;
      map.getContainer().appendChild(alertDetails);

      function closeAlertDetails() {
        alertDetails.hidden = true;
        alertBadge.setAttribute("aria-expanded", "false");
      }
      alertBadge.addEventListener("click", event => {
        event.stopPropagation();
        alertDetails.hidden = !alertDetails.hidden;
        alertBadge.setAttribute("aria-expanded", String(!alertDetails.hidden));
      });
      alertDismiss.addEventListener("click", event => {
        event.stopPropagation();
        dismissedAlerts = {events: alerts.map(alert => alert.event), until: Date.now() + 6 * 60 * 60 * 1000};
        try { localStorage.setItem(dismissKey, JSON.stringify(dismissedAlerts)); } catch (_) {}
        render();
      });
      alertDetails.addEventListener("click", event => {
        event.stopPropagation();
        if (event.target.closest("button")) closeAlertDetails();
      });
      document.addEventListener("click", closeAlertDetails);

      function description() {
        if (!enabled) return "Hidden from map";
        if (state === "loading") return "Checking recent + next 6 hours…";
        if (state === "error") return "Forecast unavailable · tap to retry";
        const counts = points.reduce((all, point) => { all[point.hazard] = (all[point.hazard] || 0) + 1; return all; }, {});
        const rainCount = (counts.rain || 0) + (counts.rain_possible || 0) + (counts.rain_recent || 0);
        const labels = [rainCount ? "Rain" : "", counts.snow ? "Snow" : "", counts.ice ? "Ice" : ""].filter(Boolean);
        return labels.length ? `${labels.join(" · ")} indicated along roads` : "No rain, snow, or ice indicated";
      }
      function updateButton() {
        button.classList.toggle("is-active", enabled);
        button.setAttribute("aria-pressed", String(enabled));
        const copy = button.querySelector(".view-menu-description");
        if (copy) copy.textContent = description();
      }
      function render() {
        if (popupOpen) return;
        layer.clearLayers();
        alertShell.hidden = true;
        closeAlertDetails();
        if (!enabled) {
          document.dispatchEvent(new Event("crestmap-road-weather-rendered"));
          return;
        }
        const visibleAlerts = alerts.filter(alert => !(dismissedAlerts
          && Number(dismissedAlerts.until) > Date.now()
          && dismissedAlerts.events?.includes(alert.event)));
        if (visibleAlerts.length) {
          const alert = visibleAlerts[0];
          const onset = alert.onset ? new Date(alert.onset) : new Date(NaN);
          const ends = alert.ends ? new Date(alert.ends) : new Date(NaN);
          const dateLabel = value => new Intl.DateTimeFormat([], {
            month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit'
          }).format(value);
          const upcoming = !Number.isNaN(onset.getTime()) && onset.getTime() > Date.now();
          const timing = upcoming ? `Starts ${dateLabel(onset)}` : 'In effect now';
          const endCopy = Number.isNaN(ends.getTime()) ? '' : ` · Through ${dateLabel(ends)}`;
          const shortEvent = alert.event.split(/\s+/).slice(-2).join(' ');
          alertBadge.innerHTML = `<span class="nws-long">NWS · ${escapeHtml(alert.event)}</span>`
            + `<span class="nws-short">${escapeHtml(shortEvent)}</span><span class="nws-tiny">NWS</span>`;
          alertBadge.title = `${alert.event} — ${timing}; tap for details`;
          alertBadge.setAttribute("aria-label", `${alert.event}. ${timing}. Tap for details.`);
          alertDetails.innerHTML = `<button type="button" aria-label="Close advisory details">×</button><strong>${escapeHtml(alert.event)}</strong><span>${escapeHtml(alert.headline)}</span><span>${escapeHtml(alert.area)} · ${escapeHtml(timing)}${escapeHtml(endCopy)}</span>`;
          alertShell.hidden = false;
        }
        const placed = [];
        const rank = { ice: 5, snow: 4, rain: 3, rain_possible: 2, rain_recent: 1 };
        [...points].sort((a, b) => rank[b.hazard] - rank[a.hazard]).forEach(point => {
          const latlng = [point.latitude, point.longitude];
          if (!map.getBounds().contains(latlng)) return;
          const pixel = map.latLngToContainerPoint(latlng);
          if (placed.some(existing => Math.abs(existing.x - pixel.x) < 58 && Math.abs(existing.y - pixel.y) < 42)) return;
          placed.push(pixel);
          const elevation = Math.round(point.elevation_m * 3.28084).toLocaleString();
          const label = point.hazard === "ice" ? "Ice possible" : point.hazard === "snow" ? "Snow possible" : point.hazard === "rain" ? "Rain likely" : point.hazard === "rain_possible" ? "Rain possible" : "Recent rain";
          const amount = point.hazard === "snow" ? `${point.snow_inches} in modeled snow` : point.hazard.startsWith("rain") ? `${point.rain_inches} in modeled rain` : `Low near ${Math.round(point.minimum_temperature_f)}°F`;
          const periods = Array.isArray(point.periods) && point.periods.length
            ? point.periods : [{ starts_at: point.starts_at, ends_at: point.ends_at }];
          const time = new Intl.DateTimeFormat([], { hour: "numeric" });
          const now = Date.now();
          const hazardWindow = periods.map(period => {
            const start = new Date(period.starts_at);
            const end = new Date(period.ends_at);
            if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime())) return null;
            const startLabel = start.getTime() <= now && now < end.getTime() ? "Now" : time.format(start);
            return `${startLabel}–${time.format(end)}`;
          }).filter(Boolean).join(", ") || "Within the next six hours";
          const hazardWindowLabel = point.hazard === "ice" ? "Possible ice" : point.hazard === "snow" ? "Expected snow" : point.hazard === "rain_recent" ? "Modeled rain" : "Expected rain";
          const validUntil = new Date(point.valid_until);
          const checkedThrough = Number.isNaN(validUntil.getTime()) ? "" : time.format(validUntil);
          const marker = L.marker(latlng, {
            pane: "roadWeather", keyboard: true,
            title: `${point.name}: ${label}`,
            icon: L.divIcon({
              className: `road-weather-label is-${point.hazard}`,
              html: `<span>${point.hazard === "rain_recent" ? "WET" : point.hazard === "rain_possible" ? "RAIN?" : point.hazard.toUpperCase()}</span>`, iconSize: [40,19], iconAnchor: [20,10]
            })
          });
          const temperatures = (Array.isArray(point.temperature_forecast) ? point.temperature_forecast : [])
            .map(item => {
              const when = new Date(item.valid_at);
              if (Number.isNaN(when.getTime()) || !Number.isFinite(item.temperature_f)) return null;
              const hour = time.format(when);
              return `<span class="temperature-popup__forecast-item"><span class="temperature-popup__forecast-time">${escapeHtml(hour)}</span><span class="temperature-popup__forecast-temp">${Math.round(item.temperature_f)}°</span></span>`;
            }).filter(Boolean).join("");
          const temperatureForecast = temperatures ? `<div class="temperature-popup__forecast"><div class="temperature-popup__forecast-title">Hourly air temperature forecast</div><div class="temperature-popup__forecast-values">${temperatures}</div></div>` : "";
          const recentDetail = `<b>${escapeHtml(hazardWindow)}</b><br>${elevation} ft<br>${escapeHtml(amount)}<small>Modeled recent rainfall, not a rain-gauge or road-surface measurement.</small>`;
          const forecastDetail = `<b>${hazardWindowLabel}: ${escapeHtml(hazardWindow)}</b>${checkedThrough ? `<br>Forecast checked through ${escapeHtml(checkedThrough)}` : ""}<br>${elevation} ft · ${point.precipitation_probability}% chance<br>${escapeHtml(amount)}<small>Hourly forecast guidance may shift. Check posted closures and chain controls before travel.</small>`;
          marker.bindPopup(`<div class="road-weather-popup"><strong>${label}</strong><br>${escapeHtml(point.name)}<br>${point.hazard === "rain_recent" ? recentDetail : forecastDetail}${temperatureForecast}</div>`, { className: "road-weather-map-popup", maxWidth: 280, offset: [0,-14], autoPanPadding: [32,32] });
          marker.on("popupopen", () => { popupOpen = true; });
          marker.on("popupclose", () => {
            popupOpen = false;
            window.requestAnimationFrame(render);
          });
          marker.addTo(layer);
          if (point.hazard === "rain_recent") {
            const recentAgeHours = Math.max(0, (Date.now() - Date.parse(point.ends_at)) / 3600000);
            const fadeProgress = Math.min(1, Math.max(0, (recentAgeHours - 2) / 2));
            marker.setOpacity(0.9 - 0.45 * fadeProgress);
            const element = marker.getElement();
            if (element) element.style.filter = `grayscale(${Math.round(fadeProgress * 60)}%)`;
          }
        });
        document.dispatchEvent(new Event("crestmap-road-weather-rendered"));
      }
      async function refresh() {
        if (!enabled || inFlight || document.hidden) return;
        inFlight = true; state = "loading"; updateButton();
        try {
          const response = await fetch(`${endpoint}?region=${encodeURIComponent(currentRegion)}`, { signal: AbortSignal.timeout(12000) });
          if (!response.ok) throw new Error("road weather unavailable");
          const data = await response.json();
          points = Array.isArray(data.points) ? data.points : [];
          alerts = Array.isArray(data.alerts) ? data.alerts : [];
          state = "ready"; render();
        } catch (_) { state = "error"; }
        finally { inFlight = false; updateButton(); }
      }
      button.addEventListener("click", () => {
        if (enabled && state === "error") { refresh(); return; }
        enabled = !enabled;
        try { localStorage.setItem("crestmap-road-weather", enabled ? "shown" : "hidden"); } catch (_) {}
        updateButton(); render(); if (enabled && state === "idle") refresh();
      });
      map.on("moveend zoomend", render);
      document.addEventListener("visibilitychange", () => {
        if (!document.hidden) refresh();
      });
      window.addEventListener("online", refresh);
      window.setInterval(refresh, 15 * 60 * 1000);
      updateButton(); if (enabled) refresh();
      window.chpLiveMap.roadWeatherLayer = layer;
    })();
"""
