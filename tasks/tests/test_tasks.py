import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from tasks.models import Task

pytestmark = pytest.mark.django_db


def _authenticated_client(username="kevin", password="supersecret123"):
    user = User.objects.create_user(username=username, password=password)
    client = APIClient()
    response = client.post("/api/auth/login/", {"username": username, "password": password})
    token = response.json()["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client, user


def test_tasks_requires_authentication():
    client = APIClient()
    response = client.get("/api/tasks/")
    assert response.status_code == 401


def test_create_and_list_task():
    client, _ = _authenticated_client()

    response = client.post(
        "/api/tasks/", {"title": "Aprender Django", "description": "Repasar DRF"}
    )
    assert response.status_code == 201

    response = client.get("/api/tasks/")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Aprender Django"


def test_user_only_sees_own_tasks():
    client1, user1 = _authenticated_client(username="user1")
    client1.post("/api/tasks/", {"title": "Tarea de user1"})

    client2, _ = _authenticated_client(username="user2")
    response = client2.get("/api/tasks/")
    assert response.status_code == 200
    assert response.json() == []


def test_user_cannot_access_others_task_detail():
    _, user1 = _authenticated_client(username="user1")
    task = Task.objects.create(owner=user1, title="Tarea privada")

    client2, _ = _authenticated_client(username="user2")
    response = client2.get(f"/api/tasks/{task.id}/")
    assert response.status_code == 404


def test_update_own_task_marks_completed():
    client, user = _authenticated_client()
    task = Task.objects.create(owner=user, title="Terminar el CV")

    response = client.patch(f"/api/tasks/{task.id}/", {"completed": True})
    assert response.status_code == 200
    task.refresh_from_db()
    assert task.completed is True
