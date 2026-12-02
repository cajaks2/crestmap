"""Map controls for freezing guidance and short-lived community reports."""

import json


CSS = """
  .road-weather-alert-shell,.freezing-banner{box-sizing:border-box;position:absolute;top:58px;left:12px;right:12px;
    width:auto;max-width:none;height:36px;z-index:1000}
  .freezing-banner{display:flex;align-items:center;z-index:1002;border:1px solid #a7c5d4;border-radius:9px;
    background:#f1f8fb;color:#274f63;box-shadow:0 2px 8px #18202629}
  .freezing-banner[hidden]{display:none}
  #map.map-alert-inline .road-weather-alert-shell{top:12px;left:calc(20px + var(--map-left-controls-width, 87px));
    right:auto;width:max-content;max-width:calc(100% - var(--map-left-controls-width, 87px) - 182px);
    height:44px;border-radius:9px}
  .map-top-left-controls{position:absolute;top:12px;left:12px;z-index:1004;
    display:flex;align-items:center;gap:8px;max-width:calc(100% - 166px)}
  .map-top-left-controls .map-layer-menu{position:relative;top:auto;left:auto;z-index:auto;flex:none}
  #map.map-controls-mini .map-layer-menu > summary{width:44px;min-width:44px;padding:0;justify-content:center}
  #map.map-controls-mini .map-layer-label{display:none}
  .freezing-chip{box-sizing:border-box;flex:none;
    height:44px;padding:0 12px;border:1px solid #91bfd2;border-radius:9px;
    background:#eff8fc;box-shadow:0 2px 8px #18202629;color:#25576d;
    font:700 12px system-ui;cursor:pointer}
  .freezing-chip-short,.freezing-chip-long{white-space:nowrap}
  #map.map-controls-tight .freezing-chip{padding:0 6px}
  #map.map-controls-tight .freezing-chip-long{display:none}
  .freezing-chip[hidden]{display:none}
  .freezing-chip:hover,.freezing-chip:focus-visible{background:#dceef6}
  .freezing-caution{flex:1;min-width:0;height:34px;border:0;padding:0 12px;background:transparent;
    color:inherit;font:700 11px/34px system-ui;text-align:left;white-space:nowrap;overflow:hidden;
    text-overflow:ellipsis;cursor:pointer}
  .freezing-dismiss{flex:none;width:36px;height:34px;border:0;border-left:1px solid #c6dce5;
    background:transparent;color:#4b6877;font:22px/34px system-ui;cursor:pointer}
  .freezing-dismiss:hover,.freezing-dismiss:focus-visible{background:#dfedf3;color:#173e51}
  .freezing-dismiss,.road-weather-alert-dismiss{position:relative;font-size:0;line-height:0}
  .freezing-dismiss::before,.freezing-dismiss::after,
  .road-weather-alert-dismiss::before,.road-weather-alert-dismiss::after{
    content:"";position:absolute;left:50%;top:50%;width:14px;height:2px;
    border-radius:1px;background:currentColor}
  .freezing-dismiss::before,.road-weather-alert-dismiss::before{
    transform:translate(-50%,-50%) rotate(45deg)}
  .freezing-dismiss::after,.road-weather-alert-dismiss::after{
    transform:translate(-50%,-50%) rotate(-45deg)}
  #map:not(.map-alert-inline):has(.road-weather-alert-shell:not([hidden])) .freezing-banner{top:100px}
  .road-weather-alert-details{box-sizing:border-box;position:absolute;
    --detail-top:100px;top:var(--detail-top);left:12px;right:12px;
    max-height:calc(100% - var(--detail-top) - 12px);overflow-y:auto}
  #map.map-alert-inline .road-weather-alert-details{--detail-top:58px}
  #map.map-alert-inline:has(.freezing-banner:not([hidden])) .road-weather-alert-details{--detail-top:100px}
  #map:not(.map-alert-inline):has(.freezing-banner:not([hidden])) .road-weather-alert-details{--detail-top:142px}
  .freezing-map-point{box-sizing:border-box;display:grid;place-items:center;width:28px;height:28px;
    border:2px solid white;border-radius:50%;background:#297c9f;box-shadow:0 0 0 3px #297c9f66,0 2px 8px #18202666;
    color:white;font:17px/1 system-ui}
  .freezing-map-point.is-forecast{width:24px;height:24px;background:#a9dcf0;
    box-shadow:0 0 0 2px #83c7e580,0 2px 6px #18202655;color:#20536b;font:15px/1 system-ui}
  .leaflet-popup.freezing-sample-popup{position:absolute}
  .leaflet-popup.freezing-sample-popup .leaflet-popup-content-wrapper{box-sizing:border-box;
    width:min(240px,calc(100vw - 40px));padding:11px 30px 11px 12px;
    border:1px solid #80b2c7;border-radius:10px;background:#f8fcff;
    box-shadow:0 5px 18px #20374466;color:#1f4d61}
  .leaflet-popup.freezing-sample-popup .leaflet-popup-content{margin:0;
    font:12px/1.4 system-ui;overflow-wrap:break-word}
  .leaflet-popup.freezing-sample-popup .leaflet-popup-content strong{font-size:13px}
  .leaflet-popup.freezing-sample-popup .freezing-sample-reading{display:block;margin-top:5px}
  .leaflet-popup.freezing-sample-popup .leaflet-popup-close-button{position:absolute;top:5px;right:7px;
    width:24px;height:24px;color:#315b6d;font:22px/24px system-ui;text-align:center;text-decoration:none}
  .leaflet-popup.freezing-sample-popup .leaflet-popup-tip-container{display:none}
  .freezing-road-line{stroke-linecap:round;stroke-linejoin:round}
  .report-open{box-sizing:border-box;position:absolute;top:12px;right:68px;z-index:1000;height:44px;
    border:1px solid #3f6658;border-radius:9px;padding:0 12px;background:#1e6044;color:white;
    box-shadow:0 2px 8px #18202629;font:700 12px/42px system-ui;cursor:pointer}
  .report-open:hover,.report-open:focus-visible{background:#174d37}
  .report-panel{position:absolute;right:12px;bottom:112px;z-index:1005;width:min(390px,calc(100% - 24px));
    max-height:calc(100% - 125px);overflow:auto;box-sizing:border-box;padding:16px;
    border:1px solid #c9d5ca;border-radius:15px;background:#fcfdf9;box-shadow:0 8px 28px #18202640;
    color:#2a3f32;font:13px/1.4 system-ui}
  .report-panel h2{font-size:17px;margin:0 0 4px}.report-panel p{margin:0 0 10px;color:#5b6b61}
  .report-head{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
  .report-head-actions{display:flex;align-items:center;gap:5px}
  .report-head-actions #report-my-open{border:1px solid #b6cbb9;border-radius:7px;background:#edf5ec;
    color:#315d40;padding:6px 8px;font:700 11px system-ui;white-space:nowrap;cursor:pointer}
  .report-eyebrow{display:block;color:#4a7857;font-size:10px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:3px}
  .report-close{border:0;background:transparent;color:#536457;font-size:24px;line-height:24px;cursor:pointer}
  .report-section{padding:10px 0;border-top:1px solid #e3eae1}
  .report-section-title{display:block;margin:0 0 8px;font-size:12px;font-weight:800;color:#304a37}
  .report-choice-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;border:0;margin:0;padding:0}
  .report-choice{position:relative;display:flex!important;align-items:center;gap:8px;margin:0!important;padding:10px!important;
    border:1px solid #c8d7ca;border-radius:10px;background:#fff;color:#34483a;cursor:pointer;font-size:12px}
  .report-choice input{position:absolute;opacity:0;width:1px;height:1px;padding:0}
  .report-choice:has(input:checked){border-color:#29694a;background:#eaf4ec;box-shadow:inset 0 0 0 1px #29694a}
  .report-choice:has(input:focus-visible){outline:2px solid #29694a;outline-offset:2px}
  .report-choice i{display:grid;place-items:center;width:25px;height:25px;border-radius:7px;background:#edf3ef;
    color:#2c6245;font-size:16px;font-style:normal;flex:none}
  .report-pick{display:block;width:100%;text-align:left!important;padding:11px 12px!important;background:#eef5ed!important}
  #report-location{display:block;margin:5px 0 0;color:#5b6b61;font-size:11px}
  .report-location-section.needs-location{border:1px solid #b84b3d;border-radius:10px;
    margin:4px -8px;padding:10px 8px;background:#fff1ed;animation:report-location-nudge .38s ease-in-out 2}
  .report-location-section.needs-location .report-pick{border-color:#b84b3d!important;background:#fff8f5!important;color:#933a30}
  .report-location-section.needs-location #report-location{color:#9b3d32;font-weight:700}
  @keyframes report-location-nudge{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
  @media(prefers-reduced-motion:reduce){.report-location-section.needs-location{animation:none}}
  .report-optional{border-top:1px solid #e3eae1;padding-top:10px}.report-optional summary{font-weight:750;color:#315c41;cursor:pointer}
  .report-mine{margin-top:8px;border-top:1px solid #e3eae1;padding-top:10px}.report-mine summary{cursor:pointer;font-weight:750;color:#315c41}
  .report-mine-item{padding:9px 0;border-bottom:1px solid #e3eae1}.report-mine-item button{border:1px solid #bca59c;
    border-radius:7px;padding:6px 9px;background:#fff8f5;color:#953c2a;font-weight:700;cursor:pointer}
  .report-mine-actions{display:flex;gap:7px;margin-top:6px}.report-mine-actions .community-share{
    border-color:#9ab49e;background:#eaf3e9;color:#23513a}
  .report-panel label{display:block;margin:9px 0 4px;font-weight:700}
  .report-panel input,.report-panel select,.report-panel textarea{box-sizing:border-box;width:100%;font:inherit;font-size:16px;
    border:1px solid #b9c9bb;border-radius:8px;padding:8px;background:white;color:#26392d}
  .report-panel textarea{min-height:60px;resize:vertical}.report-row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
  .report-actions{position:sticky;bottom:-16px;z-index:2;display:flex;gap:8px;align-items:center;
    margin-top:12px;padding:10px 0 14px;background:#fcfdf9;border-top:1px solid #e3eae1}
  .report-actions button,.report-pick{border:1px solid #9ab49e;border-radius:8px;padding:9px 11px;
    background:#eaf3e9;color:#23513a;font:700 12px system-ui;cursor:pointer}
  .report-actions button[type=submit]{background:#1e6044;color:white;border-color:#1e6044;flex:1;padding:11px}
  .report-picker{position:absolute;right:12px;bottom:64px;z-index:1005;width:min(340px,calc(100% - 24px));
    box-sizing:border-box;padding:12px;border:1px solid #a8c6ae;border-radius:13px;background:#fcfdf9;
    box-shadow:0 4px 18px #18202650;color:#2d4935;font:12px/1.35 system-ui}
  .report-picker strong,.report-picker span{display:block}.report-picker span{margin:3px 0 9px;color:#5e6e61}
  .report-picker-actions{display:flex;gap:7px}.report-picker button{border:1px solid #97b39d;border-radius:8px;
    background:#ecf4ec;color:#28553b;padding:7px 10px;font-weight:750;cursor:pointer}
  .report-picker #report-use{background:#1e6044;border-color:#1e6044;color:white}
  .report-picker #report-use:disabled{background:#e4eae3;border-color:#c9d5ca;color:#839186;cursor:not-allowed}
  .report-status{min-height:18px;color:#9a431a!important;margin:7px 0!important}
  .report-pin{display:grid;place-items:center;width:26px;height:26px;border:2px solid white;border-radius:8px;
    background:#b66629;color:white;box-shadow:0 1px 7px #1d292966;font:700 16px system-ui;transform:rotate(-8deg)}
  .report-placement-icon.is-moving .report-pin{box-shadow:0 0 0 4px #e6ad55,0 2px 10px #1d292966}
  .report-pin.ice{background:#477e99}.report-pin.snow{background:#667e9b}.report-pin.water{background:#427c9b}
  .report-pin.accident{background:#aa4c39}.report-pin.other{background:#59645e}
  .report-pin.pending{width:34px;height:34px;font-size:22px}
  .community-map-popup{position:absolute;padding-bottom:10px;text-align:left}
  .community-map-popup .leaflet-popup-content-wrapper{background:#fbfcf8;border:1px solid #c9d5ca;
    border-radius:12px;box-shadow:0 4px 18px #18202638;padding:1px}
  .community-map-popup .leaflet-popup-content{width:230px!important;max-width:calc(100vw - 84px);
    margin:13px 29px 13px 14px}
  .community-map-popup .leaflet-popup-close-button{position:absolute;top:5px;right:7px;width:24px;height:24px;
    color:#596253;text-align:center;text-decoration:none;font:20px/24px sans-serif}
  .community-map-popup .leaflet-popup-tip-container{position:absolute;bottom:0;left:50%;margin-left:-10px;
    width:20px;height:11px;overflow:hidden;pointer-events:none}
  .community-map-popup .leaflet-popup-tip{width:12px;height:12px;margin:-6px auto 0;transform:rotate(45deg);
    background:#fbfcf8;border:1px solid #c9d5ca}
  .community-popup{color:#35433a;font:12px/1.45 system-ui}.community-popup strong{display:block;padding-right:10px;
    color:#273b2e;font-size:14px;line-height:1.3}
  .community-popup small{display:block;color:#68746b;margin:5px 0}.community-popup button{margin-top:7px;padding:8px 10px;
    border:1px solid #91aa97;border-radius:7px;background:#edf5ec;color:#20553a;font:700 12px system-ui;cursor:pointer}
  .community-popup-actions{display:flex;gap:6px}.community-popup-actions button{flex:1;min-height:44px;
    padding:6px;font-size:11px;white-space:nowrap}.community-popup-actions button.is-voted{background:#dcefe0;border-color:#43815c}
  .community-popup-actions button[data-vote="down"].is-voted{background:#f9e6e1;border-color:#b76a56;color:#8b3428}
  .community-popup-feedback{display:block;min-height:16px;margin-top:5px;color:#4b6954;font-size:11px}
  .community-popup .community-share{display:block;width:100%;min-height:40px;margin-top:9px}
  @media(max-width:700px){.report-panel{bottom:130px;right:8px;
    max-height:calc(100% - 142px)}.report-picker{bottom:86px;right:8px}.freezing-caution{font-size:11px}}
"""

HTML = """
      <div class="freezing-banner" id="freezing-banner" hidden>
        <button type="button" class="freezing-caution" id="freezing-caution"></button>
        <button type="button" class="freezing-dismiss" id="freezing-dismiss" aria-label="Dismiss freezing caution">×</button>
      </div>
      <button type="button" class="freezing-chip" id="freezing-restore" aria-label="Show freezing warning" hidden><span class="freezing-chip-short">❄ Ice</span><span class="freezing-chip-long"> warning</span></button>
      <button type="button" class="report-open" id="report-open" aria-label="Report a road condition">＋ Report</button>
      <div class="report-picker" id="report-picker" hidden>
        <strong>Place your report pin</strong><span id="report-picker-status">Tap the road where you saw it. Tap again or drag the pin to adjust.</span>
        <div class="report-picker-actions"><button type="button" id="report-use" disabled>Use this location</button>
          <button type="button" id="report-picker-cancel">Back to report</button></div>
      </div>
      <form class="report-panel" id="report-panel" hidden>
        <div class="report-head"><div><span class="report-eyebrow">Community road report</span>
          <h2>What did you see?</h2><p>Reports are public and marked unverified.</p></div>
          <div class="report-head-actions"><button type="button" id="report-my-open">My reports</button>
            <button type="button" class="report-close" id="report-cancel" aria-label="Close report form">×</button></div></div>
        <div class="report-section"><span class="report-section-title">1 · Choose a condition</span>
          <fieldset class="report-choice-grid" aria-label="Road condition">
            <label class="report-choice"><input type="radio" name="report-condition" value="ice" checked><i>❄</i> Ice / black ice</label>
            <label class="report-choice"><input type="radio" name="report-condition" value="water"><i>≈</i> Water on road</label>
            <label class="report-choice"><input type="radio" name="report-condition" value="snow"><i>✳</i> Snow / slush</label>
            <label class="report-choice"><input type="radio" name="report-condition" value="debris"><i>◆</i> Rock / debris</label>
            <label class="report-choice"><input type="radio" name="report-condition" value="accident"><i>⚠</i> Accident / crash</label>
            <label class="report-choice"><input type="radio" name="report-condition" value="other"><i>!</i> Other hazard</label>
          </fieldset></div>
        <div class="report-section report-location-section" id="report-location-section"><span class="report-section-title">2 · Place the pin</span>
          <button class="report-pick" type="button" id="report-pick">⌖ &nbsp;Pick location on map</button>
          <span id="report-location" role="status" aria-live="polite">No location selected yet</span></div>
        <div class="report-section"><span class="report-section-title">3 · When did you see it?</span>
          <div class="report-row"><div><label for="report-observed">Seen</label>
          <select id="report-observed"><option value="0">Just now</option><option value="15">15 min ago</option>
          <option value="30">30 min ago</option><option value="60">1 hour ago</option><option value="120">2 hours ago</option></select></div>
          <div><label for="report-duration">Keep visible for</label><select id="report-duration">
          <option value="2">2 hours</option><option value="6" selected>6 hours</option>
          <option value="12">12 hours</option><option value="24">24 hours</option>
          <option value="48">48 hours</option><option value="72">72 hours</option></select></div></div></div>
        <details class="report-optional"><summary>Add details (optional)</summary>
          <label for="report-location-note">Road or nearby landmark</label>
          <input id="report-location-note" maxlength="80" placeholder="e.g. West of Newcomb's Ranch">
          <label for="report-note">What should drivers know?</label>
          <textarea id="report-note" maxlength="240" placeholder="e.g. Shaded curve has a thin icy patch"></textarea>
        </details>
        <input name="website" id="report-website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
        <p class="report-status" id="report-status" role="status" aria-live="polite"></p>
        <div class="report-actions"><button type="submit" id="report-submit">Post report</button></div>
        <details class="report-mine" id="report-mine"><summary>My active reports</summary>
          <div id="report-mine-list">Reports you post from this browser appear here.</div>
        </details>
      </form>
"""

def script(freezing_endpoint, reports_endpoint):
    return JS.replace("__FREEZING_ENDPOINT__", json.dumps(freezing_endpoint)).replace(
        "__REPORTS_ENDPOINT__", json.dumps(reports_endpoint))


JS = r"""
    (() => {
      const freezingEndpoint = __FREEZING_ENDPOINT__;
      const reportsEndpoint = __REPORTS_ENDPOINT__;
      const freezingBanner = document.getElementById('freezing-banner');
      const caution = document.getElementById('freezing-caution');
      const dismissFreezing = document.getElementById('freezing-dismiss');
      const restoreFreezing = document.getElementById('freezing-restore');
      const layerMenu = map.getContainer().querySelector('.map-layer-menu');
      const topLeftControls = document.createElement('div');
      topLeftControls.className = 'map-top-left-controls';
      layerMenu.before(topLeftControls);
      topLeftControls.append(layerMenu, restoreFreezing);
      const mapRoot = map.getContainer();
      function syncTopControlRoom() {
        mapRoot.classList.toggle('map-controls-mini', mapRoot.clientWidth < 360);
        mapRoot.classList.toggle('map-controls-tight', mapRoot.clientWidth < 420);
        const leftWidth = topLeftControls.getBoundingClientRect().width;
        mapRoot.style.setProperty('--map-left-controls-width', `${leftWidth}px`);
        const alertRoom = mapRoot.clientWidth - leftWidth - 182;
        mapRoot.classList.toggle('map-alert-inline', alertRoom >= 72);
        mapRoot.classList.toggle('map-alert-compact', alertRoom < 205);
        mapRoot.classList.toggle('map-alert-tiny', alertRoom < 120);
        if (caution.dataset.fullLabel) {
          caution.textContent = mapRoot.clientWidth < 360
            ? caution.dataset.shortLabel : caution.dataset.fullLabel;
        }
      }
      new ResizeObserver(syncTopControlRoom).observe(mapRoot);
      new ResizeObserver(syncTopControlRoom).observe(topLeftControls);
      syncTopControlRoom();
      const panel = document.getElementById('report-panel');
      const picker = document.getElementById('report-picker');
      const status = document.getElementById('report-status');
      const locationText = document.getElementById('report-location');
      const locationSection = document.getElementById('report-location-section');
      const locationButton = document.getElementById('report-pick');
      const labels = {ice:'Ice or black ice',water:'Water across road',snow:'Snow or slush',
        debris:'Rock or debris',accident:'Accident or crash',other:'Other road hazard'};
      const symbols = {ice:'❄',water:'≈',snow:'✳',debris:'◆',accident:'⚠',other:'!'};
      const categoryIcon = (category, pending=false) => `<span class="report-pin ${escape(category)}${pending ? ' pending' : ''}" aria-hidden="true">${symbols[category] || '!'}</span>`;
      L.DomEvent.disableClickPropagation(panel);
      L.DomEvent.disableScrollPropagation(panel);
      L.DomEvent.disableClickPropagation(picker);
      L.DomEvent.disableScrollPropagation(picker);
      let selected = null, picking = false, pin = null;
      const ownerStoreKey = 'crestmap-report-owners-v1';
      const voteStoreKey = 'crestmap-report-votes-v1';
      let owned = {};
      try { owned = JSON.parse(localStorage.getItem(ownerStoreKey) || '{}') || {}; } catch (_) { owned = {}; }
      const saveOwned = () => { try { localStorage.setItem(ownerStoreKey, JSON.stringify(owned)); } catch (_) {} };
      let votes = {};
      try { votes = JSON.parse(localStorage.getItem(voteStoreKey) || '{}') || {}; } catch (_) { votes = {}; }
      const saveVotes = () => { try { localStorage.setItem(voteStoreKey, JSON.stringify(votes)); } catch (_) {} };
      const layer = L.layerGroup().addTo(map);
      const freezingLayer = L.featureGroup();
      map.createPane('freezingRoads').style.zIndex = '410';
      map.getPane('freezingRoads').style.pointerEvents = 'none';
      map.createPane('freezingPoints').style.zIndex = '435';
      let freezingData = null, freezingMapVisible = false;
      const freezingRoads = {...offlineRoads, ...detailedFreezingRoads};
      const freezingRoadNames = currentRegion === 'forest' ? [
        ["Newcomb's Ranch",'crest'], ['Angeles Crest Highway','crest'],
        ['Angeles Forest Highway','forest'], ['Upper Big Tujunga Canyon Road','upper_big_tujunga'],
        ['Big Tujunga Canyon Road','big_tujunga'], ['GMR / GRR junction','glendora_mountain'],
        ['Glendora Mountain Road','glendora_mountain'], ['Glendora Ridge Road','glendora_ridge'],
        ['Highway 39','highway_39'], ['Mount Baldy Road','mount_baldy']
      ] : [
        ['Pacific Coast Highway','Pacific Coast Highway'],
        ['Topanga Canyon Boulevard','Topanga Canyon Boulevard'],
        ['Malibu Canyon Road','Malibu Canyon / Las Virgenes'],
        ['Kanan Dume Road','Kanan Road'], ['Kanan Road','Kanan Road'],
        ['Yerba Buena Road','Yerba Buena Road'], ['Little Sycamore Canyon Road','Little Sycamore Canyon Road'],
        ['Mulholland Highway','Mulholland Highway'], ['Rock Store / Old Place area','Mulholland Highway'],
        ['Decker Road','Decker Road'], ['Encinal Canyon Road','Encinal Canyon Road'],
        ['Latigo Canyon Road','Latigo Canyon Road'], ['Tuna Canyon Road','Tuna Canyon Road']
      ];
      const freezingGeometry = new Map();
      function roadGeometry(key, lineIndex) {
        const cacheKey = `${key}|${lineIndex}`;
        if (freezingGeometry.has(cacheKey)) return freezingGeometry.get(cacheKey);
        const line = freezingRoads[key][lineIndex];
        let length = 0;
        const segments = [];
        for (let index = 0; index < line.length - 1; index++) {
          const a = line[index], b = line[index + 1];
          const distance = map.distance(a, b);
          if (distance < 1) continue;
          segments.push({a, b, start:length, end:length + distance});
          length += distance;
        }
        const geometry = {segments, length};
        freezingGeometry.set(cacheKey, geometry);
        return geometry;
      }
      function nearestFreezingRoad(point) {
        const key = freezingRoadNames.find(([prefix]) => point.name.startsWith(prefix))?.[1];
        if (!key || !freezingRoads[key]) return null;
        const scaleX = Math.cos(point.latitude * Math.PI / 180) * 111320;
        let nearest = null;
        freezingRoads[key].forEach((_line, lineIndex) => {
          const geometry = roadGeometry(key, lineIndex);
          for (const segment of geometry.segments) {
            const ax = (segment.a[1] - point.longitude) * scaleX;
            const ay = (segment.a[0] - point.latitude) * 111320;
            const dx = (segment.b[1] - segment.a[1]) * scaleX;
            const dy = (segment.b[0] - segment.a[0]) * 111320;
            const fraction = Math.max(0, Math.min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy)));
            const distanceSquared = (ax + fraction * dx) ** 2 + (ay + fraction * dy) ** 2;
            if (!nearest || distanceSquared < nearest.distanceSquared) nearest = {
              key, lineIndex, geometry, distanceSquared,
              along:segment.start + fraction * (segment.end - segment.start)
            };
          }
        });
        return nearest && nearest.distanceSquared <= 2000 ** 2 ? nearest : null;
      }
      function roadSlice(geometry, start, end) {
        const path = [];
        for (const segment of geometry.segments) {
          if (segment.end < start || segment.start > end) continue;
          const interpolate = distance => {
            const fraction = (distance - segment.start) / (segment.end - segment.start);
            return [segment.a[0] + fraction * (segment.b[0] - segment.a[0]),
              segment.a[1] + fraction * (segment.b[1] - segment.a[1])];
          };
          if (!path.length) path.push(interpolate(Math.max(start, segment.start)));
          path.push(interpolate(Math.min(end, segment.end)));
        }
        return path;
      }
      function renderFreezingRoads(points, forecast = false) {
        const spansByRoad = new Map();
        for (const point of points) {
          const nearest = nearestFreezingRoad(point);
          if (!nearest) continue;
          const key = `${nearest.key}|${nearest.lineIndex}`;
          if (!spansByRoad.has(key)) spansByRoad.set(key, {geometry:nearest.geometry, spans:[]});
          spansByRoad.get(key).spans.push([
            Math.max(0, nearest.along - 2400),
            Math.min(nearest.geometry.length, nearest.along + 2400)
          ]);
        }
        for (const {geometry, spans} of spansByRoad.values()) {
          spans.sort((a, b) => a[0] - b[0]);
          const merged = [];
          for (const span of spans) {
            const last = merged[merged.length - 1];
            // Keep nearby modeled freezing samples connected along the actual road.
            if (last && span[0] <= last[1] + 15000) last[1] = Math.max(last[1], span[1]);
            else merged.push([...span]);
          }
          for (const [start, end] of merged) {
            const path = roadSlice(geometry, start, end);
            if (path.length < 2) continue;
            L.polyline(path, {pane:'freezingRoads',interactive:false,
              color:forecast ? '#f5fcff' : '#edfaff',weight:forecast ? 9 : 13,
              opacity:.95,className:'freezing-road-line'}).addTo(freezingLayer);
            L.polyline(path, {pane:'freezingRoads',interactive:false,
              color:forecast ? '#83c7e5' : '#2e80b6',weight:forecast ? 4 : 7,
              opacity:forecast ? .85 : .9,className:'freezing-road-line'}).addTo(freezingLayer);
          }
        }
      }
      const escape = value => String(value ?? '').replace(/[&<>"']/g, c =>
        ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
      const time = value => new Date(value).toLocaleString([], {month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});
      const regionQuery = '?region=' + encodeURIComponent(currentRegion);
      const linkedReportText = new URLSearchParams(window.location.search).get('report');
      const linkedReportId = /^\d+$/.test(linkedReportText || '') ? Number(linkedReportText) : null;
      let linkedReportResolved = false;
      const freezeDismissKey = 'crestmap-freezing-dismissed-v1-' + currentRegion;
      let freezeDismissed = null;
      try { freezeDismissed = JSON.parse(localStorage.getItem(freezeDismissKey) || 'null'); } catch (_) {}
      L.DomEvent.disableClickPropagation(freezingBanner);
      L.DomEvent.disableClickPropagation(restoreFreezing);
      function clearFreezingMap() {
        freezingMapVisible = false;
        freezingLayer.clearLayers();
        map.removeLayer(freezingLayer);
        syncTopControlRoom();
      }
      function weatherLabelBoxes() {
        return (window.chpLiveMap.roadWeatherLayer?.getLayers() || []).flatMap(marker => {
          if (!marker.getElement?.()) return [];
          const pixel = map.latLngToContainerPoint(marker.getLatLng());
          return [{left:pixel.x - 20, right:pixel.x + 20,
            top:pixel.y - 10, bottom:pixel.y + 9}];
        });
      }
      function freezingPinPlacement(pixel, size, blockers) {
        const offsets = [[0,0], [0,-32], [32,0], [-32,0], [0,32],
          [32,-32], [-32,-32], [32,32], [-32,32]];
        const bounds = map.getSize();
        for (const [dx, dy] of offsets) {
          const box = {left:pixel.x + dx - size/2, right:pixel.x + dx + size/2,
            top:pixel.y + dy - size/2, bottom:pixel.y + dy + size/2};
          if (box.left < 2 || box.top < 2 || box.right > bounds.x - 2 || box.bottom > bounds.y - 2) continue;
          if (blockers.some(other => box.left < other.right + 4 && box.right > other.left - 4
            && box.top < other.bottom + 4 && box.bottom > other.top - 4)) continue;
          return {dx, dy, box};
        }
        return null;
      }
      function renderFreezingMap() {
        freezingLayer.clearLayers();
        if (!freezingMapVisible || !freezingData) return;
        const points = freezingData.points.filter(point =>
          Number.isFinite(point.latitude) && Number.isFinite(point.longitude));
        const forecastPoints = (freezingData.forecast_points || []).filter(point =>
          Number.isFinite(point.latitude) && Number.isFinite(point.longitude));
        const locationKey = point => `${point.latitude},${point.longitude}`;
        const currentLocations = new Set(points.map(locationKey));
        const visibleForecastPoints = freezingData.status === 'current'
          ? forecastPoints.filter(point => !currentLocations.has(locationKey(point)))
          : forecastPoints;
        renderFreezingRoads(visibleForecastPoints, true);
        if (freezingData.status !== 'forecast') renderFreezingRoads(points);
        const forecastByLocation = new Map(visibleForecastPoints.map(point => [locationKey(point), point]));
        const currentPixels = freezingData.status === 'forecast' ? []
          : points.map(point => map.latLngToContainerPoint([point.latitude, point.longitude]));
        const forecastPixels = [];
        const pinBoxes = weatherLabelBoxes();
        const markers = freezingData.status === 'forecast'
          ? points.map(point => ({point, forecast:true, future:point}))
          : [...points.map(point => ({point, forecast:false,
               future:forecastByLocation.get(locationKey(point))})),
             ...visibleForecastPoints.filter(point => !currentLocations.has(locationKey(point)))
               .map(point => ({point, forecast:true, future:point}))];
        for (const {point, forecast, future} of markers) {
          const pixel = map.latLngToContainerPoint([point.latitude, point.longitude]);
          if (forecast) {
            if ([...forecastPixels, ...currentPixels].some(other =>
              Math.hypot(pixel.x - other.x, pixel.y - other.y) < 56)) continue;
          }
          const size = forecast ? 24 : 28;
          const placement = freezingPinPlacement(pixel, size, pinBoxes);
          if (!placement) continue;
          if (forecast) forecastPixels.push(pixel);
          pinBoxes.push(placement.box);
          const icon = L.divIcon({className:'',
            html:`<span class="freezing-map-point${forecast ? ' is-forecast' : ''}" aria-hidden="true">❄</span>`,
            iconSize:[size,size], iconAnchor:[size/2 - placement.dx,size/2 - placement.dy]});
          const marker = L.marker([point.latitude, point.longitude], {
            icon, pane:'freezingPoints', title:forecast ? 'Forecast freezing air' : 'Freezing air'
          });
          const currentReading = forecast ? ''
            : `<span class="freezing-sample-reading">${freezingData.status === 'recent' ? 'Recent freeze' : 'Freezing now'}: ${Math.round(point.temperature_f)}°F${freezingData.status === 'recent' ? ` · ${escape(time(point.valid_at))}` : ''}</span>`;
          const forecastReading = future
            ? `<span class="freezing-sample-reading">Forecast freeze: ${Math.round(future.temperature_f)}°F · ${escape(time(future.valid_at))}</span>` : '';
          marker.bindPopup(`<strong>${escape(point.name)}</strong>${currentReading}${forecastReading}`
            + `<br><small>Modeled air temperature, not a pavement or ice reading.</small>`,
            {className:'freezing-sample-popup',maxWidth:240});
          freezingLayer.addLayer(marker);
        }
        if (!map.hasLayer(freezingLayer)) freezingLayer.addTo(map);
        syncTopControlRoom();
      }
      function showFreezingMap(focus = false) {
        if (!freezingData) return;
        const points = freezingData.points.filter(point =>
          Number.isFinite(point.latitude) && Number.isFinite(point.longitude));
        if (!points.length) return;
        freezingMapVisible = true;
        renderFreezingMap();
        if (focus) map.fitBounds(freezingLayer.getBounds(), {
          paddingTopLeft:[20, 165], paddingBottomRight:[20, 90], maxZoom:13
        });
      }
      async function removeMine(report, button) {
        if (!owned[report.id]) return;
        if (!window.confirm('Remove this report from the public map?')) return;
        button.disabled = true;
        try {
          const response = await fetch(reportsEndpoint + '/' + report.id, {method:'DELETE',
            headers:{'X-Report-Delete-Token':owned[report.id]}});
          const body = await response.json();
          if (!response.ok) throw Error(body.error?.message || 'Could not remove report');
          delete owned[report.id]; saveOwned(); map.closePopup(); await updateReports();
        } catch (error) { button.textContent = error.message; button.disabled = false; }
      }
      function renderMine(reports) {
        const list = document.getElementById('report-mine-list'); list.replaceChildren();
        const mine = reports.filter(report => owned[report.id]);
        if (!mine.length) { list.textContent = 'No active reports from this browser.'; return; }
        for (const report of mine) {
          const row = document.createElement('div'); row.className = 'report-mine-item';
          const title = document.createElement('div');
          title.textContent = `${labels[report.category] || 'Road condition'} · expires ${time(report.expires_at)}`;
          const button = document.createElement('button'); button.type = 'button'; button.textContent = 'Remove from map';
          button.addEventListener('click', () => removeMine(report, button));
          const share = document.createElement('button'); share.type = 'button';
          share.className = 'community-share'; share.textContent = 'Share report';
          share.addEventListener('click', () => shareReport(report, share));
          const actions = document.createElement('div'); actions.className = 'report-mine-actions';
          actions.append(share, button); row.append(title, actions); list.appendChild(row);
        }
      }
      async function updateFreezing() {
        try {
          const response = await fetch(freezingEndpoint + regionQuery);
          if (!response.ok) throw Error('unavailable');
          const data = await response.json();
          if (data.status === 'none' || !data.count) {
            freezingData = null; clearFreezingMap();
            freezingBanner.hidden = true; restoreFreezing.hidden = true; freezeDismissed = null;
            try { localStorage.removeItem(freezeDismissKey); } catch (_) {}
            return;
          }
          caution.dataset.status = data.status;
          const currentLocations = new Set((data.points || []).map(point => `${point.latitude},${point.longitude}`));
          const hasForecast = Array.isArray(data.forecast_points) && data.forecast_points.some(point =>
            data.status !== 'current' || !currentLocations.has(`${point.latitude},${point.longitude}`));
          caution.dataset.fullLabel = data.status === 'current'
            ? (hasForecast ? '❄ Freezing now + forecast · ice possible' : '❄ Freezing air · ice possible')
            : data.status === 'recent'
              ? (hasForecast ? '❄ Recent + forecast freeze · ice possible' : '❄ Recent freeze · ice may linger')
            : '❄ Freezing forecast · ice possible';
          caution.dataset.shortLabel = data.status === 'current' ? '❄ Ice possible'
            : data.status === 'recent' ? (hasForecast ? '❄ Ice possible' : '❄ Ice may linger')
            : '❄ Ice forecast';
          syncTopControlRoom();
          caution.setAttribute('aria-label', `${caution.dataset.fullLabel}. ${data.count} modeled cold-air road locations. Focus on map.`);
          freezingData = data;
          const dismissed = Boolean(freezeDismissed && freezeDismissed.status === data.status
            && Number(freezeDismissed.until) > Date.now());
          freezingBanner.hidden = dismissed;
          restoreFreezing.hidden = !dismissed;
          if (dismissed) clearFreezingMap();
          else showFreezingMap();
        } catch (_) { freezingBanner.hidden = true; restoreFreezing.hidden = true; clearFreezingMap(); }
      }
      caution.addEventListener('click', event => { event.stopPropagation(); showFreezingMap(true); });
      dismissFreezing.addEventListener('click', event => {
        event.stopPropagation();
        freezeDismissed = {status:caution.dataset.status, until:Date.now() + 6*60*60*1000};
        try { localStorage.setItem(freezeDismissKey, JSON.stringify(freezeDismissed)); } catch (_) {}
        freezingBanner.hidden = true;
        restoreFreezing.hidden = false;
        clearFreezingMap();
      });
      restoreFreezing.addEventListener('click', event => {
        event.stopPropagation();
        freezeDismissed = null;
        try { localStorage.removeItem(freezeDismissKey); } catch (_) {}
        restoreFreezing.hidden = true;
        freezingBanner.hidden = false;
        showFreezingMap(true);
      });
      async function shareReport(report, button) {
        const url = new URL(window.location.pathname, window.location.origin);
        url.searchParams.set('region', report.region);
        url.searchParams.set('report', String(report.id));
        const link = url.toString();
        const title = labels[report.category] || 'Road condition';
        const text = `${title}${report.location_note ? ' · ' + report.location_note : ''} · Community report, unverified`;
        if (typeof navigator.share === 'function') {
          try {
            await navigator.share({title, text, url:link});
            window.crestmapTrack?.('share', {method:'native', content_type:'community_report'});
            return;
          } catch (error) { if (error?.name === 'AbortError') return; }
        }
        try {
          await navigator.clipboard.writeText(link);
          window.crestmapTrack?.('share', {method:'copy_link', content_type:'community_report'});
          button.textContent = 'Link copied';
          window.setTimeout(() => { button.textContent = 'Share report'; }, 1800);
        } catch (_) { window.prompt('Share community report link', link); }
      }
      async function updateReports() {
        try {
          const response = await fetch(reportsEndpoint + regionQuery, {cache:'no-store'});
          if (!response.ok) throw Error('unavailable');
          const data = await response.json();
          const openReportId = layer.getLayers().find(marker => marker.isPopupOpen())?.communityReportId;
          layer.clearLayers();
          renderMine(data.reports || []);
          let linkedMarker = null, reopenMarker = null;
          for (const report of data.reports || []) {
            const icon = L.divIcon({className:'',html:categoryIcon(report.category),
              iconSize:[30,30],iconAnchor:[15,15]});
            const marker = L.marker([report.latitude,report.longitude], {icon, zIndexOffset:350,
              title:`${labels[report.category] || 'Road condition'} community report`});
            marker.communityReportId = report.id;
            const popup = document.createElement('div'); popup.className = 'community-popup';
            popup.innerHTML = `<strong>${escape(labels[report.category] || 'Road condition')}</strong>`
              + `<small>Community · unverified · Seen ${escape(time(report.observed_at))}</small>`
              + (report.location_note ? `<div>${escape(report.location_note)}</div>` : '')
              + (report.note ? `<div>${escape(report.note)}</div>` : '')
              + `<small>Expires ${escape(time(report.expires_at))} · community votes help remove inaccurate reports</small>`;
            const action = document.createElement('button'); action.type='button';
            if (owned[report.id]) {
              action.textContent = 'Remove my report';
              action.addEventListener('click', () => removeMine(report, action));
              popup.appendChild(action);
            } else {
              const actions = document.createElement('div'); actions.className = 'community-popup-actions';
              const feedback = document.createElement('span'); feedback.className = 'community-popup-feedback';
              feedback.setAttribute('role', 'status'); feedback.setAttribute('aria-live', 'polite');
              const up = document.createElement('button'); up.type = 'button'; up.dataset.vote = 'up';
              const down = document.createElement('button'); down.type = 'button'; down.dataset.vote = 'down';
              const updateVoteButtons = current => {
                up.textContent = `👍 Still there · ${current.confirmation_count}`;
                down.textContent = `👎 Inaccurate · ${current.downvote_count || 0}`;
                for (const button of [up, down]) {
                  const chosen = votes[report.id] === button.dataset.vote;
                  button.classList.toggle('is-voted', chosen);
                  button.setAttribute('aria-pressed', String(chosen));
                }
              };
              updateVoteButtons(report);
              for (const button of [up, down]) {
                button.addEventListener('click', async () => {
                  up.disabled = down.disabled = true;
                  try {
                    const response = await fetch(reportsEndpoint + '/' + report.id + '/vote', {
                      method:'POST', headers:{'Content-Type':'application/json'},
                      body:JSON.stringify({vote:button.dataset.vote})});
                    const body = await response.json();
                    if (!response.ok) throw Error(body.error?.message || 'Could not save vote');
                    votes[report.id] = button.dataset.vote; saveVotes();
                    if (body.hidden) { map.closePopup(); await updateReports(); return; }
                    updateVoteButtons(body);
                    feedback.textContent = 'Vote saved. You can change it.';
                  } catch (error) { feedback.textContent = error.message; }
                  finally { up.disabled = down.disabled = false; }
                });
              }
              actions.append(up, down); popup.append(actions, feedback);
            }
            const share = document.createElement('button'); share.type = 'button';
            share.className = 'community-share'; share.textContent = 'Share report';
            share.addEventListener('click', () => shareReport(report, share));
            popup.appendChild(share);
            marker.bindPopup(popup, {className:'community-map-popup', maxWidth:280});
            layer.addLayer(marker);
            if (report.id === linkedReportId) linkedMarker = marker;
            if (report.id === openReportId) reopenMarker = marker;
          }
          if (linkedReportId && !linkedReportResolved) {
            linkedReportResolved = true;
            if (linkedMarker) {
              map.setView(linkedMarker.getLatLng(), Math.max(map.getZoom(), 14), {animate:false});
              linkedMarker.openPopup();
            } else {
              L.popup().setLatLng(map.getCenter())
                .setContent('This community report is no longer available.').openOn(map);
            }
          } else if (reopenMarker) reopenMarker.openPopup();
        } catch (_) { /* Keep the last successfully loaded set until the next poll. */ }
      }
      function clearLocationPrompt() {
        locationSection.classList.remove('needs-location');
        locationButton.removeAttribute('aria-invalid');
      }
      function openPanel() { picking = false; picker.hidden = true; panel.hidden = false; document.getElementById('report-open').hidden = true; status.textContent = ''; }
      function closePanel() {
        panel.hidden = true; picker.hidden = true; document.getElementById('report-open').hidden = false;
        picking = false; selected = null; if (pin) { map.removeLayer(pin); pin = null; }
        panel.reset(); clearLocationPrompt(); locationText.textContent = 'No location selected yet';
        document.getElementById('report-pick').textContent = '⌖  Pick location on map';
      }
      document.getElementById('report-open').addEventListener('click', openPanel);
      document.getElementById('report-cancel').addEventListener('click', closePanel);
      document.addEventListener('pointerdown', event => {
        if (!panel.hidden && !panel.contains(event.target)
            && !(pin && pin.getElement()?.contains(event.target))) closePanel();
      }, true);
      document.addEventListener('keydown', event => {
        if (event.key === 'Escape' && (!panel.hidden || !picker.hidden)) closePanel();
      });
      document.getElementById('report-my-open').addEventListener('click', () => {
        const mine = document.getElementById('report-mine'); mine.open = true;
        mine.scrollIntoView({block:'nearest',behavior:'smooth'});
      });
      function beginPicking() {
        clearLocationPrompt(); panel.hidden = true; picker.hidden = false; status.textContent = '';
        document.getElementById('report-open').hidden = true;
        document.getElementById('report-use').disabled = !selected;
        document.getElementById('report-picker-status').textContent = selected
          ? 'Tap elsewhere or drag the pin to adjust the location.'
          : 'Tap the road where you saw it. Tap again or drag the pin to adjust.';
        setTimeout(() => { picking = true; }, 0);
      }
      document.getElementById('report-pick').addEventListener('click', event => {
        event.stopPropagation(); beginPicking();
      });
      document.getElementById('report-use').addEventListener('click', () => {
        if (!selected) return;
        picking = false; picker.hidden = true; panel.hidden = false;
        locationText.textContent = `Pin at ${selected.lat.toFixed(5)}, ${selected.lng.toFixed(5)} · tap pin to adjust`;
        document.getElementById('report-pick').textContent = '⌖  Change location on map';
      });
      document.getElementById('report-picker-cancel').addEventListener('click', () => {
        picking = false; picker.hidden = true; panel.hidden = false;
      });
      function placementIcon(category) {
        return L.divIcon({className:'report-placement-icon',html:categoryIcon(category,true),
          iconSize:[38,38],iconAnchor:[19,19]});
      }
      panel.querySelectorAll('input[name="report-condition"]').forEach(input => {
        input.addEventListener('change', () => { if (pin) pin.setIcon(placementIcon(input.value)); });
      });
      function placePin(latlng) {
        selected = latlng;
        if (pin) map.removeLayer(pin);
        const category = panel.querySelector('input[name="report-condition"]:checked').value;
        pin = L.marker(selected,{draggable:true,icon:placementIcon(category)}).addTo(map);
        pin.on('click', event => {
          event.originalEvent?.stopPropagation();
          if (!panel.hidden) beginPicking();
          else if (!picker.hidden) {
            pin.getElement()?.classList.add('is-moving');
            document.getElementById('report-picker-status').textContent =
              'Tap a new road spot to move this pin, or drag it into place.';
          }
        });
        pin.on('dragend', () => {
          selected = pin.getLatLng();
          document.getElementById('report-picker-status').textContent =
            `Pin at ${selected.lat.toFixed(5)}, ${selected.lng.toFixed(5)}. Drag or tap to adjust.`;
          locationText.textContent = `Pin at ${selected.lat.toFixed(5)}, ${selected.lng.toFixed(5)} · tap pin to adjust`;
        });
        document.getElementById('report-picker-status').textContent =
          `Pin at ${selected.lat.toFixed(5)}, ${selected.lng.toFixed(5)}. Drag or tap to adjust.`;
        document.getElementById('report-use').disabled = false;
      }
      map.getContainer().addEventListener('click', event => {
        if (!picking || (pin && pin.getElement()?.contains(event.target))
            || event.target.closest('.report-picker,.map-layer-menu,#locate-user,.freezing-banner,.road-weather-alert-shell,.road-weather-alert-details,.leaflet-control-container')) return;
        placePin(map.mouseEventToLatLng(event));
        event.preventDefault(); event.stopPropagation();
      }, true);
      panel.addEventListener('submit', async event => {
        event.preventDefault();
        if (!selected) {
          status.textContent = 'Pick a road location first.';
          locationText.textContent = 'Choose a spot on the map before posting.';
          locationSection.classList.remove('needs-location');
          void locationSection.offsetWidth;
          locationSection.classList.add('needs-location');
          locationButton.setAttribute('aria-invalid', 'true');
          locationButton.scrollIntoView({block:'center',behavior:'smooth'});
          locationButton.focus({preventScroll:true});
          return;
        }
        const submit = document.getElementById('report-submit'); submit.disabled = true;
        status.textContent = 'Posting…';
        const payload = {region:currentRegion, latitude:selected.lat, longitude:selected.lng,
          category:panel.querySelector('input[name="report-condition"]:checked').value,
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
          if (body.delete_token) { owned[body.id] = body.delete_token; saveOwned(); }
          closePanel(); updateReports();
        } catch (error) { status.textContent = error.message; }
        finally { submit.disabled = false; }
      });
      let freezingRenderFrame = null;
      function scheduleFreezingRender() {
        if (!freezingMapVisible || freezingRenderFrame !== null) return;
        freezingRenderFrame = requestAnimationFrame(() => {
          freezingRenderFrame = null;
          if (freezingMapVisible) renderFreezingMap();
        });
      }
      map.on('zoomend', scheduleFreezingRender);
      document.addEventListener('crestmap-road-weather-rendered', scheduleFreezingRender);
      updateFreezing(); updateReports();
      setInterval(() => { if (!document.hidden) updateFreezing(); }, 15*60*1000);
      setInterval(() => { if (!document.hidden) updateReports(); }, 60*1000);
      document.addEventListener('visibilitychange', () => { if (!document.hidden) { updateFreezing(); updateReports(); } });
    })();
"""
