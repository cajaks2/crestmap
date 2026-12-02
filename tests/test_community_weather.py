import base64
import datetime as dt
import math
import sqlite3

from fastapi.testclient import TestClient

from app import WebSettings, create_app
from freezing_caution import FORECAST_LOOKAHEAD_SECONDS, RECENT_LOOKBACK_SECONDS, freezing_caution
from generate_live_map import FREEZING_ROAD_GEOMETRY
from road_reports import (ROAD_REPORT_ACTIONS_TOTAL, RoadReportError, confirm_report,
                          flag_report, get_active_report, list_active_reports, submit_report)
from scrape_chp_traffic import connect_database
from temperature import PRIORITY_POINTS, RECENT_FREEZING_HOURS, ROAD_POINTS


NOW = dt.datetime(2026, 11, 21, 12, tzinfo=dt.timezone.utc)
ROAD_LAT, ROAD_LON = PRIORITY_POINTS['forest'][0][1:]


def payload(**overrides):
    return {'region': 'forest', 'category': 'ice', 'latitude': ROAD_LAT,
            'longitude': ROAD_LON, 'duration_hours': 2, 'observed_minutes_ago': 0,
            'location_note': "Near Newcomb's Ranch", 'note': 'Shady curve is slick.', **overrides}


def test_freezing_caution_uses_fresh_road_air_temperatures():
    assert RECENT_LOOKBACK_SECONDS == RECENT_FREEZING_HOURS * 3600
    point = {'name': "Newcomb's Ranch", 'latitude': ROAD_LAT, 'longitude': ROAD_LON,
             'road': True, 'kind': 'estimate',
             'temperature_f': 31, 'valid_at': NOW.isoformat(), 'forecast': []}
    current = freezing_caution({'region': 'forest', 'points': [point]}, NOW)
    assert current['status'] == 'current'
    assert (current['points'][0]['latitude'], current['points'][0]['longitude']) == (ROAD_LAT, ROAD_LON)
    six = freezing_caution({'region': 'forest', 'points': [
        {**point, 'name': f'Road sample {index}', 'latitude': ROAD_LAT + index * .001}
        for index in range(6)
    ]}, NOW)
    assert six['count'] == len(six['points']) == 6
    point['valid_at'] = (NOW - dt.timedelta(hours=2)).isoformat()
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'none'
    point['valid_at'] = NOW.isoformat()
    point['temperature_f'] = 33
    point['forecast'] = [{'valid_at': (NOW + dt.timedelta(hours=2)).isoformat(),
                          'temperature_f': 29}]
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'forecast'
    point['recent_freezing'] = [
        {'valid_at': (NOW - dt.timedelta(hours=11)).isoformat(), 'temperature_f': 20},
        {'valid_at': (NOW - dt.timedelta(hours=2)).isoformat(), 'temperature_f': 30},
    ]
    recent = freezing_caution({'region': 'forest', 'points': [point]}, NOW)
    assert recent['status'] == 'recent'
    assert recent['points'][0]['temperature_f'] == 30
    assert recent['forecast_points'][0]['temperature_f'] == 29
    assert recent['points'][0]['latitude'] == ROAD_LAT
    point['recent_freezing'] = [{'valid_at': (NOW - dt.timedelta(hours=48)).isoformat(), 'temperature_f': 24}]
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'recent'
    point['recent_freezing'] = [{'valid_at': (NOW - dt.timedelta(hours=49)).isoformat(), 'temperature_f': 24}]
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'forecast'
    point['road'] = False
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'none'


def test_freezing_contours_keep_future_samples_with_recent_freezing():
    point = {'name': "Newcomb's Ranch", 'latitude': ROAD_LAT, 'longitude': ROAD_LON,
             'road': True, 'kind': 'estimate', 'temperature_f': 40,
             'valid_at': NOW.isoformat(),
             'recent_freezing': [{'valid_at': (NOW - dt.timedelta(hours=2)).isoformat(),
                                  'temperature_f': 30}],
             'forecast': [{'valid_at': (NOW + dt.timedelta(hours=2)).isoformat(),
                           'temperature_f': 28}]}
    result = freezing_caution({'region': 'forest', 'points': [point]}, NOW)
    assert result['status'] == 'recent'
    assert result['points'][0]['temperature_f'] == 30
    assert result['forecast_points'][0]['temperature_f'] == 28
    from community_weather_ui import JS
    assert "renderFreezingRoads(visibleForecastPoints, true)" in JS
    assert "color:forecast ? '#83c7e5' : '#2e80b6'" in JS
    assert "color:forecast ? '#f5fcff' : '#edfaff',weight:forecast ? 9 : 13" in JS
    assert "color:forecast ? '#83c7e5' : '#2e80b6',weight:forecast ? 4 : 7" in JS
    assert "dashArray" not in JS
    assert "Recent + forecast freeze · ice possible" in JS
    assert "Freezing now + forecast · ice possible" in JS
    assert "map.createPane('freezingRoads').style.zIndex = '410'" in JS
    assert "map.createPane('freezingPoints').style.zIndex = '435'" in JS


def test_freezing_forecast_includes_later_hours_shown_in_temperature_popup():
    assert FORECAST_LOOKAHEAD_SECONDS == 6 * 3600
    point = {'name': 'Angeles Crest Highway near mile 57', 'latitude': ROAD_LAT,
             'longitude': ROAD_LON, 'road': True, 'kind': 'estimate',
             'temperature_f': 34, 'valid_at': NOW.isoformat(),
             'forecast': [
                 {'valid_at': (NOW + dt.timedelta(hours=2)).isoformat(), 'temperature_f': 32.3},
                 {'valid_at': (NOW + dt.timedelta(hours=4)).isoformat(), 'temperature_f': 31.6},
             ]}
    result = freezing_caution({'region': 'forest', 'points': [point]}, NOW)
    assert result['status'] == 'forecast'
    assert result['forecast_points'][0]['temperature_f'] == 31.6
    point['forecast'][1]['valid_at'] = (NOW + dt.timedelta(hours=7)).isoformat()
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'none'


def test_detailed_crest_geometry_tracks_sampled_highway():
    path = FREEZING_ROAD_GEOMETRY['forest']['crest'][0]
    assert len(path) > 1000
    for name, latitude, longitude in ROAD_POINTS['forest']:
        if not name.startswith('Angeles Crest Highway'):
            continue
        scale_x = 111_320 * math.cos(math.radians(latitude))
        distance = min(
            math.hypot(ax + fraction * dx, ay + fraction * dy)
            for first, second in zip(path, path[1:])
            for ax, ay, dx, dy in [(
                (first[1] - longitude) * scale_x,
                (first[0] - latitude) * 111_320,
                (second[1] - first[1]) * scale_x,
                (second[0] - first[0]) * 111_320,
            )]
            for fraction in [max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy)))]
        )
        assert distance < 15, (name, distance)


def test_report_expires_and_confirmation_extends_once(tmp_path):
    with connect_database(tmp_path / 'reports.sqlite') as conn:
        report = submit_report(conn, payload(), {}, '192.0.2.1', NOW)
        assert report['confirmation_count'] == 0
        assert list_active_reports(conn, 'forest', NOW + dt.timedelta(minutes=119))
        confirmed = confirm_report(conn, report['id'], {}, '192.0.2.2', NOW + dt.timedelta(minutes=90))
        assert confirmed['confirmation_count'] == 1
        assert list_active_reports(conn, 'forest', NOW + dt.timedelta(hours=3))
        assert not list_active_reports(conn, 'forest', NOW + dt.timedelta(hours=4))
        try:
            confirm_report(conn, report['id'], {}, '192.0.2.2', NOW + dt.timedelta(hours=2))
        except RoadReportError as exc:
            assert exc.code == 'already_confirmed'
        else:
            raise AssertionError('duplicate confirmation accepted')


def test_longer_community_report_durations(tmp_path):
    with connect_database(tmp_path / 'long-reports.sqlite') as conn:
        for hours in (48, 72):
            report = submit_report(conn, payload(duration_hours=hours), {},
                                   f'192.0.2.{hours}', NOW)
            assert report['duration_hours'] == hours
            assert any(item['id'] == report['id'] for item in
                       list_active_reports(conn, 'forest', NOW + dt.timedelta(hours=hours - 1)))
            assert not any(item['id'] == report['id'] for item in
                           list_active_reports(conn, 'forest', NOW + dt.timedelta(hours=hours)))


def test_votes_require_distinct_people_and_hide_bad_report(tmp_path):
    with connect_database(tmp_path / 'votes.sqlite') as conn:
        report = submit_report(conn, payload(), {}, '192.0.2.1', NOW)
        first = flag_report(conn, report['id'], {}, '192.0.2.2', NOW)
        assert first['downvote_count'] == 1
        try:
            flag_report(conn, report['id'], {}, '192.0.2.2', NOW)
        except RoadReportError as exc:
            assert exc.code == 'already_flagged'
        else:
            raise AssertionError('duplicate downvote accepted')
        try:
            flag_report(conn, report['id'], {}, '192.0.2.1', NOW)
        except RoadReportError as exc:
            assert exc.code == 'own_report'
        else:
            raise AssertionError('owner vote accepted')
        switched = confirm_report(conn, report['id'], {}, '192.0.2.2', NOW)
        assert switched['confirmation_count'] == 1
        assert switched['downvote_count'] == 0
        for ip in ('192.0.2.3', '192.0.2.4'):
            assert not flag_report(conn, report['id'], {}, ip, NOW).get('hidden')
        hidden = flag_report(conn, report['id'], {}, '192.0.2.5', NOW)
        assert hidden['hidden'] is True
        assert hidden['confirmation_count'] == 1
        assert hidden['downvote_count'] == 3
        assert list_active_reports(conn, 'forest', NOW) == []


def test_existing_report_table_gains_owner_key_column(tmp_path):
    database = tmp_path / 'legacy.sqlite'
    with sqlite3.connect(database) as conn:
        conn.execute('''CREATE TABLE road_reports (
            id INTEGER PRIMARY KEY, region TEXT, category TEXT, location_note TEXT,
            note TEXT, latitude REAL, longitude REAL, observed_at TEXT,
            created_at TEXT, expires_at TEXT, duration_hours INTEGER,
            status TEXT, ip_hash TEXT, user_agent TEXT)''')
        conn.execute('''CREATE TABLE road_report_confirmations (
            report_id INTEGER, ip_hash TEXT, created_at TEXT,
            PRIMARY KEY (report_id, ip_hash))''')
        conn.execute("INSERT INTO road_report_confirmations VALUES (1, 'old-vote', '2026-11-21')")
    with connect_database(database) as conn:
        columns = {row['name'] for row in conn.execute('PRAGMA table_info(road_reports)')}
        vote_columns = {row['name'] for row in conn.execute('PRAGMA table_info(road_report_confirmations)')}
        old_vote = conn.execute("SELECT vote FROM road_report_confirmations WHERE ip_hash = 'old-vote'").fetchone()
    assert 'delete_token_hash' in columns
    assert 'vote' in vote_columns
    assert old_vote['vote'] == 1


def test_report_api_and_map_controls(tmp_path):
    settings = WebSettings(database=tmp_path / 'web.sqlite', database_url=None,
                           hours=72, base_path='/', public_url='https://crestmap.us/',
                           google_analytics_id=None, service_version='test')
    with TestClient(create_app(settings)) as client:
        page = client.get('/')
        assert page.status_code == 200
        assert 'id="report-panel"' in page.text
        assert 'value="accident"' in page.text
        assert 'report-location-section.needs-location' in page.text
        assert 'id="freezing-caution"' in page.text
        assert '.freezing-dismiss,.road-weather-alert-dismiss{position:relative;font-size:0;line-height:0}' in page.text
        assert 'transform:translate(-50%,-50%) rotate(45deg)' in page.text
        assert 'id="freezing-restore"' in page.text
        assert "restoreFreezing.hidden = !dismissed" in page.text
        assert "topLeftControls.append(layerMenu, restoreFreezing)" in page.text
        assert 'id="freezing-map-toolbar"' not in page.text
        assert 'id="freezing-show-map"' not in page.text
        assert "caution.addEventListener('click', event => { event.stopPropagation(); showFreezingMap(true); })" in page.text
        assert 'id="freezing-map-close"' not in page.text
        assert 'if (dismissed) clearFreezingMap();' in page.text
        assert 'else showFreezingMap();' in page.text
        assert "map.createPane('freezingRoads').style.zIndex = '410'" in page.text
        assert "map.createPane('freezingPoints').style.zIndex = '435'" in page.text
        assert "pane:'freezingRoads',interactive:false" in page.text
        assert 'freezing-sample-tooltip' not in page.text
        assert '.leaflet-popup.freezing-sample-popup .leaflet-popup-content-wrapper' in page.text
        assert "className:'freezing-sample-popup'" in page.text
        assert '.freezing-map-point.is-forecast' in page.text
        assert "freezingData.status === 'current'" in page.text
        assert 'forecastPoints.filter(point => !currentLocations.has(locationKey(point)))' in page.text
        assert 'future:forecastByLocation.get(locationKey(point))' in page.text
        assert 'Forecast freeze: ${Math.round(future.temperature_f)}°F' in page.text
        response = client.post('/api/v1/road-reports', json=payload())
        assert response.status_code == 201, response.text
        report_id = response.json()['id']
        delete_token = response.json()['delete_token']
        listed = client.get('/api/v1/road-reports?region=forest')
        assert listed.status_code == 200
        assert listed.json()['reports'][0]['id'] == report_id
        assert 'ip_hash' not in listed.text
        assert 'delete_token' not in listed.text
        assert client.post(f'/api/v1/road-reports/{report_id}/confirm',
                           headers={'x-forwarded-for': '192.0.2.44'}).status_code == 200
        bad = client.post('/api/v1/road-reports', json=payload(latitude=0, longitude=0))
        assert bad.status_code == 400
        assert client.delete(f'/api/v1/road-reports/{report_id}',
                             headers={'X-Report-Delete-Token': 'wrong'}).status_code == 403
        assert client.delete(f'/api/v1/road-reports/{report_id}',
                             headers={'X-Report-Delete-Token': delete_token}).status_code == 200
        assert client.get('/api/v1/road-reports?region=forest').json()['reports'] == []


def test_shared_community_report_link_and_preview(tmp_path):
    settings = WebSettings(database=tmp_path / 'shared-report.sqlite', public_url='https://crestmap.us/')
    with TestClient(create_app(settings)) as client:
        created = client.post('/api/v1/road-reports', json=payload(duration_hours=72)).json()
        report_id = created['id']
        page = client.get('/', params={'region': 'forest', 'report': report_id})
        head = page.text.split('</head>', 1)[0]
        assert '<meta property="og:title" content="Black ice · Near Newcomb&#x27;s Ranch | Crestmap">' in head
        assert f'property="og:url" content="https://crestmap.us/?region=forest&amp;report={report_id}"' in head
        assert 'Shady curve is slick.' not in head
        assert 'Share report' in page.text
        assert 'linkedMarker.openPopup()' in page.text

        other_region = client.get('/', params={'region': 'malibu', 'report': report_id})
        assert 'Black ice · Near Newcomb' not in other_region.text.split('</head>', 1)[0]
        client.delete(f'/api/v1/road-reports/{report_id}',
                      headers={'X-Report-Delete-Token': created['delete_token']})
        removed = client.get('/', params={'region': 'forest', 'report': report_id})
        assert 'Black ice · Near Newcomb' not in removed.text.split('</head>', 1)[0]


def test_shared_report_lookup_expires_and_rejects_invalid_ids(tmp_path):
    with connect_database(tmp_path / 'shared-expiry.sqlite') as conn:
        report = submit_report(conn, payload(), {}, '192.0.2.51', NOW)
        assert get_active_report(conn, 'forest', str(report['id']), NOW)
        assert get_active_report(conn, 'forest', report['id'], NOW + dt.timedelta(hours=2)) is None
        assert get_active_report(conn, 'malibu', report['id'], NOW) is None
        assert get_active_report(conn, 'forest', '9' * 100, NOW) is None


def test_report_votes_and_metrics(tmp_path):
    previous = ROAD_REPORT_ACTIONS_TOTAL.copy()
    ROAD_REPORT_ACTIONS_TOTAL.clear()
    try:
        settings = WebSettings(database=tmp_path / 'metrics.sqlite', database_url=None,
                               hours=72, base_path='/', public_url='https://crestmap.us/',
                               google_analytics_id=None, service_version='test')
        with TestClient(create_app(settings)) as client:
            report = client.post('/api/v1/road-reports', json=payload()).json()
            report_id = report['id']
            assert 'crestmap_community_reports_active{region="forest",category="ice"} 1' in client.get('/metrics').text
            vote_path = f'/api/v1/road-reports/{report_id}/vote'
            headers = {'x-forwarded-for': '192.0.2.44'}
            down = client.post(vote_path, json={'vote': 'down'}, headers=headers)
            assert down.status_code == 200, down.text
            assert down.json()['downvote_count'] == 1
            assert client.post(vote_path, json={'vote': 'down'}, headers=headers).status_code == 409
            up = client.post(vote_path, json={'vote': 'up'}, headers=headers)
            assert up.status_code == 200, up.text
            assert up.json()['confirmation_count'] == 1
            assert up.json()['downvote_count'] == 0
            assert client.post(vote_path, json={'vote': 'up'}, headers=headers).status_code == 409
            assert client.post(vote_path, json={'vote': 'sideways'}, headers=headers).status_code == 400
            assert client.delete(f'/api/v1/road-reports/{report_id}',
                                 headers={'X-Report-Delete-Token': report['delete_token']}).status_code == 200
            metrics = client.get('/metrics').text
            for action in ('created', 'thumbs_up', 'thumbs_down', 'owner_removed'):
                assert f'crestmap_community_report_actions_total{{action="{action}",region="forest",category="ice"}} 1' in metrics
            assert 'crestmap_community_reports_active{region="forest",category="ice"} 0' in metrics
    finally:
        ROAD_REPORT_ACTIONS_TOTAL.clear()
        ROAD_REPORT_ACTIONS_TOTAL.update(previous)


def test_accident_report_is_listed_as_community_report(tmp_path):
    with connect_database(tmp_path / 'accident.sqlite') as conn:
        report = submit_report(conn, payload(category='accident'), {}, '192.0.2.1', NOW)
        assert report['category'] == 'accident'
        assert list_active_reports(conn, 'forest', NOW)[0]['category'] == 'accident'


def test_admin_can_delete_any_report(tmp_path):
    database = tmp_path / 'admin.sqlite'
    settings = WebSettings(database=database, database_url=None, hours=72, base_path='/',
                           public_url='https://crestmap.us/', google_analytics_id=None,
                           service_version='test', admin_username='admin', admin_password='secret')
    auth = base64.b64encode(b'admin:secret').decode()
    with TestClient(create_app(settings)) as client:
        report = client.post('/api/v1/road-reports', json=payload()).json()
        headers = {'Authorization': f'Basic {auth}', 'Origin': 'https://crestmap.us'}
        page = client.get('/admin/road-reports', headers=headers)
        assert page.status_code == 200
        assert 'Delete permanently' in page.text
        removed = client.post('/admin/road-reports', headers=headers,
                              data={'id': report['id'], 'action': 'delete'})
        assert removed.status_code == 200, removed.text
        assert client.get('/api/v1/road-reports?region=forest').json()['reports'] == []
