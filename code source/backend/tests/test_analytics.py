"""
Unit and API integration tests for pandas analytics and timetable quality metrics.
Verifies T09 requirements:
- Pure DataFrame calculation functions (teaching hours, sessions per type, room occupancy pivot, efficiency score)
- Hand-made DataFrame with known hours, a known hole, and known waste
- Lunch break (12:15-14:30) is ignored when computing holes
- Gaps under 1 hour are not considered holes
- GET /api/v1/analytics/overview endpoint returns valid JSON structure
- Heatmap generation generates an image file
"""
import os
import subprocess
import sys
import tempfile
from datetime import date, time
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from sqlalchemy import create_engine

from app import db
from app.models import (
    Classroom, Major, Module, ModuleElement, Professor, ProfessorModuleElement, Schedule, Student, User,
)

from app.services.analytics_service import (
    get_teaching_hours_per_professor,
    get_sessions_per_type,
    get_room_occupancy_matrix,
    calculate_efficiency_score,
    generate_occupancy_heatmap,
    W1,
    W2,
)
from app.utils.auth import create_token


@pytest.fixture()
def client(app):
    """Test client that sends an admin token (the API requires one since T01)."""
    admin_client = app.test_client()
    token = create_token(SimpleNamespace(id=1, type="admin"))
    admin_client.environ_base["HTTP_AUTHORIZATION"] = f"Bearer {token}"
    return admin_client


@pytest.fixture
def synthetic_schedule_df():
    """
    Creates a controlled hand-made DataFrame with known properties:
    - Session 1: Major 1, 2026-11-20, 08:30 - 10:15 (1.75h), cours, Prof Smith, Amphi A, cap 100, n_stud 60
      Waste = (100 - 60) / 100 = 0.40
    - Session 2: Major 1, 2026-11-20, 11:45 - 12:15 (0.50h), td, Prof Smith, Room 101, cap 40, n_stud 30
      Hole before this session: 10:15 to 11:45 = 1.5h (>= 1h, no lunch overlap -> 1.5h hole)
    - Session 3: Major 1, 2026-11-20, 14:30 - 16:15 (1.75h), tp, Prof Taylor, Lab 1, cap 30, n_stud 30
      Gap before this session: 12:15 to 14:30 = lunch break (ignored -> 0.0h hole)
    - Session 4: Major 2, 2026-11-21, 08:30 - 10:15 (1.75h), cours, Prof Taylor, Amphi B, cap 50, n_stud 50
      Waste = (50 - 50) / 50 = 0.0

    Total session hours = 1.75 + 0.50 + 1.75 + 1.75 = 5.75h
    Total hole hours = 1.5h
    Gap ratio G = 1.5 / 5.75 = 0.260869... (rounds to 0.26)
    Waste ratio W = (0.40 + 0.0) / 2 = 0.20
    Efficiency score = 100 * (1 - (0.6 * min(G, 1) + 0.4 * 0.20)) = 76.3
    """
    data = [
        {
            'date': '2026-11-20',
            'start': '08:30',
            'end': '10:15',
            'hours': 1.75,
            'session_type': 'cours',
            'professor': 'Prof Smith',
            'room': 'Amphi A',
            'capacity': 100,
            'module': 'Database Systems',
            'major_id': 1,
            'weekday': 'Fri',
            'slot': '08:30',
            'assigned_hours': 10.0,
            'n_students': 60
        },
        {
            'date': '2026-11-20',
            'start': '11:45',
            'end': '12:15',
            'hours': 0.50,
            'session_type': 'td',
            'professor': 'Prof Smith',
            'room': 'Room 101',
            'capacity': 40,
            'module': 'Database Systems',
            'major_id': 1,
            'weekday': 'Fri',
            'slot': '11:45',
            'assigned_hours': 10.0,
            'n_students': 30
        },
        {
            'date': '2026-11-20',
            'start': '14:30',
            'end': '16:15',
            'hours': 1.75,
            'session_type': 'tp',
            'professor': 'Prof Taylor',
            'room': 'Lab 1',
            'capacity': 30,
            'module': 'Software Architecture',
            'major_id': 1,
            'weekday': 'Fri',
            'slot': '14:30',
            'assigned_hours': 8.0,
            'n_students': 30
        },
        {
            'date': '2026-11-21',
            'start': '08:30',
            'end': '10:15',
            'hours': 1.75,
            'session_type': 'cours',
            'professor': 'Prof Taylor',
            'room': 'Amphi B',
            'capacity': 50,
            'module': 'Algorithms',
            'major_id': 2,
            'weekday': 'Sat',
            'slot': '08:30',
            'assigned_hours': 8.0,
            'n_students': 50
        }
    ]
    return pd.DataFrame(data)


def test_teaching_hours_per_professor(synthetic_schedule_df):
    """Computes scheduled hours and compares with assigned hours."""
    result = get_teaching_hours_per_professor(synthetic_schedule_df)
    assert len(result) == 2

    smith = next(r for r in result if r['professor'] == 'Prof Smith')
    assert smith['scheduled_hours'] == 2.25
    assert smith['assigned_hours'] == 10.0

    taylor = next(r for r in result if r['professor'] == 'Prof Taylor')
    assert taylor['scheduled_hours'] == 3.50
    assert taylor['assigned_hours'] == 8.0


def test_sessions_per_type(synthetic_schedule_df):
    """Counts sessions grouped by type."""
    counts = get_sessions_per_type(synthetic_schedule_df)
    assert counts == {'cours': 2, 'td': 1, 'tp': 1}


def test_room_occupancy_matrix(synthetic_schedule_df):
    """Generates pivot table format with rooms, slots, and matrix."""
    matrix_data = get_room_occupancy_matrix(synthetic_schedule_df)
    assert 'rooms' in matrix_data
    assert 'slots' in matrix_data
    assert 'matrix' in matrix_data

    assert sorted(matrix_data['rooms']) == ['Amphi A', 'Amphi B', 'Lab 1', 'Room 101']
    assert len(matrix_data['matrix']) == len(matrix_data['rooms'])
    assert len(matrix_data['matrix'][0]) == len(matrix_data['slots'])


def test_calculate_efficiency_score(synthetic_schedule_df):
    """Calculates efficiency score with known hole, lunch break exclusion, and known waste."""
    eff = calculate_efficiency_score(synthetic_schedule_df, w1=W1, w2=W2)
    assert eff['gap_ratio'] == 0.26
    assert eff['waste_ratio'] == 0.20
    assert eff['score'] == 76.3


def test_short_break_is_not_a_hole():
    """A break under 1 hour (e.g. 15 minutes) between sessions should not count as a hole."""
    df = pd.DataFrame([
        {
            'date': '2026-11-20',
            'start': '08:30',
            'end': '10:15',
            'hours': 1.75,
            'session_type': 'cours',
            'major_id': 1,
            'capacity': 50,
            'n_students': 50
        },
        {
            'date': '2026-11-20',
            'start': '10:30',
            'end': '12:15',
            'hours': 1.75,
            'session_type': 'td',
            'major_id': 1,
            'capacity': 50,
            'n_students': 50
        }
    ])
    eff = calculate_efficiency_score(df)
    assert eff['gap_ratio'] == 0.0
    assert eff['waste_ratio'] == 0.0
    assert eff['score'] == 100.0


def test_empty_dataframe_analytics():
    """Empty dataframe returns safe default structures and 100.0 efficiency score."""
    empty_df = pd.DataFrame()
    assert get_teaching_hours_per_professor(empty_df) == []
    assert get_sessions_per_type(empty_df) == {}
    assert get_room_occupancy_matrix(empty_df) == {"rooms": [], "slots": [], "matrix": []}
    eff = calculate_efficiency_score(empty_df)
    assert eff == {"score": 100.0, "gap_ratio": 0.0, "waste_ratio": 0.0}


def test_generate_occupancy_heatmap(synthetic_schedule_df):
    """Heatmap generation saves a PNG file to the specified path."""
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        tmp_path = tmp.name

    try:
        saved_path = generate_occupancy_heatmap(output_path=tmp_path, df=synthetic_schedule_df)
        assert os.path.exists(saved_path)
        assert os.path.getsize(saved_path) > 0
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_analytics_overview_endpoint(client):
    """GET /api/v1/analytics/overview returns 200 and matches the expected JSON schema."""
    response = client.get('/api/v1/analytics/overview')
    assert response.status_code == 200
    data = response.get_json()

    # Verify top-level keys
    assert 'teaching_hours_per_professor' in data
    assert 'sessions_per_type' in data
    assert 'room_occupancy' in data
    assert 'efficiency' in data

    # Verify data types
    assert isinstance(data['teaching_hours_per_professor'], list)
    assert isinstance(data['sessions_per_type'], dict)
    assert isinstance(data['room_occupancy'], dict)
    assert isinstance(data['efficiency'], dict)

    # Verify room occupancy structure
    assert 'rooms' in data['room_occupancy']
    assert 'slots' in data['room_occupancy']
    assert 'matrix' in data['room_occupancy']

    # Verify efficiency structure
    assert 'score' in data['efficiency']
    assert 'gap_ratio' in data['efficiency']
    assert 'waste_ratio' in data['efficiency']


def test_analytics_overview_student_is_403(client):
    """Analytics is admin only."""
    token = create_token(SimpleNamespace(id=2, type="student"))
    response = client.get('/api/v1/analytics/overview',
                          headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


@pytest.fixture()
def seeded_timetable(app):
    """Two professors sharing a name (one never scheduled), one full room, two sessions that carry no room data."""
    major = Major(name="IL")
    module = Module(code="M1", name="Algo", major=major)
    element = ModuleElement(module=module, cours_hours=10, td_hours=5)
    orphan = ModuleElement(module=Module(code="M2", name="No major"), cours_hours=2)
    busy, idle = (
        Professor(user=User(name="Ali", email=f"ali{n}@tests.local", password="x", type="professor"))
        for n in (1, 2)
    )
    lecture = ProfessorModuleElement(professor=busy, module_element=element, type="cours")
    no_major = ProfessorModuleElement(professor=busy, module_element=orphan, type="cours")
    tutorial = ProfessorModuleElement(professor=idle, module_element=element, type="td")
    room = Classroom(name="A1", capacity=1)
    student = Student(user=User(name="S", email="s@tests.local", password="x", type="student"), major=major)

    def session(pme, session_room, start):
        return Schedule(professor_module_element=pme, room=session_room, session_type="cours",
                        status="scheduled", date=date(2026, 11, 20),
                        start_time=time(start), end_time=time(start + 1))

    db.session.add_all([lecture, tutorial, no_major, student,
                        session(lecture, room, 8), session(no_major, room, 10),
                        session(lecture, None, 15)])
    db.session.commit()


def test_overview_from_database(client, seeded_timetable):
    """Assigned hours come from assignments; professors are not merged; missing data is not counted."""
    data = client.get('/api/v1/analytics/overview').get_json()

    hours = sorted((p["scheduled_hours"], p["assigned_hours"])
                   for p in data["teaching_hours_per_professor"])
    assert hours == [(0.0, 5.0), (3.0, 12.0)]
    assert data["room_occupancy"]["rooms"] == ["A1"]
    assert data["efficiency"]["waste_ratio"] == 0.0


def test_heatmap_script_keeps_the_old_figure_when_there_is_no_data(tmp_path):
    """An empty database makes the script fail without overwriting the picture."""
    url = f"sqlite:///{tmp_path / 'empty.db'}"
    engine = create_engine(url)
    db.metadata.create_all(engine)
    engine.dispose()
    figure = tmp_path / "heatmap.png"
    figure.write_bytes(b"previous figure")
    env = {**os.environ, "DEV_DATABASE_URL": url, "SECRET_KEY": "x"}
    env.pop("FLASK_CONFIG", None)

    result = subprocess.run([sys.executable, "scripts/make_heatmap.py", str(figure)],
                            cwd=Path(__file__).parents[1], env=env, capture_output=True, text=True)

    assert result.returncode != 0, result.stdout
    assert figure.read_bytes() == b"previous figure"
