"""
Database Migration Script for Phase 1 Updates

This script helps generate migrations for the new schema changes.
Run this after updating the models to create the migration files.

Usage:
    flask db migrate -m "Phase 1: Add admin tracking and updated fields"
    flask db upgrade
"""

# After running the above commands, the following changes will be applied:

# 1. User table:
#    - Added: password (String 256)
#    - Added: created_at (DateTime)
#    - Added: updated_at (DateTime)

# 2. AcademicSession table:
#    - Renamed: year -> academic_year
#    - Removed: period
#    - Added: start_date (Date)
#    - Added: end_date (Date)
#    - Added: created_by_admin_id (Integer, FK)
#    - Added: created_at (DateTime)
#    - Added: updated_at (DateTime)

# 3. Major table:
#    - Added: description (Text)
#    - Added: academic_year (String)
#    - Changed: semester (String -> Integer)
#    - Added: created_by_admin_id (Integer, FK)
#    - Added: created_at (DateTime)
#    - Added: updated_at (DateTime)

# 4. Module table:
#    - Added: description (Text)
#    - Added: created_by_admin_id (Integer, FK)
#    - Added: created_at (DateTime)
#    - Added: updated_at (DateTime)
#    - Changed: code to NOT NULL

# 5. Element table:
#    - Changed: description (String 256 -> Text)
#    - Added: created_at (DateTime)
#    - Added: updated_at (DateTime)
#    - Changed: code to NOT NULL

# 6. ModuleElement table:
#    - Changed: cours_hours (String -> Integer)
#    - Changed: td_hours (String -> Integer)
#    - Changed: tp_hours (String -> Integer)
#    - Added: priority_level (Integer, default=3)
#    - Added: preferred_time_slot (String)
#    - Added: created_at (DateTime)
#    - Added: updated_at (DateTime)

# 7. Classroom table:
#    - Changed: equipment (String 256 -> Text)
#    - Added: created_by_admin_id (Integer, FK)
#    - Added: created_at (DateTime)
#    - Added: updated_at (DateTime)

print("""
To apply these migrations:

1. Generate migration:
   flask db migrate -m "Phase 1: Add admin tracking and updated fields"

2. Review the migration file in migrations/versions/

3. Apply migration:
   flask db upgrade

4. If you need to rollback:
   flask db downgrade

Note: Make sure to backup your database before running migrations!
""")
