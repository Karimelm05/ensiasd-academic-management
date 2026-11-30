"""
Unit and API integration tests for conflict resolution and generation failure handling.
Verifies T05 requirements:
- strategy='change_room' sets status to 'auto_resolved' and updates schedule.room_id
- A body without strategy sets status to 'manually_resolved'
- get_generation_conflicts returns only 'pending' conflicts
- run_generation with an exception marks the request as 'failed' with error_message and completed_at
- An empty body returns 400, not 500
"""
from datetime import datetime, date, time
from types import SimpleNamespace

import pytest
from sqlalchemy import text

from app import db
from app.models import (
    Schedule,
    ScheduleConflict,
    TimetableGenerationRequest,
    AcademicSession,
)
from app.controllers.admin import timetable_generation_controller
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator
from app.utils.auth import create_token


@pytest.fixture()
def client(app):
    """Test client that sends an admin token (the API requires one since T01)."""
    admin_client = app.test_client()
    token = create_token(SimpleNamespace(id=1, type="admin"))
    admin_client.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {token}"
    return admin_client


def _create_test_schedule_and_conflict(generation_id="gen-test-1", room_id=10, resolution_status="pending"):
    """Helper to create minimal Schedule and ScheduleConflict rows in the database."""
    schedule = Schedule(
        generation_id=generation_id,
        session_type="cours",
        room_id=room_id,
        date=date(2026, 11, 20),
        start_time=time(8, 30),
        end_time=time(10, 15),
    )
    db.session.add(schedule)
    db.session.flush()

    conflict = ScheduleConflict(
        schedule_id=schedule.id,
        conflict_type="classroom_double_booking",
        resolution_status=resolution_status,
        description="Room conflict test",
    )
    db.session.add(conflict)
    db.session.commit()
    return schedule, conflict


def test_resolve_conflict_change_room(client, app):
    """strategy='change_room' leaves conflict at auto_resolved and updates schedule.room_id."""
    with app.app_context():
        schedule, conflict = _create_test_schedule_and_conflict(room_id=10)
        conflict_id = conflict.id

    response = client.post(
        f"/api/v1/timetable-generation/conflicts/{conflict_id}/resolve",
        json={"strategy": "change_room", "params": {"new_room_id": 99}},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["conflict_id"] == conflict_id
    assert data["strategy"] == "change_room"

    with app.app_context():
        updated_conflict = db.session.query(ScheduleConflict).get(conflict_id)
        assert updated_conflict.resolution_status == "auto_resolved"
        assert updated_conflict.schedule.room_id == 99
        assert "99" in updated_conflict.resolution_notes


def test_resolve_conflict_without_strategy(client, app):
    """A body without strategy leaves it at manually_resolved."""
    with app.app_context():
        schedule, conflict = _create_test_schedule_and_conflict()
        conflict_id = conflict.id

    response = client.post(
        f"/api/v1/timetable-generation/conflicts/{conflict_id}/resolve",
        json={"resolution_notes": "Resolved manually by administrator"},
    )
    assert response.status_code == 200

    with app.app_context():
        updated_conflict = db.session.query(ScheduleConflict).get(conflict_id)
        assert updated_conflict.resolution_status == "manually_resolved"
        assert updated_conflict.resolution_notes == "Resolved manually by administrator"


def test_get_generation_conflicts_returns_only_pending(client, app):
    """get_generation_conflicts returns only pending conflicts after one is resolved."""
    gen_id = "gen-test-filter"
    with app.app_context():
        # Conflict 1: pending
        _create_test_schedule_and_conflict(generation_id=gen_id, resolution_status="pending")
        # Conflict 2: auto_resolved
        _create_test_schedule_and_conflict(generation_id=gen_id, resolution_status="auto_resolved")
        # Conflict 3: manually_resolved
        _create_test_schedule_and_conflict(generation_id=gen_id, resolution_status="manually_resolved")

    response = client.get(f"/api/v1/timetable-generation/{gen_id}/conflicts")
    assert response.status_code == 200
    data = response.get_json()

    # Must return ONLY the single pending conflict
    conflicts_list = data["conflicts"] if isinstance(data, dict) and "conflicts" in data else data
    assert len(conflicts_list) == 1
    assert conflicts_list[0]["resolution_status"] == "pending"


def test_run_generation_failure_recovery(app, monkeypatch):
    """run_generation with a generator that raises leaves the request at failed with an error_message."""
    with app.app_context():
        session_obj = AcademicSession(
            name="2026-2027",
            academic_year="2026-2027",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 6, 30),
        )
        db.session.add(session_obj)
        db.session.flush()

        gen_req = TimetableGenerationRequest(
            generation_id="gen-failing-test",
            academic_session_id=session_obj.id,
            generation_mode="full_generation",
            algorithm_choice="or_tools",
            priority_mode="minimize_conflicts",
            status="in_progress",
        )
        db.session.add(gen_req)
        db.session.commit()
        req_id = gen_req.id

    # Monkeypatch AdvancedTimetableGenerator to raise an error
    class MockFailingGenerator:
        def __init__(self, request_id):
            pass

        def generate(self):
            raise RuntimeError("Solver memory limit exceeded in CP-SAT model")

    monkeypatch.setattr(
        timetable_generation_controller,
        "AdvancedTimetableGenerator",
        MockFailingGenerator,
    )

    # Run background generation task
    timetable_generation_controller.run_generation(req_id, app)

    with app.app_context():
        updated_req = db.session.query(TimetableGenerationRequest).get(req_id)
        assert updated_req.status == "failed"
        assert "Solver memory limit exceeded in CP-SAT model" in updated_req.error_message
        assert updated_req.completed_at is not None


def test_resolve_conflict_empty_body_returns_400(client, app):
    """An empty body returns 400, not 500."""
    with app.app_context():
        schedule, conflict = _create_test_schedule_and_conflict()
        conflict_id = conflict.id

    # Send POST with completely empty data (no JSON body)
    response = client.post(
        f"/api/v1/timetable-generation/conflicts/{conflict_id}/resolve",
        data="",
        content_type="application/json",
    )
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


def test_resolve_conflict_manual_button(client, app):
    """The UI's "Resolve manually" suggestion sends strategy='manual' and must succeed."""
    with app.app_context():
        _, conflict = _create_test_schedule_and_conflict()
        conflict_id = conflict.id

    response = client.post(
        f"/api/v1/timetable-generation/conflicts/{conflict_id}/resolve",
        json={"strategy": "manual", "params": {}},
    )
    assert response.status_code == 200, response.get_json()

    with app.app_context():
        updated = db.session.query(ScheduleConflict).get(conflict_id)
        assert updated.resolution_status == "manually_resolved"


@pytest.fixture()
def foreign_keys(app):
    """Enforce foreign keys like MySQL/MariaDB does (SQLite ignores them by default)."""
    db.session.execute(text("PRAGMA foreign_keys=ON"))
    db.session.commit()


def _create_reciprocal_conflicts():
    """Two schedules, each with a professor double booking pointing at the other."""
    first, second = (
        Schedule(generation_id="gen-pair", session_type="cours", date=date(2026, 11, 20),
                 start_time=time(8, 30), end_time=time(10, 15))
        for _ in range(2)
    )
    db.session.add_all([first, second])
    db.session.flush()
    conflicts = [
        ScheduleConflict(schedule_id=a.id, conflicting_schedule_id=b.id,
                         conflict_type="professor_double_booking")
        for a, b in ((first, second), (second, first))
    ]
    db.session.add_all(conflicts)
    db.session.commit()
    return first.id, [c.id for c in conflicts]


@pytest.mark.parametrize("route", ["strategy", "schedule"])
def test_deleting_a_schedule_closes_partner_conflicts(client, foreign_keys, route):
    """Both delete paths succeed under foreign keys and leave a usable conflict list."""
    schedule_id, (own_id, partner_id) = _create_reciprocal_conflicts()

    if route == "strategy":
        response = client.post(f"/api/v1/timetable-generation/conflicts/{own_id}/resolve",
                               json={"strategy": "delete_schedule"})
    else:
        response = client.delete(f"/api/v1/timetable-generation/schedules/{schedule_id}")
    assert response.status_code == 200, response.get_json()

    listing = client.get("/api/v1/timetable-generation/gen-pair/conflicts")
    assert listing.status_code == 200, listing.get_json()
    assert listing.get_json()["conflicts"] == []
    db.session.expire_all()
    partner = db.session.get(ScheduleConflict, partner_id)
    assert partner.resolution_status == "auto_resolved"
    assert partner.conflicting_schedule_id is None


def test_generator_failure_is_recorded_without_partial_rows(app, monkeypatch):
    """A real generator failure sets completed_at and discards uncommitted schedules."""
    session_obj = AcademicSession(name="2026-2027", academic_year="2026-2027",
                                  start_date=date(2026, 9, 1), end_date=date(2027, 6, 30))
    db.session.add(session_obj)
    db.session.flush()
    gen_req = TimetableGenerationRequest(
        generation_id="gen-load-fail", academic_session_id=session_obj.id,
        generation_mode="full_generation", algorithm_choice="or_tools",
        priority_mode="minimize_conflicts", status="queued")
    db.session.add(gen_req)
    db.session.commit()
    req_id = gen_req.id

    def failing_load(self):
        db.session.add(Schedule(generation_id="gen-load-fail", session_type="cours"))
        db.session.flush()
        raise RuntimeError("no data")

    monkeypatch.setattr(AdvancedTimetableGenerator, "load_data", failing_load)
    timetable_generation_controller.run_generation(req_id, app)

    db.session.expire_all()
    updated = db.session.get(TimetableGenerationRequest, req_id)
    assert updated.status == "failed"
    assert updated.completed_at is not None
    assert Schedule.query.filter_by(generation_id="gen-load-fail").count() == 0
