import base64
import datetime as dt
import sqlite3

from fastapi.testclient import TestClient

from app import WebSettings, create_app
from freezing_caution import freezing_caution
from road_reports import RoadReportError, list_active_reports, submit_report, confirm_report
from scrape_chp_traffic import connect_database
from temperature import PRIORITY_POINTS


NOW = dt.datetime(2026, 11, 21, 12, tzinfo=dt.timezone.utc)
ROAD_LAT, ROAD_LON = PRIORITY_POINTS['forest'][0][1:]


def payload(**overrides):
    return {'region': 'forest', 'category': 'ice', 'latitude': ROAD_LAT,
            'longitude': ROAD_LON, 'duration_hours': 2, 'observed_minutes_ago': 0,
            'location_note': "Near Newcomb's Ranch", 'note': 'Shady curve is slick.', **overrides}


def test_freezing_caution_uses_fresh_road_air_temperatures():
    point = {'name': "Newcomb's Ranch", 'road': True, 'kind': 'estimate',
             'temperature_f': 31, 'valid_at': NOW.isoformat(), 'forecast': []}
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'current'
    point['valid_at'] = (NOW - dt.timedelta(hours=2)).isoformat()
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'none'
    point['valid_at'] = NOW.isoformat()
    point['temperature_f'] = 35
    point['forecast'] = [{'valid_at': (NOW + dt.timedelta(hours=2)).isoformat(),
                          'temperature_f': 29}]
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'forecast'
    point['recent_freezing'] = [
        {'valid_at': (NOW - dt.timedelta(hours=7)).isoformat(), 'temperature_f': 20},
        {'valid_at': (NOW - dt.timedelta(hours=2)).isoformat(), 'temperature_f': 30},
    ]
    recent = freezing_caution({'region': 'forest', 'points': [point]}, NOW)
    assert recent['status'] == 'recent'
    assert recent['points'][0]['temperature_f'] == 30
    point['recent_freezing'] = [{'valid_at': (NOW - dt.timedelta(hours=7)).isoformat(), 'temperature_f': 20}]
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'forecast'
    point['road'] = False
    assert freezing_caution({'region': 'forest', 'points': [point]}, NOW)['status'] == 'none'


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


def test_existing_report_table_gains_owner_key_column(tmp_path):
    database = tmp_path / 'legacy.sqlite'
    with sqlite3.connect(database) as conn:
        conn.execute('''CREATE TABLE road_reports (
            id INTEGER PRIMARY KEY, region TEXT, category TEXT, location_note TEXT,
            note TEXT, latitude REAL, longitude REAL, observed_at TEXT,
            created_at TEXT, expires_at TEXT, duration_hours INTEGER,
            status TEXT, ip_hash TEXT, user_agent TEXT)''')
    with connect_database(database) as conn:
        columns = {row['name'] for row in conn.execute('PRAGMA table_info(road_reports)')}
    assert 'delete_token_hash' in columns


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
