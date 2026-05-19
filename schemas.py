"""Pydantic models for request/response validation."""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class MealLogRequest(BaseModel):
    """Request model for logging a meal with plain English description."""
    meal_description: str

class MealResponse(BaseModel):
    """Response model for meal data."""
    id: Optional[int] = None
    name: str
    calories: int
    protein: float
    carbs: float
    fats: float
    meal_type: str
    health_tip: str
    created_at: Optional[datetime] = None

class DailySummary(BaseModel):
    """Daily nutrition summary."""
    total_calories: int
    total_protein: float
    total_carbs: float
    total_fats: float
    meal_count: int

class WeeklyBreakdown(BaseModel):
    """Weekly breakdown of nutrition."""
    dates: list[str]
    average_calories: float
    most_common_meal_type: str
    total_meals: int