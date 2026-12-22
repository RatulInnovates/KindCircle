from datetime import UTC, datetime, timedelta

PHONE = "01712345678"


def body(**extra):
    when = (datetime.now(UTC) + timedelta(hours=6)).isoformat()
    return {
        "blood_group": "O+",
        "units_needed": 2,
        "urgency": "critical",
        "hospital_name": "Dhaka Medical College Hospital",
        "address_text": "Bakshibazar, Dhaka",
        "district": "Dhaka",
        "needed_by": when,
        "contact_phone": PHONE,
    } | extra


def create(client, headers, **extra):
    response = client.post("/api/v1/blood-requests", json=body(**extra), headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_and_privacy(client, make_user):
    requester, _, _ = make_user("requester")
    other, _, _ = make_user("requester")
    item = create(client, requester)
    assert item["status"] == "open" and item["contact_phone"] == PHONE
    url = f"/api/v1/blood-requests/{item['id']}"
    assert client.get(url, headers=requester).json()["contact_phone"] == PHONE
    assert client.get(url, headers=other).json()["contact_phone"] is None
    assert client.get(url).json()["contact_phone"] is None
    listed = client.get("/api/v1/blood-requests", params={"blood_group": "O+"}).json()
    assert all(row["contact_phone"] is None for row in listed["items"])


def test_create_rules(client, make_user):
    plain, _, _ = make_user()
    assert client.post("/api/v1/blood-requests", json=body(), headers=plain).status_code == 403
    requester, _, _ = make_user("requester")
    for bad in (
        {"units_needed": 0},
        {"contact_phone": "123"},
        {"district": "Nowhere"},
        {"needed_by": (datetime.now(UTC) - timedelta(hours=1)).isoformat()},
        {"blood_group": "Z+"},
    ):
        response = client.post("/api/v1/blood-requests", json=body(**bad), headers=requester)
        assert response.status_code == 422, bad


def test_list_puts_critical_first(client, make_user):
    requester, _, _ = make_user("requester")
    normal = create(client, requester, blood_group="AB-", urgency="normal")
    critical = create(client, requester, blood_group="AB-", urgency="critical")
    rows = client.get("/api/v1/blood-requests", params={"blood_group": "AB-"}).json()["items"]
    ids = [row["id"] for row in rows]
    assert ids.index(critical["id"]) < ids.index(normal["id"])
    mine = client.get("/api/v1/blood-requests", params={"mine": "true"}, headers=requester)
    assert {critical["id"], normal["id"]} <= {row["id"] for row in mine.json()["items"]}
    assert client.get("/api/v1/blood-requests", params={"mine": "true"}).status_code == 401


def test_status_flow_and_history(client, make_user):
    requester, _, _ = make_user("requester")
    stranger, _, _ = make_user("requester")
    url = f"/api/v1/blood-requests/{create(client, requester)['id']}"

    def move(who, to):
        return client.post(f"{url}/status", json={"to_status": to}, headers=who)

    assert move(stranger, "matched").status_code == 403
    assert move(requester, "completed").status_code == 409  # can't skip steps
    for step in ("matched", "in_progress", "completed"):
        assert move(requester, step).json()["status"] == step
    assert move(requester, "cancelled").status_code == 409  # finished is final
    history = client.get(f"{url}/history").json()
    assert [row["to_status"] for row in history] == ["open", "matched", "in_progress", "completed"]
    assert history[0]["from_status"] is None


def test_phone_formats(client, make_user):
    requester, _, _ = make_user("requester")
    for phone in ("01712345678", "8801712345678", "+8801712345678"):
        create(client, requester, contact_phone=phone)
    profile = client.patch(
        "/api/v1/users/me/profile", json={"phone": "01912345678"}, headers=requester
    )
    assert profile.status_code == 200
