"""Dashboard insights — the plan's 'core differentiator'."""
from tests.conftest import auth_header, register


def _student(client, email, field="Engineering"):
    register(client, email, role="student", field=field)


def _mentor(client, email, expertise="Engineering", capacity=3):
    register(client, email, role="mentor", expertise=expertise,
             availability_hours=5, capacity=capacity)


def _make_accepted(client, student_email, mentor_email):
    """Create a student->mentor request and have the mentor accept it."""
    sh = auth_header(client, student_email)
    mh = auth_header(client, mentor_email)
    mentor_id = client.get("/me", headers=mh).json()["user"]["id"]
    req_id = client.post("/requests", headers=sh,
                         json={"mentor_id": mentor_id}).json()["id"]
    client.post(f"/requests/{req_id}/accept", headers=mh)


def test_empty_dashboard(client):
    stats = client.get("/dashboard/stats").json()
    assert stats["total_students"] == 0
    assert stats["total_mentors"] == 0
    assert stats["students_matched"] == 0
    assert stats["match_rate"] == 0
    assert stats["unmatched_mentors"] == 0
    assert stats["mentor_utilisation"] == 0
    assert stats["avg_response_time_hours"] is None


def test_counts_students_and_mentors(client):
    _student(client, "s1@uni.ro")
    _student(client, "s2@uni.ro")
    _mentor(client, "m1@corp.ro")
    stats = client.get("/dashboard/stats").json()
    assert stats["total_students"] == 2
    assert stats["total_mentors"] == 1


def test_match_rate_and_matched_count(client):
    _student(client, "s1@uni.ro")
    _student(client, "s2@uni.ro")
    _mentor(client, "m1@corp.ro")
    _make_accepted(client, "s1@uni.ro", "m1@corp.ro")  # only s1 is matched
    stats = client.get("/dashboard/stats").json()
    assert stats["students_matched"] == 1
    assert stats["match_rate"] == 0.5  # 1 of 2 students


def test_unmatched_mentors(client):
    _student(client, "s1@uni.ro")
    _mentor(client, "m1@corp.ro")  # will be matched
    _mentor(client, "m2@corp.ro")  # stays unmatched
    _make_accepted(client, "s1@uni.ro", "m1@corp.ro")
    stats = client.get("/dashboard/stats").json()
    assert stats["unmatched_mentors"] == 1
    assert stats["mentor_utilisation"] == 0.5  # 1 of 2 mentors active


def test_pending_request_does_not_count_as_matched(client):
    _student(client, "s1@uni.ro")
    _mentor(client, "m1@corp.ro")
    sh = auth_header(client, "s1@uni.ro")
    mh = auth_header(client, "m1@corp.ro")
    mentor_id = client.get("/me", headers=mh).json()["user"]["id"]
    client.post("/requests", headers=sh, json={"mentor_id": mentor_id})  # pending
    stats = client.get("/dashboard/stats").json()
    assert stats["students_matched"] == 0
    assert stats["unmatched_mentors"] == 1


def test_avg_response_time_is_reported_when_responses_exist(client):
    _student(client, "s1@uni.ro")
    _mentor(client, "m1@corp.ro")
    _make_accepted(client, "s1@uni.ro", "m1@corp.ro")
    stats = client.get("/dashboard/stats").json()
    assert stats["avg_response_time_hours"] is not None
    assert stats["avg_response_time_hours"] >= 0
