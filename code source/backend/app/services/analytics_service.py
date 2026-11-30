"""
Analytics Service
Pure pandas calculation functions and database aggregation for timetable quality and metrics.
"""
import datetime
import os
import pandas as pd
from app import db
from app.models import Schedule, Classroom, ProfessorModuleElement, Professor, User, ModuleElement, Module, Student
from sqlalchemy import func

# Weights for efficiency score calculation:
# Minimizing Z = W1 * Gaps + W2 * Waste
W1 = 0.6
W2 = 0.4

# Lunch break window (12:15 to 14:30)
LUNCH_START = 12.25
LUNCH_END = 14.50


def _parse_time_to_hours(t):
    """Convert datetime.time, float/int, or 'HH:MM' string to float hours."""
    if isinstance(t, (int, float)):
        return float(t)
    if isinstance(t, datetime.time):
        return t.hour + t.minute / 60.0
    if isinstance(t, str):
        parts = t.strip().split(':')
        if len(parts) >= 2:
            try:
                return int(parts[0]) + int(parts[1]) / 60.0
            except ValueError:
                return 0.0
    return 0.0


def build_schedule_dataframe():
    """
    Build a pandas DataFrame of schedules with related professor, module, room, and major info.
    Portable across SQLite and MySQL.
    Filters: statuses 'scheduled', 'published', 'completed' (ignores 'cancelled').

    Columns:
      date, start, end, hours, session_type, professor_id, professor, room, capacity, module,
      major_id, weekday, slot, n_students
    """
    student_counts = dict(
        db.session.query(Student.major_id, func.count(Student.id))
        .filter(Student.major_id.isnot(None))
        .group_by(Student.major_id)
        .all()
    )

    schedules = (
        db.session.query(Schedule)
        .filter(Schedule.status.in_(['scheduled', 'published', 'completed']))
        .all()
    )

    rows = []
    for s in schedules:
        pme = s.professor_module_element
        prof = pme.professor if pme else None
        user = prof.user if prof else None
        me = pme.module_element if pme else None
        module = me.module if me else None
        room = s.room

        start_str = None
        end_str = None
        start_hour = None
        end_hour = None

        if s.start_time and s.end_time:
            start_str = s.start_time.strftime('%H:%M') if hasattr(s.start_time, 'strftime') else str(s.start_time)[:5]
            end_str = s.end_time.strftime('%H:%M') if hasattr(s.end_time, 'strftime') else str(s.end_time)[:5]
            start_hour = _parse_time_to_hours(s.start_time)
            end_hour = _parse_time_to_hours(s.end_time)
        elif s.time:
            parts = str(s.time).split('-')
            if len(parts) == 2:
                start_str = parts[0].strip()
                end_str = parts[1].strip()
                start_hour = _parse_time_to_hours(start_str)
                end_hour = _parse_time_to_hours(end_str)

        if start_hour is not None and end_hour is not None:
            hours = max(0.0, round(end_hour - start_hour, 2))
        else:
            hours = 0.0
            start_str = start_str or "08:30"
            end_str = end_str or "10:15"

        date_val = s.date
        if isinstance(date_val, (datetime.date, datetime.datetime)):
            weekday_str = date_val.strftime('%a')
        elif isinstance(date_val, str) and date_val:
            try:
                dt = datetime.datetime.strptime(date_val[:10], '%Y-%m-%d')
                weekday_str = dt.strftime('%a')
            except Exception:
                weekday_str = 'Mon'
        else:
            weekday_str = 'Mon'

        slot_str = start_str or "08:30"
        major_id = module.major_id if module else None
        capacity = int(room.capacity) if room and room.capacity is not None else 0
        n_students = student_counts.get(major_id, 0)

        rows.append({
            'date': date_val,
            'start': start_str,
            'end': end_str,
            'hours': hours,
            'session_type': (s.session_type or 'cours').lower(),
            'professor_id': prof.id if prof else None,
            'professor': user.name if user and user.name else 'Unknown',
            'room': room.name if room else None,
            'capacity': capacity,
            'module': module.name if module and module.name else 'Unknown',
            'major_id': major_id,
            'weekday': weekday_str,
            'slot': slot_str,
            'n_students': n_students
        })

    cols = [
        'date', 'start', 'end', 'hours', 'session_type', 'professor_id', 'professor',
        'room', 'capacity', 'module', 'major_id', 'weekday', 'slot', 'n_students'
    ]
    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(rows)


def get_assigned_hours():
    """
    Weighted hours of each professor's teaching assignments (same rule as /professors/workload-summary).
    The stored total_hours_assigned column is not used: the seed never fills it.

    Returns [(professor_id, name, assigned_hours), ...] for every professor.
    """
    result = []
    for prof in db.session.query(Professor).all():
        total = 0.0
        for assignment in prof.assignments:
            if assignment.type in ('cours', 'td', 'tp') and assignment.module_element:
                weight = getattr(prof.professor_type, f'{assignment.type}_hours_weight', None) or 1.0
                total += (getattr(assignment.module_element, f'{assignment.type}_hours') or 0) * weight
        name = prof.user.name if prof.user and prof.user.name else 'Unknown'
        result.append((prof.id, name, total))
    return result


def get_teaching_hours_per_professor(df, professors=None):
    """
    Computes scheduled hours and assigned hours per professor.

    professors: [(professor_id, name, assigned_hours)]; each one is listed, with 0 scheduled
    hours if it has no session. Without it, the list comes from the DataFrame alone.

    Returns:
      [{"professor": str, "scheduled_hours": float, "assigned_hours": float}, ...]
    """
    key = 'professor' if professors is None else 'professor_id'
    scheduled = df.groupby(key)['hours'].sum().to_dict() if not df.empty and key in df.columns else {}
    if professors is None:
        assigned = (df.groupby(key)['assigned_hours'].first().to_dict()
                    if 'assigned_hours' in df.columns else scheduled)
        professors = [(name, name, assigned[name]) for name in scheduled]

    results = [
        {
            'professor': str(name),
            'scheduled_hours': round(float(scheduled.get(pid, 0.0)), 2),
            'assigned_hours': round(float(hours), 2),
        }
        for pid, name, hours in professors
    ]
    results.sort(key=lambda x: x['professor'])
    return results


def get_sessions_per_type(df):
    """
    Counts sessions grouped by session type.
    Returns:
      {"cours": int, "td": int, "tp": int, ...}
    """
    if df.empty or 'session_type' not in df.columns:
        return {}
    counts = df['session_type'].value_counts()
    return {str(k): int(v) for k, v in counts.items()}


def get_room_occupancy_matrix(df):
    """
    Generates a room occupancy pivot table and returns matrix format:
    {"rooms": [...], "slots": ["Mon 08:30", ...], "matrix": [[0, 1, ...]]}
    """
    if df.empty or 'room' not in df.columns:
        return {"rooms": [], "slots": [], "matrix": []}

    df_copy = df.copy()
    if 'weekday' not in df_copy.columns:
        if 'date' in df_copy.columns:
            df_copy['weekday'] = pd.to_datetime(df_copy['date']).dt.strftime('%a')
        else:
            df_copy['weekday'] = 'Mon'
    if 'slot' not in df_copy.columns:
        df_copy['slot'] = df_copy['start'].astype(str) if 'start' in df_copy.columns else '08:30'

    pivot = df_copy.pivot_table(index='room', columns=['weekday', 'slot'], values='hours', aggfunc='sum', fill_value=0)

    weekday_order = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}
    sorted_cols = sorted(pivot.columns, key=lambda c: (weekday_order.get(c[0], 99), str(c[1])))
    pivot = pivot.reindex(columns=sorted_cols)
    pivot = pivot.sort_index()

    rooms = [str(r) for r in pivot.index.tolist()]
    slots = [f"{col[0]} {col[1]}" for col in pivot.columns]
    matrix = [[round(float(v), 2) for v in row] for row in pivot.values.tolist()]

    return {"rooms": rooms, "slots": slots, "matrix": matrix}


def calculate_efficiency_score(df, w1=W1, w2=W2):
    """
    Calculates the timetable efficiency score based on two metrics:
    1. G (Gap Ratio): hours of holes / hours of sessions.
       A hole is an idle interval >= 1 hour between two sessions of the same major
       on the same day, excluding the scheduled lunch break (12:15 - 14:30).
    2. W (Waste Ratio): mean over 'cours' sessions of max(0, capacity - n_students) / capacity,
       measuring unused room capacity for lectures. Sessions without a room capacity or a
       major are left out, because their waste is unknown.

    Formula:
      score = 100 * (1 - (w1 * min(G, 1) + w2 * W))
      score is clamped to [0, 100].

    Returns:
      {"score": float, "gap_ratio": float, "waste_ratio": float}
    """
    if df.empty:
        return {"score": 100.0, "gap_ratio": 0.0, "waste_ratio": 0.0}

    # 1. Calculate G (Gap ratio)
    total_session_hours = float(df['hours'].sum()) if 'hours' in df.columns else 0.0
    total_hole_hours = 0.0

    if 'major_id' in df.columns and 'date' in df.columns and total_session_hours > 0:
        for (major, d), group in df.groupby(['major_id', 'date']):
            if pd.isna(major):
                continue
            sorted_group = group.copy()
            sorted_group['start_num'] = sorted_group['start'].apply(_parse_time_to_hours)
            sorted_group['end_num'] = sorted_group['end'].apply(_parse_time_to_hours)
            sorted_group = sorted_group.sort_values('start_num')

            prev_end = None
            for _, row in sorted_group.iterrows():
                curr_start = row['start_num']
                curr_end = row['end_num']
                if prev_end is not None and curr_start > prev_end:
                    gap_start = prev_end
                    gap_end = curr_start
                    total_gap = gap_end - gap_start

                    # Subtract lunch break overlap (12:15 to 14:30)
                    lunch_overlap = max(0.0, min(gap_end, LUNCH_END) - max(gap_start, LUNCH_START))
                    effective_gap = max(0.0, total_gap - lunch_overlap)

                    if effective_gap >= 1.0:
                        total_hole_hours += effective_gap
                prev_end = max(prev_end, curr_end) if prev_end is not None else curr_end

    gap_ratio = (total_hole_hours / total_session_hours) if total_session_hours > 0 else 0.0

    # 2. Calculate W (Waste ratio)
    cours_sessions = df[df['session_type'].str.lower() == 'cours'] if 'session_type' in df.columns else pd.DataFrame()
    if cours_sessions.empty:
        waste_ratio = 0.0
    else:
        waste_values = []
        for _, row in cours_sessions.iterrows():
            cap = float(row.get('capacity', 0) or 0)
            n_stud = float(row.get('n_students', 0) or 0)
            if cap > 0 and not ('major_id' in row and pd.isna(row['major_id'])):
                waste_values.append(max(0.0, cap - n_stud) / cap)
        waste_ratio = sum(waste_values) / len(waste_values) if waste_values else 0.0

    score = 100.0 * (1.0 - (w1 * min(gap_ratio, 1.0) + w2 * waste_ratio))
    score = max(0.0, min(100.0, score))

    return {
        "score": round(score, 1),
        "gap_ratio": round(gap_ratio, 2),
        "waste_ratio": round(waste_ratio, 2)
    }


def get_analytics_overview():
    """Aggregates all timetable analytics into the overview payload."""
    df = build_schedule_dataframe()
    return {
        "teaching_hours_per_professor": get_teaching_hours_per_professor(df, get_assigned_hours()),
        "sessions_per_type": get_sessions_per_type(df),
        "room_occupancy": get_room_occupancy_matrix(df),
        "efficiency": calculate_efficiency_score(df)
    }


def generate_occupancy_heatmap(output_path='docs/images/occupancy_heatmap.png', df=None):
    """
    Renders and saves a room occupancy heatmap using matplotlib.
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    if df is None:
        df = build_schedule_dataframe()

    abs_path = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)

    if df.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, 'No schedule data available', ha='center', va='center', fontsize=12)
        ax.set_title('Room Occupancy Heatmap')
        fig.tight_layout()
        fig.savefig(abs_path, dpi=150)
        plt.close(fig)
        return abs_path

    df_copy = df.copy()
    if 'weekday' not in df_copy.columns:
        if 'date' in df_copy.columns:
            df_copy['weekday'] = pd.to_datetime(df_copy['date']).dt.strftime('%a')
        else:
            df_copy['weekday'] = 'Mon'
    if 'slot' not in df_copy.columns:
        df_copy['slot'] = df_copy['start'].astype(str) if 'start' in df_copy.columns else '08:30'

    pivot = df_copy.pivot_table(index='room', columns=['weekday', 'slot'], values='hours', aggfunc='sum', fill_value=0)

    weekday_order = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}
    sorted_cols = sorted(pivot.columns, key=lambda c: (weekday_order.get(c[0], 99), str(c[1])))
    pivot = pivot.reindex(columns=sorted_cols)
    pivot = pivot.sort_index()

    fig, ax = plt.subplots(figsize=(max(8, len(pivot.columns) * 0.8), max(4, len(pivot.index) * 0.5)))
    cax = ax.imshow(pivot.values, cmap='YlOrRd', aspect='auto')

    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([f"{col[0]} {col[1]}" for col in pivot.columns], rotation=45, ha='right', fontsize=9)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index, fontsize=9)

    ax.set_title('Classroom Occupancy Heatmap (Hours)', fontsize=14, fontweight='bold', pad=12)
    ax.set_xlabel('Time Slots', fontsize=11, labelpad=8)
    ax.set_ylabel('Classrooms', fontsize=11, labelpad=8)

    fig.colorbar(cax, ax=ax, label='Occupied Hours')
    fig.tight_layout()
    fig.savefig(abs_path, dpi=150)
    plt.close(fig)
    return abs_path
