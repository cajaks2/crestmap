"""Map controls for freezing guidance and short-lived community reports."""

import json


CSS = """
  .freezing-caution{position:absolute;top:12px;left:50%;transform:translateX(-50%);z-index:1000;
    max-width:calc(100% - 116px);border:1px solid #a7c5d4;border-radius:999px;padding:8px 12px;
    background:#f1f8fb;color:#274f63;box-shadow:0 2px 8px #18202629;font:700 11px/18px system-ui;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}
  #map:has(.road-weather-alert:not([hidden])) .freezing-caution{top:54px}
  .freezing-detail{position:absolute;top:54px;left:56px;right:56px;z-index:1003;padding:12px 15px;
    border:1px solid #a7c5d4;border-radius:11px;background:#f8fcfd;box-shadow:0 6px 20px #18202633;
    color:#274453;font:12px/1.45 system-ui}
  #map:has(.road-weather-alert:not([hidden])) .freezing-detail{top:96px}
  .freezing-detail strong{display:block;font-size:14px}.freezing-detail p{margin:6px 0}
  .report-open{position:absolute;right:12px;bottom:64px;z-index:1000;border:1px solid #3f6658;
    border-radius:999px;padding:10px 14px;background:#1e6044;color:white;box-shadow:0 3px 12px #1820263b;
    font:700 12px system-ui;cursor:pointer}
  .report-open:hover,.report-open:focus-visible{background:#174d37}
  .report-panel{position:absolute;right:12px;bottom:112px;z-index:1005;width:min(340px,calc(100% - 24px));
    max-height:calc(100% - 125px);overflow:auto;box-sizing:border-box;padding:16px;
    border:1px solid #c9d5ca;border-radius:15px;background:#fcfdf9;box-shadow:0 8px 28px #18202640;
    color:#2a3f32;font:13px/1.4 system-ui}
  .report-panel h2{font-size:17px;margin:0 0 4px}.report-panel p{margin:0 0 10px;color:#5b6b61}
  .report-panel label{display:block;margin:9px 0 4px;font-weight:700}
  .report-panel input,.report-panel select,.report-panel textarea{box-sizing:border-box;width:100%;font:inherit;
    border:1px solid #b9c9bb;border-radius:8px;padding:8px;background:white;color:#26392d}
  .report-panel textarea{min-height:60px;resize:vertical}.report-row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
  .report-actions{display:flex;gap:8px;align-items:center;margin-top:12px}
  .report-actions button,.report-pick{border:1px solid #9ab49e;border-radius:8px;padding:9px 11px;
    background:#eaf3e9;color:#23513a;font:700 12px system-ui;cursor:pointer}
  .report-actions button[type=submit]{background:#1e6044;color:white;border-color:#1e6044}
  .report-status{min-height:18px;color:#9a431a!important;margin:7px 0!important}
  .report-pin{display:grid;place-items:center;width:26px;height:26px;border:2px solid white;border-radius:8px;
    background:#b66629;color:white;box-shadow:0 1px 7px #1d292966;font:700 16px system-ui;transform:rotate(-8deg)}
  .report-pin.ice{background:#477e99}.report-pin.snow{background:#667e9b}.report-pin.water{background:#427c9b}
  .community-popup{font:12px/1.45 system-ui;min-width:170px}.community-popup strong{font-size:14px}
  .community-popup small{display:block;color:#68746b;margin:4px 0}.community-popup button{margin-top:6px;padding:7px 9px;
    border:1px solid #91aa97;border-radius:7px;background:#edf5ec;color:#20553a;font-weight:700;cursor:pointer}
  @media(max-width:700px){.report-open{bottom:78px;right:10px}.report-panel{bottom:130px;right:8px;
    max-height:calc(100% - 142px)}.freezing-caution{max-width:calc(100% - 108px);font-size:10px}}
"""

HTML = """
      <button type="button" class="freezing-caution" id="freezing-caution" hidden></button>
      <div class="freezing-detail" id="freezing-detail" hidden></div>
      <button type="button" class="report-open" id="report-open">＋ Report road condition</button>
      <form class="report-panel" id="report-panel" hidden>
        <h2>Report a road condition</h2>
        <p>Community report · unverified. Choose the spot you saw it.</p>
        <label for="report-category">Condition</label>
        <select id="report-category" required>
          <option value="ice">Ice or black ice</option><option value="water">Water across road</option>
          <option value="snow">Snow or slush</option><option value="debris">Rock or debris</option>
          <option value="other">Other road hazard</option>
        </select>
        <label>Location</label><button class="report-pick" type="button" id="report-pick">Pick spot on map</button>
        <span id="report-location" style="margin-left:8px;color:#5b6b61">No spot selected</span>
        <label for="report-location-note">Nearby landmark or road (optional)</label>
        <input id="report-location-note" maxlength="80" placeholder="e.g. West of Newcomb's Ranch">
        <div class="report-row"><div><label for="report-observed">Seen</label>
          <select id="report-observed"><option value="0">Just now</option><option value="15">15 min ago</option>
          <option value="30">30 min ago</option><option value="60">1 hour ago</option><option value="120">2 hours ago</option></select></div>
          <div><label for="report-duration">Keep visible for</label><select id="report-duration">
          <option value="2">2 hours</option><option value="6" selected>6 hours</option>
          <option value="12">12 hours</option><option value="24">24 hours</option></select></div></div>
        <label for="report-note">Details (optional)</label><textarea id="report-note" maxlength="240" placeholder="What did you see?"></textarea>
        <input name="website" id="report-website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
        <p class="report-status" id="report-status" role="status" aria-live="polite"></p>
        <div class="report-actions"><button type="submit" id="report-submit">Post report</button>
          <button type="button" id="report-cancel">Cancel</button></div>
      </form>
"""

def script(freezing_endpoint, reports_endpoint):
    return JS.replace("__FREEZING_ENDPOINT__", json.dumps(freezing_endpoint)).replace(
        "__REPORTS_ENDPOINT__", json.dumps(reports_endpoint))


JS = r"""
    (() => {
      const freezingEndpoint = __FREEZING_ENDPOINT__;
      const reportsEndpoint = __REPORTS_ENDPOINT__;
      const caution = document.getElementById('freezing-caution');
      const detail = document.getElementById('freezing-detail');
      const panel = document.getElementById('report-panel');
      const status = document.getElementById('report-status');
      const locationText = document.getElementById('report-location');
      const labels = {ice:'Ice or black ice',water:'Water across road',snow:'Snow or slush',
        debris:'Rock or debris',other:'Other road hazard'};
      L.DomEvent.disableClickPropagation(panel);
      L.DomEvent.disableScrollPropagation(panel);
      let selected = null, picking = false, pin = null;
      const layer = L.layerGroup().addTo(map);
      const escape = value => String(value ?? '').replace(/[&<>"']/g, c =>
        ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
      const time = value => new Date(value).toLocaleString([], {month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});
      const regionQuery = '?region=' + encodeURIComponent(currentRegion);
      async function updateFreezing() {
        try {
          const response = await fetch(freezingEndpoint + regionQuery);
          if (!response.ok) throw Error('unavailable');
          const data = await response.json();
          if (data.status === 'none' || !data.count) { caution.hidden = true; detail.hidden = true; return; }
          caution.textContent = data.status === 'current'
            ? `❄ Freezing air near ${data.points[0].name} · ice possible`
            : `❄ Freezing forecast near ${data.points[0].name} · ice possible`;
          detail.innerHTML = `<strong>${data.status === 'current' ? 'Freezing air temperatures' : 'Freezing temperatures forecast'}</strong>`
            + `<p>${data.count} road location${data.count === 1 ? '' : 's'} at or below 32°F. Cold air can create icy spots, especially where water seeps across the road.</p>`
            + `<p>${data.points.map(p => `${escape(p.name)} ${Math.round(p.temperature_f)}°F`).join(' · ')}</p>`
            + '<small>Crestmap modeled air temperature. Road pavement and ice are not measured here. Check road conditions before travel.</small>';
          caution.hidden = false;
        } catch (_) { caution.hidden = true; detail.hidden = true; }
      }
      caution.addEventListener('click', () => { detail.hidden = !detail.hidden; });
      map.on('click', () => { detail.hidden = true; });
      async function updateReports() {
        try {
          const response = await fetch(reportsEndpoint + regionQuery, {cache:'no-store'});
          if (!response.ok) throw Error('unavailable');
          const data = await response.json();
          layer.clearLayers();
          for (const report of data.reports || []) {
            const icon = L.divIcon({className:'',html:`<span class="report-pin ${escape(report.category)}">!</span>`,
              iconSize:[30,30],iconAnchor:[15,15]});
            const marker = L.marker([report.latitude,report.longitude], {icon, zIndexOffset:350});
            const popup = document.createElement('div'); popup.className = 'community-popup';
            popup.innerHTML = `<strong>${escape(labels[report.category] || 'Road condition')}</strong>`
              + `<small>Community · unverified · Seen ${escape(time(report.observed_at))}</small>`
              + (report.location_note ? `<div>${escape(report.location_note)}</div>` : '')
              + (report.note ? `<div>${escape(report.note)}</div>` : '')
              + `<small>Expires ${escape(time(report.expires_at))} · ${report.confirmation_count} confirmation${report.confirmation_count === 1 ? '' : 's'}</small>`;
            const confirm = document.createElement('button'); confirm.type='button'; confirm.textContent='Still there';
            confirm.addEventListener('click', async () => {
              confirm.disabled = true;
              try {
                const result = await fetch(reportsEndpoint + '/' + report.id + '/confirm', {method:'POST'});
                const body = await result.json();
                if (!result.ok) throw Error(body.error?.message || 'Could not confirm');
                confirm.textContent = 'Confirmed · thank you'; updateReports();
              } catch (error) { confirm.textContent = error.message; }
            });
            popup.appendChild(confirm); marker.bindPopup(popup); layer.addLayer(marker);
          }
        } catch (_) { /* Keep the last successfully loaded set until the next poll. */ }
      }
      function openPanel() { picking = false; panel.hidden = false; document.getElementById('report-open').hidden = true; status.textContent = ''; }
      function closePanel() { panel.hidden = true; document.getElementById('report-open').hidden = false; picking = false; }
      document.getElementById('report-open').addEventListener('click', openPanel);
      document.getElementById('report-cancel').addEventListener('click', closePanel);
      document.getElementById('report-pick').addEventListener('click', event => {
        event.stopPropagation();
        panel.hidden = true; status.textContent = 'Tap the road on the map.';
        document.getElementById('report-open').textContent = 'Tap road to place pin';
        document.getElementById('report-open').hidden = false;
        setTimeout(() => { picking = true; }, 0);
      });
      map.on('click', event => {
        if (!picking) return;
        picking = false; selected = event.latlng;
        if (pin) map.removeLayer(pin);
        pin = L.marker(selected,{icon:L.divIcon({className:'',html:'<span class="report-pin">!</span>',
          iconSize:[30,30],iconAnchor:[15,15]})}).addTo(map);
        locationText.textContent = `${selected.lat.toFixed(5)}, ${selected.lng.toFixed(5)}`;
        panel.hidden = false; document.getElementById('report-open').hidden = true;
        document.getElementById('report-open').textContent = '＋ Report road condition';
        status.textContent = '';
      });
      panel.addEventListener('submit', async event => {
        event.preventDefault();
        if (!selected) { status.textContent = 'Pick a road location first.'; return; }
        const submit = document.getElementById('report-submit'); submit.disabled = true;
        status.textContent = 'Posting…';
        const payload = {region:currentRegion, latitude:selected.lat, longitude:selected.lng,
          category:document.getElementById('report-category').value,
          location_note:document.getElementById('report-location-note').value,
          note:document.getElementById('report-note').value,
          duration_hours:Number(document.getElementById('report-duration').value),
          observed_minutes_ago:Number(document.getElementById('report-observed').value),
          website:document.getElementById('report-website').value};
        try {
          const response = await fetch(reportsEndpoint, {method:'POST',headers:{'Content-Type':'application/json'},
            body:JSON.stringify(payload)});
          const body = await response.json();
          if (!response.ok) throw Error(body.error?.message || 'Could not post report');
          closePanel(); if (pin) { map.removeLayer(pin); pin = null; }
          selected = null; panel.reset(); updateReports();
        } catch (error) { status.textContent = error.message; }
        finally { submit.disabled = false; }
      });
      updateFreezing(); updateReports();
      setInterval(() => { if (!document.hidden) updateFreezing(); }, 15*60*1000);
      setInterval(() => { if (!document.hidden) updateReports(); }, 60*1000);
      document.addEventListener('visibilitychange', () => { if (!document.hidden) { updateFreezing(); updateReports(); } });
    })();
"""
