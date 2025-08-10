import pytest
from app import create_app, db

@pytest.fixture()
def client():
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite://', 'WTF_CSRF_ENABLED': False})
    with app.app_context():
        db.create_all()
    return app.test_client()


def test_index_page_loads(client):
    r = client.get('/')
    assert r.status_code == 200
    assert b'New Donation' in r.data


def test_reports_page_loads(client):
    r = client.get('/reports')
    assert r.status_code == 200
    assert b'Reports' in r.data
