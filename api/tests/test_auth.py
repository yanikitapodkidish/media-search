from fastapi.testclient import TestClient
from app.server import app

client = TestClient(app)


def test_register_and_login():
    # Регистрация пользователя
    response = client.post(
        "/register",
        json={"username": "testuser", "password": "securepassword"}
    )
    assert response.status_code == 200
    assert response.json() == {"msg": "User registered successfully"}

    # Логин и получение токена
    response = client.post(
        "/login",
        data={"username": "testuser", "password": "securepassword"}
    )
    assert response.status_code == 200
    access_token = response.json()["access_token"]

    # Доступ к защищенному ресурсу
    response = client.get(
        "/protected",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert response.status_code == 200
    assert response.json() == {
        "msg": "You have access to this protected route."}
