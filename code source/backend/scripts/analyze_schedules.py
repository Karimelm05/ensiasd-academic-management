"""Analyze schedule distribution"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import Schedule, Module

app = create_app()
with app.app_context():
    schedules = db.session.query(Schedule).filter_by(generation_id='test_advanced_gen_1').all()
    print(f'Total: {len(schedules)} schedules\n')
    
    # Group by module
    mods = {}
    for s in schedules:
        if s.professor_module_element and s.professor_module_element.module_element:
            mid = s.professor_module_element.module_element.module_id
            if mid not in mods:
                mods[mid] = {'cours': 0, 'td': 0, 'tp': 0}
            mods[mid][s.session_type] += 1
    
    print('Per module:')
    for mid in sorted(mods.keys()):
        counts = mods[mid]
        module = db.session.query(Module).get(mid)
        print(f'  {module.name} (ID: {mid}):')
        print(f'    cours={counts["cours"]}, td={counts["td"]}, tp={counts["tp"]} | total={sum(counts.values())}')
