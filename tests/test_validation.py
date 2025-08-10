import pytest
from app import create_app, db

@pytest.fixture()
def client():
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite://', 'WTF_CSRF_ENABLED': False})
    with app.app_context():
        db.create_all()
    return app.test_client()


def test_missing_required_fields(client):
    r = client.post('/api/donations', json={'payee_name': 'X'})
    assert r.status_code == 400
    assert 'Missing required fields' in r.get_json()['error']


def test_invalid_date(client):
    r = client.post('/api/donations', json={'date_of_payment': '2024-13-01', 'payee_name': 'X', 'offered_amount': 10})
    assert r.status_code == 400
    assert 'YYYY-MM-DD' in r.get_json()['error']


def test_negative_amounts(client):
    r = client.post('/api/donations', json={'date_of_payment': '2024-01-01', 'payee_name': 'X', 'offered_amount': -5})
    assert r.status_code == 400
    assert 'cannot be negative' in r.get_json()['error']


def test_empty_payee_name(client):
    r = client.post('/api/donations', json={'date_of_payment': '2024-01-01', 'payee_name': '   ', 'offered_amount': 5})
    assert r.status_code == 400
    assert 'payee_name cannot be empty' in r.get_json()['error']
