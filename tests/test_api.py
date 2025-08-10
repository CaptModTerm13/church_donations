import pytest
from app import create_app, db
from app.models import Donation
from datetime import date

@pytest.fixture()
def app_client(tmp_path):
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite://', 'WTF_CSRF_ENABLED': False})
    with app.app_context():
        db.create_all()
    yield app.test_client()


def test_create_and_get_donation(app_client):
    resp = app_client.post('/api/donations', json={
        'date_of_payment': '2024-01-01',
        'payee_name': 'John Doe',
        'offered_amount': 500,
        'installment1': 100,
        'installment2': 50,
        'installment4': 25
    })
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['total_amount'] == 175

    get_resp = app_client.get(f"/api/donations/{data['id']}")
    assert get_resp.status_code == 200
    get_data = get_resp.get_json()
    assert get_data['payee_name'] == 'John Doe'


def test_update_donation(app_client):
    resp = app_client.post('/api/donations', json={
        'date_of_payment': '2024-01-02',
        'payee_name': 'Jane Doe',
        'offered_amount': 200,
        'installment1': 50
    })
    donation_id = resp.get_json()['id']

    upd = app_client.put(f'/api/donations/{donation_id}', json={'installment2': 30, 'installment4': 20})
    assert upd.status_code == 200
    upd_data = upd.get_json()
    assert upd_data['total_amount'] == 100  # 50 + 30 + 20


def test_reports_endpoints(app_client):
    # create some donations
    app_client.post('/api/donations', json={'date_of_payment': '2024-02-01', 'payee_name': 'A', 'offered_amount': 100, 'installment1': 50})
    app_client.post('/api/donations', json={'date_of_payment': '2024-02-01', 'payee_name': 'B', 'offered_amount': 200, 'installment1': 100})

    summary = app_client.get('/api/reports/summary')
    assert summary.status_code == 200
    sdata = summary.get_json()
    assert sdata['total_received'] == 150  # only installment sums

    day = app_client.get('/api/reports/day/2024-02-01')
    assert day.status_code == 200
    assert day.get_json()['total_received'] == 150

    person = app_client.get('/api/reports/person?name=A')
    assert person.status_code == 200
    pdata = person.get_json()
    assert pdata['total_received'] == 50
