from datetime import date, timedelta


def donor(client, make_user, group="O+", consent=True, last_donated=None, available=True):
    headers, _, _ = make_user("donor")
    body = {"blood_group": group, "is_donor_available": available, "location_consent": consent}
    if last_donated:
        body["last_donation_date"] = last_donated.isoformat()
    assert client.patch("/api/v1/users/me/profile", json=body, headers=headers).status_code == 200
    return client.get("/api/v1/auth/me", headers=headers).json()["id"]


def search(client, headers, **params):
    return client.get("/api/v1/donors", params=params, headers=headers)


def ids(response):
    return {item["id"] for item in response.json()["items"]}


def test_donor_search_rules(client, make_user):
    eligible = donor(client, make_user, "O+")
    too_soon = donor(client, make_user, "O+", last_donated=date.today() - timedelta(days=30))
    long_ago = donor(client, make_user, "O+", last_donated=date.today() - timedelta(days=120))
    hidden = donor(client, make_user, "O+", consent=False)
    busy = donor(client, make_user, "O+", available=False)
    universal = donor(client, make_user, "O-")
    requester, _, _ = make_user("requester")

    found = ids(search(client, requester, blood_group="O+", compatible="false"))
    assert {eligible, long_ago} <= found
    assert not {too_soon, hidden, busy, universal} & found
    # An A+ patient can also receive O-, but not when compatible is switched off.
    assert universal in ids(search(client, requester, blood_group="A+"))
    assert universal not in ids(search(client, requester, blood_group="A+", compatible="false"))


def test_donor_search_is_for_requesters_only(client, make_user):
    plain, _, _ = make_user()
    assert search(client, plain, blood_group="O+").status_code == 403
    assert client.get("/api/v1/donors", params={"blood_group": "O+"}).status_code == 401
    requester, _, _ = make_user("requester")
    assert search(client, requester, blood_group="X+").status_code == 422
    item = (search(client, requester, blood_group="O+").json()["items"] or [{}])[0]
    assert "phone" not in item and "email" not in item
