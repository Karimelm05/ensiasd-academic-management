"""
Seed Professor Types for Phase 2
This script creates the three default professor types as specified in the requirements.
"""

import sys
from pathlib import Path

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import ProfessorType, Admin

def seed_professor_types():
    """
    Create 10+ professor types for testing
    """
    
    app = create_app('development')
    
    with app.app_context():
        print("Starting professor types seeding...")
        
        # Get the first admin to assign as creator (or use None)
        admin = Admin.query.first()
        admin_id = admin.id if admin else None
        
        # Professor types data
        prof_types_data = [
            ("Professeur Assistant", 10, 1.0, 1.0, 1.5, 150.0, True, "Part-time assistant professor"),
            ("Professeur Permanent (8h)", 8, 1.0, 1.0, 1.5, 0.0, False, "Permanent salaried professor with 8h load"),
            ("Professeur Permanent (20h)", 20, 1.0, 1.0, 1.5, 0.0, False, "Permanent salaried professor with 20h load"),
            ("Maître Assistant", 12, 1.0, 1.0, 1.5, 200.0, True, "Senior part-time assistant"),
            ("Chargé de Cours", 15, 1.0, 1.0, 1.5, 180.0, True, "Lecturer teaching focused"),
            ("Professeur Contractuel", 18, 1.0, 1.0, 1.5, 0.0, False, "Contract-based permanent professor"),
            ("Doctorant", 6, 0.8, 0.8, 1.2, 100.0, True, "PhD student teaching assistant"),
            ("Maître de Conférences", 16, 1.0, 1.0, 1.5, 0.0, False, "Senior lecturer permanent position"),
            ("Professeur Agrégé", 22, 1.0, 1.0, 1.5, 0.0, False, "Tenured professor with research duties"),
            ("Formateur Externe", 10, 1.0, 1.0, 1.5, 120.0, True, "External trainer or industry expert"),
            ("Chercheur Invité", 8, 0.9, 0.9, 1.3, 160.0, True, "Visiting researcher or scholar"),
            ("Moniteur", 5, 0.8, 0.8, 1.0, 80.0, True, "Lab/course monitor assistant"),
        ]
        
        created = 0
        for name, max_h, tp_w, cours_w, td_w, cost, vacataire, desc in prof_types_data:
            existing = ProfessorType.query.filter_by(name=name).first()
            if existing:
                print(f"  ○ Already exists: {name}")
                continue
            
            prof_type = ProfessorType(
                name=name,
                max_hours=max_h,
                tp_hours_weight=tp_w,
                cours_hours_weight=cours_w,
                td_hours_weight=td_w,
                hourly_cost=cost,
                is_vacataire=vacataire,
                description=desc,
                created_by_admin_id=admin_id
            )
            db.session.add(prof_type)
            created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} professor types")
        else:
            print("  ○ All professor types already exist")


if __name__ == '__main__':
    seed_professor_types()
