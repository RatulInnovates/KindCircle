def test_stats_are_public_counts(client, make_user):
    before = client.get("/api/v1/stats").json()
    headers, _, _ = make_user("donor")
    client.post("/api/v1/posts", json={"body": "Hello"}, headers=headers)
    after = client.get("/api/v1/stats").json()
    assert set(after) == {"members", "posts", "donors"}
    assert after["members"] == before["members"] + 1
    assert after["posts"] == before["posts"] + 1
    assert after["donors"] == before["donors"] + 1
