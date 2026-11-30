"""The schedule seeder must only write statuses the model allows."""

from sqlalchemy import text

from app import db
from app.models import Classroom, ProfessorModuleElement, Schedule
from scripts.seed import seed_schedules as seeder


def test_seeded_schedules_use_allowed_statuses(app, monkeypatch):
    db.session.add_all([
        Classroom(name="R1"),
        ProfessorModuleElement(module_element_id=1, professor_id=1, type="cours"),
    ])
    db.session.commit()
    monkeypatch.setattr(seeder, "create_app", lambda _config_name: app)

    seeder.seed_schedules()

    # Raw SQL: loading a bad value through the ORM raises before the assert.
    stored = db.session.execute(text("SELECT status FROM schedules")).scalars().all()
    assert stored
    assert set(stored) <= set(Schedule.status.type.enums)
