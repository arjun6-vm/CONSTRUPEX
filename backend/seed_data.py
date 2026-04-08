
import os
import time
from sqlalchemy import create_engine, text

# Database Config
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://construprex_user:secure_password_123@localhost:5432/construprex_db')

def wait_for_db(engine, retries=10, delay=2):
    """Wait for database to be ready"""
    for i in range(retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✅ Database is ready.")
            return True
        except Exception as e:
            print(f"⏳ Waiting for database... ({i+1}/{retries}) - {str(e)}")
            time.sleep(delay)
    return False

def seed_zones(engine):
    """Create table and insert mock zones"""
    with engine.connect() as conn:
        try:
            # Enable PostGIS
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis;"))
            
            # Create Table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS urban_zones (
                    id SERIAL PRIMARY KEY,
                    zone_id VARCHAR(50),
                    zone_type VARCHAR(50),
                    max_height FLOAT,
                    setback FLOAT,
                    geom GEOMETRY(Polygon, 4326)
                );
            """))
            
            # Check if data exists
            result = conn.execute(text("SELECT COUNT(*) FROM urban_zones")).scalar()
            if result > 0:
                print(f"ℹ️  Database already has {result} zones. Skipping seed.")
                return

            # Insert Mock Data (A square zone around a central point, e.g., Bangalore coords)
            # Zone 1: Residential
            conn.execute(text("""
                INSERT INTO urban_zones (zone_id, zone_type, max_height, setback, geom)
                VALUES (
                    'RES-BLR-001', 
                    'Residential', 
                    15.0, 
                    5.0,
                    ST_GeomFromText('POLYGON((77.5 12.9, 77.6 12.9, 77.6 13.0, 77.5 13.0, 77.5 12.9))', 4326)
                );
            """))

            # Zone 2: Commercial
            conn.execute(text("""
                INSERT INTO urban_zones (zone_id, zone_type, max_height, setback, geom)
                VALUES (
                    'COM-BLR-001', 
                    'Commercial', 
                    30.0, 
                    8.0,
                    ST_GeomFromText('POLYGON((77.6 12.9, 77.7 12.9, 77.7 13.0, 77.6 13.0, 77.6 12.9))', 4326)
                );
            """))
            
            conn.commit()
            print("🌱 Database seeded successfully with 2 mock zones.")

        except Exception as e:
            print(f"❌ Seeding failed: {e}")

if __name__ == "__main__":
    print("🚀 Starting Database Seeder...")
    engine = create_engine(DATABASE_URL)
    
    if wait_for_db(engine):
        seed_zones(engine)
        print("Done.")
    else:
        print("Could not connect to database.")
