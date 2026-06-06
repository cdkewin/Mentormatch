"""Profile viewing and updating."""
from tests.conftest import auth_header, register


def test_me_includes_student_profile(client):
    register(client, "s@uni.ro", role="student", field="Engineering",
             idea_stage="prototype", help_needed="funding")
    me = client.get("/me", headers=auth_header(client, "s@uni.ro")).json()
    assert me["student_profile"]["field"] == "Engineering"
    assert me["student_profile"]["idea_stage"] == "prototype"
    assert me["mentor_profile"] is None


def test_me_includes_mentor_profile(client):
    register(client, "m@corp.ro", role="mentor", expertise="Finance",
             industry="Banking", availability_hours=5, capacity=4)
    me = client.get("/me", headers=auth_header(client, "m@corp.ro")).json()
    assert me["mentor_profile"]["expertise"] == "Finance"
    assert me["mentor_profile"]["availability_hours"] == 5
    assert me["mentor_profile"]["capacity"] == 4
    assert me["student_profile"] is None


def test_update_student_profile(client):
    register(client, "s@uni.ro", role="student", field="Engineering")
    headers = auth_header(client, "s@uni.ro")
    resp = client.put("/me", headers=headers,
                      json={"field": "Business", "help_needed": "mentoring"})
    assert resp.status_code == 200, resp.text
    me = client.get("/me", headers=headers).json()
    assert me["student_profile"]["field"] == "Business"
    assert me["student_profile"]["help_needed"] == "mentoring"


def test_update_mentor_availability(client):
    register(client, "m@corp.ro", role="mentor", expertise="Finance",
             availability_hours=2)
    headers = auth_header(client, "m@corp.ro")
    client.put("/me", headers=headers, json={"availability_hours": 8})
    me = client.get("/me", headers=headers).json()
    assert me["mentor_profile"]["availability_hours"] == 8


def test_update_name(client):
    register(client, "s@uni.ro", role="student")
    headers = auth_header(client, "s@uni.ro")
    client.put("/me", headers=headers, json={"name": "New Name"})
    me = client.get("/me", headers=headers).json()
    assert me["user"]["name"] == "New Name"


def test_get_mentor_public_profile(client):
    register(client, "m@corp.ro", role="mentor", expertise="Finance",
             industry="Banking", availability_hours=5)
    me = client.get("/me", headers=auth_header(client, "m@corp.ro")).json()
    mentor_id = me["user"]["id"]
    resp = client.get(f"/mentors/{mentor_id}")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["expertise"] == "Finance"
    assert body["name"] == "m"
    assert "hashed_password" not in body


def test_get_mentor_for_non_mentor_is_404(client):
    register(client, "s@uni.ro", role="student")
    me = client.get("/me", headers=auth_header(client, "s@uni.ro")).json()
    student_id = me["user"]["id"]
    resp = client.get(f"/mentors/{student_id}")
    assert resp.status_code == 404


def test_get_mentor_missing_is_404(client):
    resp = client.get("/mentors/9999")
    assert resp.status_code == 404
