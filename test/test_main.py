from fastapi.testclient import TestClient
from fastapi import status
from ..main import app

client = TestClient(app)


def test_create_session():
    request_data = {'session_user': 'test_user'}
    response = client.post("/sessions", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    json: dict = response.json()
    assert json['session_user'] == 'test_user'
    assert json['session_id'] == 1
    assert json['created_at'] is not None


def test_create_session_with_no_user():
    response = client.post("/sessions", json=None)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_create_session_with_empty_user():
    response = client.post("/sessions", json={'session_user': ''})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_add_message_to_session():
    request_data = {'role': 'user', 'content': 'test_message'}
    response = client.post("/sessions/1/messages", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_add_message_to_session_with_invalid_role():
    request_data = {'role': 'invalid', 'content': 'test_message'}
    response = client.post("/sessions/1/messages", json=request_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_add_message_to_session_with_no_content():
    request_data = {'role': 'user', 'content': ''}
    response = client.post("/sessions/1/messages", json=request_data)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_add_message_to_session_with_unknown_session_id():
    request_data = {'role': 'user', 'content': 'test_message'}
    response = client.post("/sessions/2/messages", json=request_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_messages():
    response = client.get("/sessions/1/messages")
    assert response.status_code == status.HTTP_200_OK
    json: list = response.json()
    assert json is not None
    assert len(json) == 1
    assert json[0]['content'] == 'test_message'
    assert json[0]['role'] == 'user'


def test_get_messages_for_user_role():
    response = client.get("/sessions/1/messages?role=user")
    assert response.status_code == status.HTTP_200_OK
    json: list = response.json()
    assert json is not None
    assert len(json) == 1
    assert json[0]['content'] == 'test_message'
    assert json[0]['role'] == 'user'


def test_get_messages_for_assistant_role():
    response = client.get("/sessions/1/messages?role=assistant")
    assert response.status_code == status.HTTP_200_OK
    json: list = response.json()
    assert json is not None
    assert len(json) == 0


def test_get_messages_for_unknown_role():
    response = client.get("/sessions/1/messages?role=unknown")
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_get_messages_with_unknown_session_id():
    response = client.get("/sessions/2/messages")
    assert response.status_code == status.HTTP_404_NOT_FOUND
