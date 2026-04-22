import pytest
from werkzeug.datastructures import FileStorage
import io
from app import create_app

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_transcribe_missing_audio(client):
    rv = client.post('/api/transcribe', data={})
    assert rv.status_code == 400
    assert 'No audio part' in rv.json['error']

def test_transcribe_unsupported_format(client):
    data = {
        'audio': (io.BytesIO(b"dummy audio data"), 'test.txt')
    }
    rv = client.post('/api/transcribe', data=data, content_type='multipart/form-data')
    # Because we handle "Unsupported audio format" internally as a 500 or 200 with error?
    # Wait, in the route we do `if "error" in result: return jsonify(result), 500`. 
    # Let's check status code
    assert rv.status_code == 500
    assert 'Unsupported audio format' in rv.json['error']
