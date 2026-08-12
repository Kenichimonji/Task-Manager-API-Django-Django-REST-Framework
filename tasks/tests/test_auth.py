import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_register_user():
    client = APIClient()
    response = client.post(
        "/api/auth/register/", {"username": "kevin", "password": "supersecret123"}
    )
    assert response.status_code == 201
    assert User.objects.filter(username="kevin").exists()


def test_register_password_too_short():
    client = APIClient()
    response = client.post("/api/auth/register/", {"username": "kevin", "password": "123"})
    assert response.status_code == 400


def test_login_returns_access_and_refresh_tokens():
    User.objects.create_user(username="kevin", password="supersecret123")
    client = APIClient()
    response = client.post(
        "/api/auth/login/", {"username": "kevin", "password": "supersecret123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access" in data
    assert "refresh" in data


def test_login_wrong_password():
    User.objects.create_user(username="kevin", password="supersecret123")
    client = APIClient()
    response = client.post("/api/auth/login/", {"username": "kevin", "password": "mala"})
    assert response.status_code == 401
