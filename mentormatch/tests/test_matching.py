"""Matching engine: scoring logic, suggestions, and request lifecycle."""
from app.matching import is_eligible, score_mentor
from tests.conftest import auth_header, register


# ---- Pure scoring logic ----
def test_field_match_scores_higher_than_no_match():
    matched = score_mentor(
        student_field="Engineering", mentor_expertise="Engineering",
        availability_hours=5, active_count=0, capacity=3,
    )
    unmatched = score_mentor(
        student_field="Engineering", mentor_expertise="Finance",
        availability_hours=5, active_count=0, capacity=3,
    )
    assert matched > unmatched


def test_more_availability_breaks_tie():
    more = score_mentor(
        student_field="Business", mentor_expertise="Business",
        availability_hours=10, active_count=0, capacity=3,
    )
    less = score_mentor(
        student_field="Business", mentor_expertise="Business",
        availability_hours=1, active_count=0, capacity=3,
    )
    assert more > less


def test_mentor_at_capacity_is_not_eligible():
    assert is_eligible(availability_hours=5, active_count=3, capacity=3) is False
    assert is_eligible(availability_hours=5, active_count=2, capacity=3) is True


def test_mentor_with_no_availability_is_not_eligible():
    assert is_eligible(availability_hours=0, active_count=0, capacity=3) is False


# ---- Suggestions endpoint ----
def _mentor(client, email, expertise, availability=5, capacity=3):
    register(client, email, role="mentor", expertise=expertise,
             availability_hours=availability, capacity=capacity)


def test_suggestions_ranked_by_relevance(client):
    register(client, "s@uni.ro", role="student", field="Engineering")
    _mentor(client, "match@corp.ro", "Engineering")
    _mentor(client, "other@corp.ro", "Finance")
    resp = client.get("/students/me/suggestions",
                      headers=auth_header(client, "s@uni.ro"))
    assert resp.status_code == 200, resp.text
    suggestions = resp.json()
    assert len(suggestions) == 2
    # Best (field-matching) mentor comes first.
    assert suggestions[0]["expertise"] == "Engineering"
    assert suggestions[0]["score"] >= suggestions[1]["score"]


def test_suggestions_exclude_full_mentors(client):
    register(client, "s@uni.ro", role="student", field="Engineering")
    _mentor(client, "full@corp.ro", "Engineering", capacity=0)
    resp = client.get("/students/me/suggestions",
                      headers=auth_header(client, "s@uni.ro"))
    assert resp.json() == []


def test_suggestions_require_student_role(client):
    register(client, "m@corp.ro", role="mentor", expertise="Engineering")
    resp = client.get("/students/me/suggestions",
                      headers=auth_header(client, "m@corp.ro"))
    assert resp.status_code == 403


# ---- Request lifecycle ----
def _ids(client):
    """Register one student + one mentor, return (student_headers, mentor_id,
    mentor_headers)."""
    register(client, "s@uni.ro", role="student", field="Engineering")
    _mentor(client, "m@corp.ro", "Engineering")
    sh = auth_header(client, "s@uni.ro")
    mh = auth_header(client, "m@corp.ro")
    mentor_id = client.get("/me", headers=mh).json()["user"]["id"]
    return sh, mentor_id, mh


def test_student_creates_request(client):
    sh, mentor_id, mh = _ids(client)
    resp = client.post("/requests", headers=sh, json={"mentor_id": mentor_id})
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["status"] == "pending"
    assert body["mentor_id"] == mentor_id


def test_mentor_sees_received_request(client):
    sh, mentor_id, mh = _ids(client)
    client.post("/requests", headers=sh, json={"mentor_id": mentor_id})
    received = client.get("/requests", headers=mh).json()
    assert len(received) == 1
    assert received[0]["mentor_id"] == mentor_id


def test_student_sees_sent_request(client):
    sh, mentor_id, mh = _ids(client)
    client.post("/requests", headers=sh, json={"mentor_id": mentor_id})
    sent = client.get("/requests", headers=sh).json()
    assert len(sent) == 1


def test_request_includes_counterpart_details(client):
    sh, mentor_id, mh = _ids(client)
    client.post("/requests", headers=sh, json={"mentor_id": mentor_id})

    # The student sees who the mentor is.
    sent = client.get("/requests", headers=sh).json()[0]
    assert sent["mentor_name"] == "m"
    assert sent["mentor_expertise"] == "Engineering"

    # The mentor sees who the student is and what they need.
    received = client.get("/requests", headers=mh).json()[0]
    assert received["student_name"] == "s"
    assert received["student_field"] == "Engineering"
    assert "student_help_needed" in received


def test_duplicate_request_rejected(client):
    sh, mentor_id, mh = _ids(client)
    client.post("/requests", headers=sh, json={"mentor_id": mentor_id})
    resp = client.post("/requests", headers=sh, json={"mentor_id": mentor_id})
    assert resp.status_code == 400


def test_request_to_non_mentor_rejected(client):
    sh, mentor_id, mh = _ids(client)
    student_id = client.get("/me", headers=sh).json()["user"]["id"]
    resp = client.post("/requests", headers=sh, json={"mentor_id": student_id})
    assert resp.status_code == 404


def test_mentor_cannot_create_request(client):
    sh, mentor_id, mh = _ids(client)
    resp = client.post("/requests", headers=mh, json={"mentor_id": mentor_id})
    assert resp.status_code == 403


def test_mentor_accepts_request(client):
    sh, mentor_id, mh = _ids(client)
    req_id = client.post("/requests", headers=sh,
                         json={"mentor_id": mentor_id}).json()["id"]
    resp = client.post(f"/requests/{req_id}/accept", headers=mh)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "accepted"
    assert body["responded_at"] is not None


def test_mentor_declines_request(client):
    sh, mentor_id, mh = _ids(client)
    req_id = client.post("/requests", headers=sh,
                         json={"mentor_id": mentor_id}).json()["id"]
    resp = client.post(f"/requests/{req_id}/decline", headers=mh)
    assert resp.status_code == 200
    assert resp.json()["status"] == "declined"


def test_student_cannot_accept(client):
    sh, mentor_id, mh = _ids(client)
    req_id = client.post("/requests", headers=sh,
                         json={"mentor_id": mentor_id}).json()["id"]
    resp = client.post(f"/requests/{req_id}/accept", headers=sh)
    assert resp.status_code == 403


def test_other_mentor_cannot_accept(client):
    sh, mentor_id, mh = _ids(client)
    _mentor(client, "other@corp.ro", "Engineering")
    oh = auth_header(client, "other@corp.ro")
    req_id = client.post("/requests", headers=sh,
                         json={"mentor_id": mentor_id}).json()["id"]
    resp = client.post(f"/requests/{req_id}/accept", headers=oh)
    assert resp.status_code == 403


def test_cannot_respond_twice(client):
    sh, mentor_id, mh = _ids(client)
    req_id = client.post("/requests", headers=sh,
                         json={"mentor_id": mentor_id}).json()["id"]
    client.post(f"/requests/{req_id}/accept", headers=mh)
    resp = client.post(f"/requests/{req_id}/decline", headers=mh)
    assert resp.status_code == 400
