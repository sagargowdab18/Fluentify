import pytest
from app import create_app

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    rv = client.get('/api/health')
    assert rv.status_code == 200
    assert rv.json['status'] == 'ok'

def test_mode_switch(client):
    # Switch to interview mode
    rv = client.post('/api/mode', json={'session_id': 'test-123', 'mode': 'interview'})
    assert rv.status_code == 200
    assert rv.json['status'] == 'switched'
    assert rv.json['mode'] == 'interview'

def test_chat_endpoint_missing_message(client):
    rv = client.post('/api/chat', json={'session_id': 'test-123'})
    assert rv.status_code == 400
    assert 'message is required' in rv.json['error']

def test_chat_endpoint_response_structure(client):
    rv = client.post('/api/chat', json={'session_id': 'test-123', 'message': 'Hello!'})
    assert rv.status_code == 200
    assert 'response' in rv.json
    assert 'intent' in rv.json
    assert 'grammar' in rv.json
    assert type(rv.json['grammar']) is dict
    assert 'has_errors' in rv.json['grammar']
