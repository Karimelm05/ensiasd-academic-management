"""Drop the entire database."""

import sys
from pathlib import Path
from urllib.parse import urlparse

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app
from sqlalchemy import create_engine, text


def drop_database(config_name: str | None = None):
    """Drop the entire database."""
    app = create_app(config_name or 'development')
    
    db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    
    # Parse the database URI to extract database name
    parsed = urlparse(db_uri)
    db_name = parsed.path.lstrip('/')
    
    # Create connection string without database name
    base_uri = f"{parsed.scheme}://{parsed.netloc}/"
    
    # Safety confirmation
    print("\n⚠️  WARNING: This will DROP THE ENTIRE DATABASE!")
    print("   All data, tables, and schema will be permanently deleted.")
    print(f"   Database: {db_name}")
    print(f"   Connection: {parsed.netloc}")
    
    confirmation = input("\nType 'DROP DATABASE' to confirm: ")
    
    if confirmation != "DROP DATABASE":
        print("❌ Operation cancelled. Database was not dropped.")
        return
    
    print(f"\n🗑️  Dropping database '{db_name}'...")
    try:
        # Connect to MySQL server without specifying database
        engine = create_engine(base_uri)
        with engine.connect() as conn:
            # Need to set isolation level to AUTOCOMMIT for DROP DATABASE
            conn.execute(text("COMMIT"))
            conn.execute(text(f"DROP DATABASE IF EXISTS `{db_name}`"))
            print(f"✅ Database '{db_name}' dropped successfully!")
            
        print("\nTo recreate the database:")
        print(f"   CREATE DATABASE {db_name};")
        print("\nOr run:")
        print("   flask db upgrade")
        print("   python scripts/seed/seed_all.py")
        
    except Exception as e:
        print(f"❌ Error dropping database: {e}")
        raise
    finally:
        engine.dispose()


if __name__ == '__main__':
    drop_database()
