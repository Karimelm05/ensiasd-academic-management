"""API tests: invalid admin input answers 400 with a message, valid input is saved."""

import pytest
from flask.testing import FlaskClient

from app import db
from app.models import AcademicSession, Classroom, Major, Professor, ProfessorType, Student, User

API = "/api/v1"


@pytest.fixture()
def professor_type(app) -> int:
    """Id of a professor type, required to create a professor."""
    row = ProfessorType(name="Permanent", max_hours=200)
    db.session.add(row)
    db.session.commit()
    return row.id


@pytest.fixture()
def major(app) -> int:
    """Id of a major, required to create a student."""
    row = Major(name="IL")
    db.session.add(row)
    db.session.commit()
    return row.id


def _professor(type_id: int, email: str) -> dict:
    return {"first_name": "Ada", "last_name": "Byron", "email": email,
            "professor_type_id": type_id, "send_welcome_email": False}


def _student(major_id: int, **extra: object) -> dict:
    return {"first_name": "Sara", "last_name": "Alami", "major_id": major_id,
            "send_welcome_email": False, "auto_enroll": False, **extra}


def test_professor_with_bad_email_is_400(client: FlaskClient, auth_headers, professor_type) -> None:
    response = client.post(f"{API}/professors", headers=auth_headers,
                           json=_professor(professor_type, "not-an-email"))
    assert response.status_code == 400
    assert "email" in response.get_json()["error"]
    assert Professor.query.count() == 0


def test_professor_with_valid_email_is_201(client: FlaskClient, auth_headers, professor_type) -> None:
    response = client.post(f"{API}/professors", headers=auth_headers,
                           json=_professor(professor_type, "ada.byron@university.ma"))
    assert response.status_code == 201, response.get_json()
    assert Professor.query.count() == 1


def test_professor_update_with_bad_email_is_400(client: FlaskClient, auth_headers, professor_type) -> None:
    client.post(f"{API}/professors", headers=auth_headers,
                json=_professor(professor_type, "ada.byron@university.ma"))
    professor_id = Professor.query.one().id
    response = client.put(f"{API}/professors/{professor_id}", headers=auth_headers,
                          json={"name": "Changed", "email": "nope"})
    assert response.status_code == 400
    user = db.session.get(Professor, professor_id).user
    assert (user.name, user.email) == ("Ada Byron", "ada.byron@university.ma")


@pytest.mark.parametrize("capacity", [0, -3, "abc"])
def test_classroom_with_bad_capacity_is_400(client: FlaskClient, auth_headers, capacity: object) -> None:
    response = client.post(f"{API}/classrooms", headers=auth_headers,
                           json={"name": "Amphi A", "capacity": capacity})
    assert response.status_code == 400
    assert "capacity" in response.get_json()["error"]
    assert Classroom.query.count() == 0


@pytest.mark.parametrize("name", [None, "   ", 12])
def test_classroom_without_a_text_name_is_400(client: FlaskClient, auth_headers, name: object) -> None:
    response = client.post(f"{API}/classrooms", headers=auth_headers,
                           json={"name": name, "capacity": 30})
    assert response.status_code == 400
    assert Classroom.query.count() == 0


@pytest.mark.parametrize("body", [{"name": None}, {"name": " "}, {"capacity": 0}])
def test_classroom_update_with_bad_value_is_400(client: FlaskClient, auth_headers, body: dict) -> None:
    created = client.post(f"{API}/classrooms", headers=auth_headers,
                          json={"name": "Amphi A", "capacity": 30})
    assert created.status_code == 201, created.get_json()
    room_id = Classroom.query.one().id
    response = client.put(f"{API}/classrooms/{room_id}", headers=auth_headers, json=body)
    assert response.status_code == 400
    room = db.session.get(Classroom, room_id)
    assert (room.name, room.capacity) == ("Amphi A", 30)


def test_session_ending_before_it_starts_is_400(client: FlaskClient, auth_headers) -> None:
    response = client.post(f"{API}/academic-sessions", headers=auth_headers,
                           json={"name": "2026-2027", "start_date": "2027-06-30",
                                 "end_date": "2026-09-01", "send_notification": False})
    assert response.status_code == 400
    assert "before" in response.get_json()["error"]
    assert AcademicSession.query.count() == 0


def test_session_update_with_end_before_start_is_400(client: FlaskClient, auth_headers) -> None:
    created = client.post(f"{API}/academic-sessions", headers=auth_headers,
                          json={"name": "2026-2027", "start_date": "2026-09-01",
                                "end_date": "2027-06-30", "send_notification": False})
    assert created.status_code == 201, created.get_json()
    session_id = AcademicSession.query.one().id
    response = client.put(f"{API}/academic-sessions/{session_id}", headers=auth_headers,
                          json={"end_date": "2026-01-01"})
    assert response.status_code == 400
    assert str(db.session.get(AcademicSession, session_id).end_date) == "2027-06-30"


def test_student_with_bad_email_is_400(client: FlaskClient, auth_headers, major) -> None:
    response = client.post(f"{API}/students", headers=auth_headers,
                           json=_student(major, email="sara@"))
    assert response.status_code == 400
    assert Student.query.count() == 0


def test_student_with_bad_major_id_is_400(client: FlaskClient, auth_headers, major) -> None:
    response = client.post(f"{API}/students", headers=auth_headers, json=_student("abc"))
    assert response.status_code == 400
    assert "major_id" in response.get_json()["error"]


@pytest.mark.parametrize("last_name", ["Bénali", "O'Brien"])
def test_student_with_generated_email_can_still_be_edited(
        client: FlaskClient, auth_headers, major, last_name: str) -> None:
    """The admin form sends the stored email back, including a generated one."""
    created = client.post(f"{API}/students", headers=auth_headers,
                          json=_student(major, last_name=last_name))
    assert created.status_code == 201, created.get_json()
    student = Student.query.one()
    email = db.session.get(User, student.user_id).email
    response = client.put(f"{API}/students/{student.id}", headers=auth_headers,
                          json={"first_name": "Sarah", "last_name": last_name,
                                "email": email, "major_id": major})
    assert response.status_code == 200, response.get_json()


def test_bulk_import_rejects_invalid_rows(client: FlaskClient, auth_headers, major) -> None:
    rows = [
        {"first_name": "A", "last_name": "B", "email": "NOT-AN-EMAIL", "major_id": major},
        {"first_name": "C", "last_name": "D", "email": "c.d@university.ma", "major_id": True},
        {"first_name": "E", "last_name": "F", "email": "E.F@University.ma", "major_id": str(major)},
    ]
    response = client.post(f"{API}/students/bulk", headers=auth_headers,
                           json={"students": rows, "send_welcome_emails": False,
                                 "auto_enroll": False})
    assert response.status_code == 201, response.get_json()
    assert response.get_json()["summary"] == {"total_rows": 3, "successful": 1, "failed": 2}
    assert [user.email for user in User.query.filter_by(type="student")] == ["e.f@university.ma"]


def test_classroom_capacity_can_be_cleared(client: FlaskClient, auth_headers) -> None:
    client.post(f"{API}/classrooms", headers=auth_headers,
                json={"name": "Amphi A", "capacity": 30})
    room_id = Classroom.query.one().id
    response = client.put(f"{API}/classrooms/{room_id}", headers=auth_headers,
                          json={"capacity": None})
    assert response.status_code == 200, response.get_json()
    assert db.session.get(Classroom, room_id).capacity is None
