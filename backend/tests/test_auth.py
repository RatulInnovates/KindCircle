import uuid


def test_register_login_refresh_logout(client, make_user):
    headers, email, tokens = make_user()
    me = client.get("/api/v1/auth/me", headers=headers).json()
    assert me["email"] == email and me["roles"] == ["user"]

    login = {"email": email.upper(), "password": "passw0rd!"}
    assert client.post("/api/v1/auth/login", json=login).status_code == 200
    wrong = client.post("/api/v1/auth/login", json={"email": email, "password": "nope"})
    assert wrong.status_code == 401

    used = {"refresh_token": tokens["refresh_token"]}
    fresh = client.post("/api/v1/auth/refresh", json=used)
    assert fresh.status_code == 200
    assert client.post("/api/v1/auth/refresh", json=used).status_code == 401  # one use only

    token = {"refresh_token": fresh.json()["refresh_token"]}
    assert client.post("/api/v1/auth/logout", json=token, headers=headers).status_code == 204
    assert client.post("/api/v1/auth/refresh", json=token).status_code == 401


def test_register_rules(client, make_user):
    _, email, _ = make_user()
    body = {"full_name": "Someone", "email": email, "password": "passw0rd!"}
    assert client.post("/api/v1/auth/register", json=body).status_code == 409
    weak = client.post("/api/v1/auth/register", json={**body, "password": "onlyletters"})
    assert weak.status_code == 422 and weak.json()["error"]["details"]


def test_long_password_is_not_truncated(client):
    email = f"{uuid.uuid4().hex[:12]}@example.com"
    body = {"full_name": "Long Pass", "email": email, "password": "a1" * 60}
    assert client.post("/api/v1/auth/register", json=body).status_code == 201
    almost = {"email": email, "password": "a1" * 59 + "b2"}
    assert client.post("/api/v1/auth/login", json=almost).status_code == 401


def test_login_is_rate_limited(client):
    body = {"email": "nobody@example.com", "password": "x"}
    codes = [client.post("/api/v1/auth/login", json=body).status_code for _ in range(11)]
    assert codes[-1] == 429 and set(codes[:10]) == {401}


def test_donor_needs_blood_group_and_location_is_rounded(client, make_user):
    headers, _, _ = make_user()
    profile_url = "/api/v1/users/me/profile"
    assert client.put("/api/v1/users/me/roles/donor", headers=headers).status_code == 422
    body = {"blood_group": "O+", "location_consent": True, "approx_lat": 23.81234,
            "approx_lng": 90.4}
    profile = client.patch(profile_url, json=body, headers=headers).json()["profile"]
    assert profile["approx_lat"] == 23.81 and profile["location_expires_at"]
    assert "donor" in client.put("/api/v1/users/me/roles/donor", headers=headers).json()["roles"]
    off = client.patch(profile_url, json={"location_consent": False}, headers=headers).json()
    assert off["profile"]["approx_lat"] is None
    assert client.put("/api/v1/users/me/roles/admin", headers=headers).status_code == 422
