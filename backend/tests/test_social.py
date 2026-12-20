PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


def new_post(client, headers, **extra):
    response = client.post("/api/v1/posts", json={"body": "Hello", **extra}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def test_post_vote_comment(client, make_user):
    author, _, _ = make_user()
    other, _, _ = make_user()
    post = new_post(client, author)
    url = f"/api/v1/posts/{post['id']}"

    assert client.post("/api/v1/posts", json={"body": "x"}).status_code == 401
    assert client.patch(url, json={"body": "hijack"}, headers=other).status_code == 403
    assert client.put(f"{url}/vote", json={"value": 1}, headers=other).json()["score"] == 1
    assert client.put(f"{url}/vote", json={"value": 1}, headers=other).json()["score"] == 1
    assert client.put(f"{url}/vote", json={"value": -1}, headers=other).json()["score"] == -1
    assert client.delete(f"{url}/vote", headers=other).json() == {"score": 0, "my_vote": None}

    top = client.post(f"{url}/comments", json={"body": "Nice"}, headers=other).json()
    reply = {"body": "Thanks", "parent_id": top["id"]}
    child = client.post(f"{url}/comments", json=reply, headers=author).json()
    too_deep = {"body": "no", "parent_id": child["id"]}
    assert client.post(f"{url}/comments", json=too_deep, headers=author).status_code == 422
    listing = client.get(f"{url}/comments").json()
    assert listing["total"] == 1 and listing["items"][0]["replies"][0]["body"] == "Thanks"
    assert client.get(url).json()["comment_count"] == 2


def test_report_and_moderate(client, make_user):
    author, _, _ = make_user()
    reporter, _, _ = make_user()
    moderator, _, _ = make_user("moderator")
    post = new_post(client, author)
    report = {"target_type": "post", "target_id": post["id"], "reason": "spam"}

    filed = client.post("/api/v1/reports", json=report, headers=reporter)
    assert filed.status_code == 201
    assert client.post("/api/v1/reports", json=report, headers=reporter).status_code == 409
    assert client.get("/api/v1/moderation/reports", headers=reporter).status_code == 403

    url = f"/api/v1/moderation/reports/{filed.json()['id']}"
    done = client.patch(url, json={"action": "remove"}, headers=moderator)
    assert done.json()["status"] == "actioned"
    assert client.get(f"/api/v1/posts/{post['id']}").status_code == 404
    assert client.patch(url, json={"action": "dismiss"}, headers=moderator).status_code == 409


def test_upload_checks_content_not_name(client, make_user):
    headers, _, _ = make_user()
    other, _, _ = make_user()

    def upload(name, data):
        return client.post("/api/v1/media", files={"file": (name, data)}, headers=headers)

    assert upload("virus.jpg", b"MZ not an image").status_code == 415
    assert upload("big.png", PNG + b"0" * (5 * 1024 * 1024)).status_code == 413
    stored = upload("photo.png", PNG)
    assert stored.status_code == 201
    assert client.get(stored.json()["url"]).content == PNG
    assert client.get("/api/v1/media/files/..%2F..%2Ftest.db").status_code == 404

    mine = new_post(client, headers, media_ids=[stored.json()["id"]])
    assert mine["media"][0]["kind"] == "image"
    stolen = {"body": "x", "media_ids": [stored.json()["id"]]}
    assert client.post("/api/v1/posts", json=stolen, headers=other).status_code == 422
