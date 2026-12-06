from tests.conftest import auth_headers


def test_user_b_cannot_access_user_a_application(client):
    headers_a = auth_headers(client, "a@example.com")
    headers_b = auth_headers(client, "b@example.com")

    r = client.post("/applications", json={"company": "Google", "role": "Intern"}, headers=headers_a)
    assert r.status_code == 201
    app_id = r.json()["id"]

    # A can see it
    assert client.get(f"/applications/{app_id}", headers=headers_a).status_code == 200

    # B cannot read, edit, or delete it
    assert client.get(f"/applications/{app_id}", headers=headers_b).status_code == 404
    assert client.patch(f"/applications/{app_id}", json={"status": "offer"}, headers=headers_b).status_code == 404
    assert client.delete(f"/applications/{app_id}", headers=headers_b).status_code == 404

    # B's list is empty
    assert client.get("/applications", headers=headers_b).json() == []

    # and it still exists for A, unchanged
    r = client.get(f"/applications/{app_id}", headers=headers_a)
    assert r.json()["status"] == "applied"