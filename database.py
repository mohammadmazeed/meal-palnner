"""Database configuration and utilities."""
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")

def get_connection():
    """Get a database connection."""
    return psycopg2.connect(DATABASE_URL)

def init_db():
    """Initialize database tables."""
    conn = get_connection()
    cur = conn.cursor()
    
    # Create meals table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            calories INT,
            protein FLOAT,
            carbs FLOAT,
            fats FLOAT,
            meal_type VARCHAR(50),
            health_tip TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create weekly_goals table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS weekly_goals (
            id SERIAL PRIMARY KEY,
            day_of_week VARCHAR(10) NOT NULL,
            daily_calories INT,
            daily_protein FLOAT,
            daily_carbs FLOAT,
            daily_fats FLOAT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")