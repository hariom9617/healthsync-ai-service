from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class ChatRequest(BaseModel):
    message: str
    user_context: str
    conversation_history: List[Dict[str, str]] = []

class ChatResponse(BaseModel):
    reply: str
    model: str

class SymptomRequest(BaseModel):
    symptoms: List[str]
    user_context: str

class SymptomResponse(BaseModel):
    possible_causes: List[str]
    lifestyle_factors: List[str]
    urgency: str  # low, medium, high
    recommendation: str
    see_doctor: bool

class WorkoutPlanRequest(BaseModel):
    user_context: str
    goals: List[str]
    experience_level: str  # beginner, intermediate, advanced
    available_days: int
    session_duration: int  # minutes

class WorkoutDay(BaseModel):
    day: str
    exercises: List[Dict[str, Any]]
    focus: str

class WorkoutPlan(BaseModel):
    weekly_plan: List[WorkoutDay]
    principles: List[str]
    progression_tips: List[str]

class WorkoutPlanResponse(BaseModel):
    plan: WorkoutPlan
    estimated_duration_weeks: int

class WeeklyStats(BaseModel):
    avg_sleep_hours: float
    avg_steps: int
    avg_calories: int
    workouts_completed: int
    active_days: int
    rest_days: int

class Insight(BaseModel):
    title: str
    insight: str
    action_item: str
    category: str  # nutrition, sleep, training, recovery

class InsightsRequest(BaseModel):
    weekly_stats: WeeklyStats
    user_context: str
    focus_areas: List[str] = []

class InsightsResponse(BaseModel):
    insights: List[Insight]
    summary: str
    priority_actions: List[str]

class LoadKBResponse(BaseModel):
    chunks_loaded: int
    message: str
