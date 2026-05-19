from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from dotenv import load_dotenv
import psycopg2
from datetime import datetime, date, timedelta
from schemas import MealLogRequest, MealResponse, DailySummary, WeeklyBreakdown
from ai_service import extract_meal_nutrition
import pandas as pd
from io import StringIO

load_dotenv()

app = FastAPI(title="Meal Planner API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv("DATABASE_URL")

def get_db_connection():
    """Get database connection."""
    return psycopg2.connect(DATABASE_URL)

@app.get("/")
async def root():
    """Serve index.html as homepage"""
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    return {"message": "Meal Planner API is running"}

@app.get("/index.html")
async def serve_index():
    """Serve index.html"""
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    return {"error": "index.html not found"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/meals/log", response_model=MealResponse)
async def log_meal(request: MealLogRequest):
    """Log a meal by description. AI extracts nutrition data."""
    try:
        nutrition_data = extract_meal_nutrition(request.meal_description)
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO meals (name, calories, protein, carbs, fats, meal_type, health_tip)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id, name, calories, protein, carbs, fats, meal_type, health_tip, created_at
        """, (
            nutrition_data.get("meal_name", "Unknown"),
            nutrition_data.get("calories", 0),
            nutrition_data.get("protein", 0),
            nutrition_data.get("carbs", 0),
            nutrition_data.get("fats", 0),
            nutrition_data.get("meal_type", "snack"),
            nutrition_data.get("health_tip", "")
        ))
        
        result = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return MealResponse(
            id=result[0],
            name=result[1],
            calories=result[2],
            protein=result[3],
            carbs=result[4],
            fats=result[5],
            meal_type=result[6],
            health_tip=result[7],
            created_at=result[8]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/meals/today", response_model=list[MealResponse])
async def get_today_meals():
    """Get all meals logged today."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id, name, calories, protein, carbs, fats, meal_type, health_tip, created_at
            FROM meals
            WHERE DATE(created_at) = CURRENT_DATE
            ORDER BY created_at DESC
        """)
        
        rows = cur.fetchall()
        cur.close()
        conn.close()
        
        return [
            MealResponse(
                id=row[0],
                name=row[1],
                calories=row[2],
                protein=row[3],
                carbs=row[4],
                fats=row[5],
                meal_type=row[6],
                health_tip=row[7],
                created_at=row[8]
            )
            for row in rows
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/meals/{meal_id}")
async def delete_meal(meal_id: int):
    """Delete a meal by ID."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM meals WHERE id = %s", (meal_id,))
        
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Meal not found")
        
        conn.commit()
        cur.close()
        conn.close()
        
        return {"message": "Meal deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/nutrition/today-summary", response_model=DailySummary)
async def get_today_summary():
    """Get today's nutrition summary."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT 
                COALESCE(SUM(calories), 0) as total_calories,
                COALESCE(SUM(protein), 0) as total_protein,
                COALESCE(SUM(carbs), 0) as total_carbs,
                COALESCE(SUM(fats), 0) as total_fats,
                COUNT(*) as meal_count
            FROM meals
            WHERE DATE(created_at) = CURRENT_DATE
        """)
        
        row = cur.fetchone()
        cur.close()
        conn.close()
        
        return DailySummary(
            total_calories=int(row[0]),
            total_protein=float(row[1]),
            total_carbs=float(row[2]),
            total_fats=float(row[3]),
            meal_count=int(row[4])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/nutrition/weekly")
async def get_weekly_summary():
    """Get weekly nutrition breakdown with Pandas."""
    try:
        conn = get_db_connection()
        
        query = """
            SELECT 
                DATE(created_at) as date,
                meal_type,
                calories,
                protein,
                carbs,
                fats
            FROM meals
            WHERE created_at >= CURRENT_DATE - INTERVAL '7 days'
            ORDER BY created_at DESC
        """
        
        df = pd.read_sql(query, conn)
        conn.close()
        
        if df.empty:
            return {
                "dates": [],
                "average_calories": 0,
                "most_common_meal_type": "N/A",
                "total_meals": 0,
                "daily_breakdown": []
            }
        
        daily_summary = df.groupby('date').agg({
            'calories': 'sum',
            'protein': 'sum',
            'carbs': 'sum',
            'fats': 'sum'
        }).reset_index()
        
        daily_summary.columns = ['date', 'total_calories', 'total_protein', 'total_carbs', 'total_fats']
        daily_summary['date'] = daily_summary['date'].astype(str)
        
        average_calories = float(daily_summary['total_calories'].mean())
        most_common_meal_type = df['meal_type'].mode()[0] if not df['meal_type'].mode().empty else "N/A"
        
        return {
            "dates": daily_summary['date'].tolist(),
            "average_calories": round(average_calories, 2),
            "most_common_meal_type": most_common_meal_type,
            "total_meals": len(df),
            "daily_breakdown": [
                {
                    "date": row['date'],
                    "calories": int(row['total_calories']),
                    "protein": round(row['total_protein'], 2),
                    "carbs": round(row['total_carbs'], 2),
                    "fats": round(row['total_fats'], 2)
                }
                for _, row in daily_summary.iterrows()
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)