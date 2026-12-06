def test_register_and_login(client):
    r = client.post("/users/register", json={"email": "a@example.com", "password": "secret123"})
    assert r.status_code == 201

    r = client.post("/users/login", data={"username": "a@example.com", "password": "secret123"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password(client):
    client.post("/users/register", json={"email": "a@example.com", "password": "secret123"})
    r = client.post("/users/login", data={"username": "a@example.com", "password": "wrongpass"})
    assert r.status_code == 401