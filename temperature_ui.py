"""Small optional temperature layer for the existing Leaflet map."""

import json

TEMPERATURE_CSS = """
    .temperature-label { background: transparent; border: 0; pointer-events: none; }
    .temperature-label::before {
      content: ""; position: absolute; left: -2.5px; top: -2.5px; width: 5px; height: 5px;
      box-sizing: border-box; border: 1px solid rgba(255,255,255,.9); border-radius: 50%;
      background: var(--temperature-stroke); box-shadow: 0 0 0 1px rgba(24,32,38,.12);
    }
    .temperature-label .temperature-badge {
      position: absolute; left: var(--temperature-x); top: var(--temperature-y); display: block;
      box-sizing: border-box; width: var(--temperature-width); height: var(--temperature-height);
      pointer-events: auto; display: flex; align-items: center; justify-content: center;
      gap: 1px; color: var(--temperature-ink); text-align: center;
      font: 700 9px/11px -apple-system, BlinkMacSystemFont, sans-serif;
      background: color-mix(in srgb, var(--temperature-fill) 48%, rgba(255,255,255,.72));
      border: 1px solid color-mix(in srgb, var(--temperature-stroke) 58%, transparent);
      border-radius: 4px; box-shadow: 0 1px 1px rgba(24,32,38,.10); opacity: .82;
    }
    .temperature-label .temperature-badge::after { content: ""; position: absolute; inset: -9px; }
    .temperature-source-dot { width: 4px; height: 4px; border-radius: 50%; background: currentColor; }
    .temperature-landmark-icon { font-size: 9px; line-height: 1; filter: saturate(.78); }
    .temperature-newcombs-sign {
      display: inline-flex; align-items: center; justify-content: center;
      flex: 0 0 27px; width: 27px; height: 15px;
      clip-path: polygon(4% 6%, 92% 0, 100% 18%, 98% 84%, 91% 100%, 9% 94%, 0 80%, 2% 24%);
      background: linear-gradient(174deg, #9b5127 0%, #7f381b 48%, #a45628 100%);
      box-shadow: inset 0 0 0 1px #4d210f;
      color: #fff0cd; text-shadow: 0 1px #54250f;
      font: 900 9px/1 Georgia, serif; letter-spacing: -.7px;
    }
    .temperature-label.is-observation .temperature-badge { opacity: .92; box-shadow: 0 0 0 1px rgba(255,255,255,.65); }
    .temperature-label.is-freezing { --temperature-fill: rgba(219,234,254,.96); --temperature-stroke: #2563a8; --temperature-ink: #173f70; }
    .temperature-label.is-cold { --temperature-fill: rgba(207,250,254,.96); --temperature-stroke: #0e7490; --temperature-ink: #15586b; }
    .temperature-label.is-cool { --temperature-fill: rgba(204,251,241,.96); --temperature-stroke: #0f766e; --temperature-ink: #155e58; }
    .temperature-label.is-mild { --temperature-fill: rgba(232,245,218,.96); --temperature-stroke: #568238; --temperature-ink: #385b25; }
    .temperature-label.is-warm { --temperature-fill: rgba(255,244,189,.97); --temperature-stroke: #b57908; --temperature-ink: #754b05; }
    .temperature-label.is-hot { --temperature-fill: rgba(255,226,183,.97); --temperature-stroke: #cb5f0a; --temperature-ink: #883b08; }
    .temperature-label.is-very-hot { --temperature-fill: rgba(255,218,205,.97); --temperature-stroke: #c93624; --temperature-ink: #87251a; }
    .temperature-label.is-extreme { --temperature-fill: rgba(254,226,226,.97); --temperature-stroke: #b91c1c; --temperature-ink: #861818; }
    .temperature-label:hover .temperature-badge { filter: saturate(1.12); opacity: 1; }
    .temperature-label:focus-visible .temperature-badge { outline: 2px solid #263f2e; outline-offset: 2px; }
    .temperature-map-popup { position: absolute; padding-bottom: 10px; text-align: left; }
    .temperature-map-popup .leaflet-popup-content-wrapper {
      background: #fbfcf8; border: 1px solid #c8cec3; border-radius: 10px;
      box-shadow: 0 4px 18px rgba(24,32,38,.22); padding: 1px;
    }
    .temperature-map-popup .leaflet-popup-content { margin: 16px 22px 16px 16px; }
    .temperature-map-popup .leaflet-popup-close-button {
      position: absolute; top: 5px; right: 6px; width: 24px; height: 24px;
      color: #596253; text-align: center; text-decoration: none; font: 20px/24px sans-serif;
    }
    .temperature-map-popup .leaflet-popup-tip-container {
      position: absolute; bottom: 0; left: 50%; margin-left: -10px;
      width: 20px; height: 11px; overflow: hidden; pointer-events: none;
    }
    .temperature-map-popup .leaflet-popup-tip {
      width: 12px; height: 12px; margin: -6px auto 0; transform: rotate(45deg);
      background: #fbfcf8; border: 1px solid #c8cec3;
    }
    .temperature-popup { color: #414940; font: 13px/1.4 -apple-system, BlinkMacSystemFont, sans-serif; }
    .temperature-popup__reading { color: #263122; font-size: 19px; font-weight: 750; line-height: 1.2; }
    .temperature-popup__kind { margin-top: 2px; color: #687168; font-size: 12px; font-weight: 650; }
    .temperature-popup__location { margin-top: 10px; color: #303a30; font-size: 14px; font-weight: 650; line-height: 1.35; }
    .temperature-popup__meta { margin-top: 5px; color: #687168; line-height: 1.5; }
    .temperature-popup__forecast { margin-top: 11px; padding-top: 9px; border-top: 1px solid #dfe4dc; }
    .temperature-popup__forecast-title { color: #34483b; font-size: 11px; font-weight: 750; letter-spacing: .04em; text-transform: uppercase; }
    .temperature-popup__forecast-values { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 2px; margin-top: 5px; }
    .temperature-popup__forecast-item { min-width: 0; padding: 3px 1px; border-radius: 4px; background: #f0f4ee; color: #34483b; text-align: center; line-height: 1.2; }
    .temperature-popup__forecast-time { display: block; overflow: hidden; color: #687168; font-size: 9px; white-space: nowrap; }
    .temperature-popup__forecast-temp { display: block; font-size: 12px; font-weight: 750; }
    .temperature-popup__source { display: inline-block; margin-top: 9px; font-size: 12px; }
    .temperature-popup__note { display: block; margin-top: 7px; color: #687168; font-size: 11px; line-height: 1.4; }
    @media (max-width: 520px) {
      .temperature-map-popup .leaflet-popup-content { margin: 10px 20px 10px 12px; }
      .temperature-popup__heading { display: flex; align-items: baseline; gap: 7px; padding-right: 12px; }
      .temperature-popup__kind { margin-top: 0; }
      .temperature-popup__location { margin-top: 6px; }
      .temperature-popup__meta { margin-top: 2px; line-height: 1.35; }
      .temperature-popup__meta br { display: inline; content: ""; }
      .temperature-popup__meta br::after { content: " · "; }
      .temperature-popup__forecast { margin-top: 7px; padding-top: 6px; }
      .temperature-popup__source-note { margin-top: 7px; color: #687168; font-size: 10px; line-height: 1.3; }
      .temperature-popup__source { display: inline; margin-top: 0; font-size: inherit; }
      .temperature-popup__note { display: inline; margin-top: 0; font-size: inherit; line-height: inherit; }
    }
    .temperature-load-status {
      box-sizing: border-box; position: absolute; left: 12px; right: 12px; top: 58px;
      z-index: 1000; display: none; min-height: 36px;
      align-items: center; gap: 7px; padding: 5px 7px 5px 12px;
      border: 1px solid #c8cec3; border-radius: 9px; background: rgba(251,252,248,.96);
      color: #4b554a; box-shadow: 0 1px 5px rgba(24,32,38,.16);
      font: 600 11px/15px -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .temperature-load-status.is-visible { display: flex; }
    #map:not(.map-alert-inline):has(.road-weather-alert:not([hidden])) .temperature-load-status,
    #map:has(.freezing-banner:not([hidden])) .temperature-load-status { top: 100px; }
    #map:not(.map-alert-inline):has(.road-weather-alert:not([hidden])):has(.freezing-banner:not([hidden]))
      .temperature-load-status { top: 142px; }
    #map:has(.road-weather-alert-details:not([hidden]), .freezing-detail:not([hidden]))
      .temperature-load-status { display: none; }
    .temperature-load-action, .temperature-load-dismiss {
      border: 0; background: transparent; color: inherit; font: inherit;
    }
    .temperature-load-action { display: flex; flex: 1; min-width: 0; align-items: center; gap: 7px; padding: 0; text-align: left; }
    .temperature-load-status.is-error .temperature-load-action:not(:disabled) { cursor: pointer; color: #34483b; }
    .temperature-load-dismiss { display: none; flex: none; width: 28px; min-height: 28px; padding: 0;
      cursor: pointer; font-size: 18px; line-height: 28px; }
    .temperature-load-status.is-error .temperature-load-dismiss { display: block; }
    .temperature-load-spinner {
      width: 10px; height: 10px; flex: 0 0 auto; border: 2px solid #b9c3b8;
      border-top-color: #397654; border-radius: 50%; animation: temperature-spin .8s linear infinite;
    }
    .temperature-load-status.is-error .temperature-load-spinner { display: none; }
    @keyframes temperature-spin { to { transform: rotate(360deg); } }
    @media (prefers-reduced-motion: reduce) { .temperature-load-spinner { animation: none; } }
"""


def temperature_script(endpoint):
    return TEMPERATURE_JS.replace("__TEMPERATURE_ENDPOINT__", json.dumps(endpoint))


TEMPERATURE_JS = r"""
    (() => {
      const temperatureEndpoint = __TEMPERATURE_ENDPOINT__;
      const pane = map.createPane("temperatures");
      pane.style.zIndex = "430"; // Below cameras and incidents.
      const layer = L.layerGroup().addTo(map);
      let enabled = true;
      try { enabled = localStorage.getItem("crestmap-temperature") !== "hidden"; } catch (_) {}
      let points = [];
      let inFlight = false;
      let state = "idle";
      let frame = null;
      let retryTimer = null;
      let retryCountdown = null;
      let retryBlockedUntil = 0;
      let errorDismissed = false;
      const previousPlacements = new Map();
      const button = document.querySelector("[data-temperature-layer-toggle]");
      if (!button) return;
      const loadStatus = document.createElement("div");
      loadStatus.className = "temperature-load-status";
      loadStatus.setAttribute("aria-live", "polite");
      loadStatus.innerHTML = '<button type="button" class="temperature-load-action"><span class="temperature-load-spinner" aria-hidden="true"></span><span></span></button><button type="button" class="temperature-load-dismiss" aria-label="Dismiss temperature status" title="Dismiss">×</button>';
      map.getContainer().appendChild(loadStatus);
      L.DomEvent.disableClickPropagation(loadStatus);
      const retryButton = loadStatus.querySelector(".temperature-load-action");
      loadStatus.querySelector(".temperature-load-dismiss").addEventListener("click", () => {
        errorDismissed = true;
        updateLoadStatus();
      });
      retryButton.addEventListener("click", () => {
        if (state === "error" && !retryButton.disabled) refresh();
      });
      button.addEventListener("click", () => {
        enabled = !enabled;
        if (!enabled) clearRetry();
        try { localStorage.setItem("crestmap-temperature", enabled ? "shown" : "hidden"); } catch (_) {}
        updateButton();
        renderTemperatures();
        if (enabled) refresh();
      });
      function updateButton() {
        button.setAttribute("aria-pressed", String(enabled));
        button.classList.toggle("is-active", enabled);
        button.querySelector(".view-menu-description").textContent = !enabled ? "Hidden from map"
          : state === "loading" ? "Loading estimates…" : state === "error" ? "Estimates unavailable · retrying automatically"
          : "Roads + terrain highs/lows · more detail as you zoom";
        button.title = `${enabled ? "Hide" : "Show"} estimated air temperatures`;
        updateLoadStatus();
      }
      function updateLoadStatus() {
        const initialLoading = enabled && state === "loading" && !points.length;
        const initialError = enabled && state === "error" && !points.length;
        const waitSeconds = Math.max(0, Math.ceil((retryBlockedUntil - Date.now()) / 1000));
        loadStatus.classList.toggle("is-visible", !errorDismissed && (initialLoading || initialError));
        loadStatus.classList.toggle("is-error", initialError);
        retryButton.disabled = !initialError || waitSeconds > 0 || !navigator.onLine;
        retryButton.querySelector("span:last-child").textContent = initialError
          ? !navigator.onLine ? "Offline · retrying when connected"
            : waitSeconds ? `Temperatures unavailable · Retry ${waitSeconds}s`
            : "Temperatures unavailable · Tap to retry"
          : "Loading temperatures…";
      }
      function clearRetry() {
        if (retryTimer !== null) window.clearTimeout(retryTimer);
        if (retryCountdown !== null) window.clearInterval(retryCountdown);
        retryTimer = null;
        retryCountdown = null;
        retryBlockedUntil = 0;
      }
      function scheduleRetry(seconds, serverBackoff) {
        clearRetry();
        if (!enabled || !navigator.onLine) return;
        const delay = Math.max(1, seconds) * 1000;
        if (serverBackoff) retryBlockedUntil = Date.now() + delay;
        retryTimer = window.setTimeout(() => { clearRetry(); refresh(); }, delay);
        if (serverBackoff) retryCountdown = window.setInterval(updateLoadStatus, 1000);
        updateButton();
      }
      function fresh(point) {
        const age = Date.now() - Date.parse(point.valid_at);
        const maxAge = point.kind === "observation" ? 10800000 : 3600000;
        return Number.isFinite(age) && age >= -900000 && age <= maxAge;
      }
      // TEMPERATURE_PLACEMENT_START: pure geometry, also exercised with dense road fixtures.
      function boxesOverlap(a, b, gap = 3) {
        return a.left < b.right + gap && a.right + gap > b.left
          && a.top < b.bottom + gap && a.bottom + gap > b.top;
      }
      function placeTemperatureLabel(pixel, size, occupied, width, height, previous) {
        const candidates = [
          [6, -height - 5], [-width - 6, -height - 5],
          [6, 5], [-width - 6, 5]
        ];
        const order = [...candidates.keys()];
        if (Number.isInteger(previous) && previous >= 0 && previous < candidates.length) {
          order.splice(previous, 1); order.unshift(previous);
        }
        for (const index of order) {
          const [dx, dy] = candidates[index];
          const box = {left: pixel.x + dx, top: pixel.y + dy,
            right: pixel.x + dx + width, bottom: pixel.y + dy + height};
          if (box.left < 6 || box.top < 6 || box.right > size.x - 6 || box.bottom > size.y - 6) continue;
          if (occupied.some(other => boxesOverlap(box, other))) continue;
          return {index, dx, dy, box};
        }
        return null;
      }
      function temperatureBand(degrees) {
        if (degrees < 40) return "freezing";
        if (degrees < 55) return "cold";
        if (degrees < 65) return "cool";
        if (degrees < 75) return "mild";
        if (degrees < 85) return "warm";
        if (degrees < 95) return "hot";
        if (degrees < 105) return "very-hot";
        return "extreme";
      }
      function temperatureSpacing(zoom) {
        if (zoom < 13) return {minimum: 64, duplicate: 130};
        if (zoom < 15) return {minimum: 52, duplicate: 105};
        if (zoom < 16.5) return {minimum: 40, duplicate: 80};
        return {minimum: 30, duplicate: 60};
      }
      function shouldSkipTemperature(pixel, degrees, placed, zoom) {
        const spacing = temperatureSpacing(zoom);
        return placed.some(item => {
          const distance = Math.hypot(pixel.x - item.pixel.x, pixel.y - item.pixel.y);
          return distance < spacing.minimum
            || (item.degrees === degrees && distance < spacing.duplicate);
        });
      }
      // TEMPERATURE_PLACEMENT_END
      function renderTemperatures() {
        layer.clearLayers();
        if (!enabled) return;
        const occupied = [];
        const protectPoint = (marker, radius) => {
          if (!map.hasLayer(marker)) return;
          const p = map.latLngToContainerPoint(marker.getLatLng());
          occupied.push({left: p.x - radius, right: p.x + radius, top: p.y - radius, bottom: p.y + radius});
        };
        markers.forEach(marker => protectPoint(marker, 23));
        cameraMarkers.forEach(marker => protectPoint(marker, 14));
        aircraftMarkers.forEach(marker => protectPoint(marker, 18));
        const mapRect = map.getContainer().getBoundingClientRect();
        // Protect app-owned road labels, weather notices and controls. Raster basemap text
        // has no measurable DOM boxes; halos keep it readable without guessing its location.
        map.getContainer().querySelectorAll('.leaflet-tooltip, .road-weather-label, .map-layer-menu, #locate-user, #reset-map-view').forEach(element => {
          if (element.classList.contains('offline-basemap-label') && !mapEl.classList.contains('using-offline-basemap')) return;
          const r = element.getBoundingClientRect();
          if (r.width && r.height) occupied.push({left: r.left - mapRect.left, right: r.right - mapRect.left,
            top: r.top - mapRect.top, bottom: r.bottom - mapRect.top});
        });
        const height = 15;
        const activeKeys = new Set();
        const placedTemperatures = [];
        const displayRank = point => point.kind === "observation" ? 5 : point.priority ? 4 : point.terrain_extreme ? 3 : point.road ? 2 : 0;
        const orderedPoints = [...points].sort((a, b) => displayRank(b) - displayRank(a));
        for (const point of orderedPoints) {
          const measured = point.kind === "observation";
          if (!fresh(point)) continue;
          if (point.kind !== "observation" && !point.road && !point.terrain_extreme) continue;
          const latlng = [point.latitude, point.longitude];
          if (!map.getBounds().contains(latlng)) continue;
          const pixel = map.latLngToContainerPoint(latlng);
          const size = map.getSize();
          const degrees = Math.round(point.temperature_f);
          if (!point.priority && shouldSkipTemperature(pixel, degrees, placedTemperatures, map.getZoom())) continue;
          const isNewcombs = point.name === "Newcomb's Ranch";
          const landmarkIcon = isNewcombs ? '<i class="temperature-newcombs-sign" aria-hidden="true">NR</i>'
            : point.name === "Rock Store / Old Place area" ? '<i class="temperature-landmark-icon" aria-hidden="true">🪨</i>' : "";
          const width = isNewcombs ? (degrees >= 100 ? 59 : 53)
            : landmarkIcon ? (degrees >= 100 ? 39 : 36) : point.terrain_extreme ? 30 : degrees >= 100 ? 28 : 25;
          const labelHeight = isNewcombs ? 19 : height;
          const key = `${point.kind}:${point.latitude}:${point.longitude}:${point.name}`;
          activeKeys.add(key);
          let placement = placeTemperatureLabel(pixel, size, occupied, width, labelHeight, previousPlacements.get(key));
          if (!placement && point.priority) placement = placeTemperatureLabel(pixel, size, [], width, labelHeight, previousPlacements.get(key));
          if (!placement) continue; // All nearby positions are occupied; never cover an incident.
          previousPlacements.set(key, placement.index);
          occupied.push(placement.box);
          placedTemperatures.push({pixel, degrees});
          const elevation = Math.round(point.elevation_m * 3.28084).toLocaleString();
          const validDate = new Date(point.valid_at);
          const valid = validDate.toLocaleString([], {month: "short", day: "numeric", hour: "numeric", minute: "2-digit"});
          const observationAge = measured ? Math.max(0, Date.now() - validDate.getTime()) : 0;
          const humidity = Number.isFinite(point.relative_humidity_percent) ? ` · ${Math.round(point.relative_humidity_percent)}% humidity` : "";
          const ageProgress = measured ? Math.min(1, Math.max(0, (observationAge - 1800000) / 5400000)) : 0;
          const forecast = (Array.isArray(point.forecast) ? point.forecast : []).slice(0, 6).map(item => {
            const when = new Date(item.valid_at);
            if (Number.isNaN(when.getTime()) || !Number.isFinite(item.temperature_f)) return null;
            const hour = when.toLocaleTimeString([], {hour: "numeric"});
            return `<span class="temperature-popup__forecast-item"><span class="temperature-popup__forecast-time">${escapeHtml(hour)}</span><span class="temperature-popup__forecast-temp">${Math.round(item.temperature_f)}°</span></span>`;
          }).filter(Boolean).join("");
          const forecastCopy = forecast ? `<div class="temperature-popup__forecast"><div class="temperature-popup__forecast-title">${measured ? "Nearby modeled forecast" : "Hourly forecast"}</div><div class="temperature-popup__forecast-values">${forecast}</div></div>` : "";
          const calibration = Array.isArray(point.calibrated_by) && point.calibrated_by.length
            ? `<br>Adjusted using ${escapeHtml(point.calibrated_by.join(", "))}` : "";
          const {dx, dy} = placement;
          const badgeContent = `${landmarkIcon}${measured ? '<i class="temperature-source-dot" aria-hidden="true"></i>' : ""}${degrees}°`;
          const marker = L.marker(latlng, {
            pane: "temperatures", keyboard: true, riseOnHover: false,
            title: `${point.name}: ${degrees}°F, ${measured ? "measured" : "estimated"} air temperature`,
            icon: L.divIcon({className: `temperature-label is-${temperatureBand(degrees)}${measured ? " is-observation" : ""}`, html: `<span class="temperature-badge" style="--temperature-x:${dx}px;--temperature-y:${dy}px;--temperature-width:${width}px;--temperature-height:${labelHeight}px">${badgeContent}</span>`, iconSize: [0, 0], iconAnchor: [0, 0]})
          });
          const detail = measured
            ? `<div class="temperature-popup__heading"><div class="temperature-popup__reading">${degrees}°F</div><div class="temperature-popup__kind">Measured air temperature</div></div><div class="temperature-popup__location">${escapeHtml(point.name)}</div><div class="temperature-popup__meta">Station elevation ${elevation} ft${humidity}<br>Observed ${escapeHtml(valid)}</div>${forecastCopy}<div class="temperature-popup__source-note"><a class="temperature-popup__source" href="https://api.weather.gov/stations/${encodeURIComponent(point.station_id)}/observations/latest" target="_blank" rel="noopener">National Weather Service station</a><span class="temperature-popup__note"> · Forecast by Open-Meteo · Local conditions may differ.</span></div>`
            : `<div class="temperature-popup__heading"><div class="temperature-popup__reading">${degrees}°F</div><div class="temperature-popup__kind">Estimated air temperature</div></div><div class="temperature-popup__location">${escapeHtml(point.name)}</div><div class="temperature-popup__meta">${elevation} ft elevation${humidity}<br>Valid ${escapeHtml(valid)}${calibration}</div>${forecastCopy}<div class="temperature-popup__source-note"><a class="temperature-popup__source" href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo model</a><span class="temperature-popup__note"> · Air and road-surface temperatures may differ.</span></div>`;
          marker.bindPopup(`<div class="temperature-popup">${detail}</div>`, {className: "temperature-map-popup", maxWidth: 280, offset: [0, -14], autoPanPaddingTopLeft: [24, 32], autoPanPaddingBottomRight: [24, 74]});
          marker.addTo(layer);
          if (measured && ageProgress > 0) {
            marker.setOpacity(1 - (0.40 * ageProgress));
            const element = marker.getElement();
            if (element) element.style.filter = `grayscale(${Math.round(ageProgress * 100)}%)`;
          }
        }
        for (const key of previousPlacements.keys()) if (!activeKeys.has(key)) previousPlacements.delete(key);
      }
      function scheduleRender() {
        if (frame !== null) return;
        frame = requestAnimationFrame(() => {
          frame = null;
          // Popup auto-pan must not remove the marker that owns the open popup.
          if (!layer.getLayers().some(marker => marker.isPopupOpen?.())) renderTemperatures();
        });
      }
      async function refresh() {
        if (!enabled || inFlight || document.hidden) return;
        clearRetry();
        if (!navigator.onLine) {
          points = [];
          state = "error";
          updateButton();
          renderTemperatures();
          return;
        }
        inFlight = true;
        state = "loading";
        updateButton();
        let retryAfter = 0;
        try {
          const controller = new AbortController();
          const timeout = window.setTimeout(() => controller.abort(), 30000);
          let response;
          try {
            response = await fetch(`${temperatureEndpoint}?region=${encodeURIComponent(currentRegion)}`, {
              signal: controller.signal, cache: "no-store"
            });
          } finally {
            window.clearTimeout(timeout);
          }
          if (!response.ok) {
            if (response.status === 503) retryAfter = Math.min(120, Math.max(1, Number(response.headers.get("Retry-After")) || 60));
            throw new Error("unavailable");
          }
          const data = await response.json();
          if (data.region !== currentRegion || !Array.isArray(data.points)) throw new Error("invalid data");
          points = data.points.filter(p => ["estimate", "observation"].includes(p.kind) && Number.isFinite(p.temperature_f) && Number.isFinite(p.elevation_m) && Number.isFinite(p.latitude) && Number.isFinite(p.longitude) && fresh(p));
          state = points.length ? "ready" : "error";
        } catch (_) {
          points = []; // Never quietly present a failed refresh as current data.
          state = "error";
        } finally {
          inFlight = false;
          updateButton();
          renderTemperatures();
          if (state === "error") scheduleRetry(retryAfter || 10, Boolean(retryAfter));
        }
      }
      map.on("moveend zoomend resize workspacechange", scheduleRender);
      map.on("layeradd layerremove", event => {
        if (event.layer instanceof L.Marker && event.layer.options.pane !== "temperatures") scheduleRender();
      });
      document.addEventListener("visibilitychange", () => { if (!document.hidden) { renderTemperatures(); refresh(); } });
      window.addEventListener("online", () => { clearRetry(); refresh(); });
      window.setInterval(refresh, 15 * 60 * 1000);
      window.setInterval(() => {
        if (points.some(point => !fresh(point))) {
          points = points.filter(fresh);
          if (!points.length) { state = "error"; updateButton(); }
          renderTemperatures();
        }
      }, 60 * 1000);
      updateButton();
      refresh();
      window.chpLiveMap.temperatureLayer = layer;
    })();
"""
