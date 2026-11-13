"""Seed timetable generation logs (Phase 5 models)."""

import sys
from pathlib import Path

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import TimetableGenerationRequest


def seed_timetable_logs(config_name: str | None = None):
    """
    This seeder is deprecated - Phase 5 data is seeded via seed_phase5_data.py
    Keeping this for backward compatibility.
    """
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding timetable generation logs (deprecated - use seed_phase5_data.py)...")
        print("  ✓ Skipped (Phase 5 handles timetable generation data)")
        return
        
        # Legacy code below - not executed
        created = 0
        statuses = ['completed', 'in-progress', 'failed', 'queued']
        algorithms = ['greedy-v1', 'greedy-v2', 'genetic-algo', 'simulated-annealing']
        
        # Create 10+ logs
        for idx in range(12):
            gen_id = f'gen-{str(idx+1).zfill(3)}'
            existing = TimetableGenerationRequest.query.filter_by(generation_id=gen_id).first()
            if existing:
                continue
            
            log = TimetableGenerationRequest(
                generation_id=gen_id,
                status=statuses[idx % len(statuses)],
                algorithm=algorithms[idx % len(algorithms)],
                success_rate=f'{0.75 + (idx * 0.02):.2f}',
                time_seconds=f'{10 + (idx * 1.5):.1f}'
            )
            db.session.add(log)
            created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} timetable generation logs")
        else:
            print("  ○ All logs already exist")


if __name__ == '__main__':
    seed_timetable_logs()
