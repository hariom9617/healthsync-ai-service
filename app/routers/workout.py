from fastapi import APIRouter
from app.services.rag_service import get_rag_response
from app.models.schemas import WorkoutPlanRequest, WorkoutPlanResponse, WorkoutPlan, WorkoutDay
import json
import re

router = APIRouter()

@router.post("/workout-plan", response_model=WorkoutPlanResponse)
async def generate_workout(req: WorkoutPlanRequest):
    """Generate personalized workout plan based on user profile and goals."""
    
    workout_prompt = f"""
    Create a {req.available_days}-day weekly workout plan for someone with {req.experience_level} experience level.
    Goals: {', '.join(req.goals)}
    Each session should be {req.session_duration} minutes.
    User context: {req.user_context}
    
    Return JSON only:
    {{
        "weekly_plan": [
            {{
                "day": "Monday",
                "exercises": [
                    {{"name": "Exercise Name", "sets": 3, "reps": "8-12", "rest": "60s", "notes": "Focus on form"}}
                ],
                "focus": "Upper Body Strength"
            }}
        ],
        "principles": ["principle1", "principle2"],
        "progression_tips": ["tip1", "tip2"]
    }}
    """
    
    response = await get_rag_response(
        message=workout_prompt,
        user_context=req.user_context,
        conversation_history=[],
        stream=False
    )
    
    try:
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            plan = WorkoutPlan(**data)
            return WorkoutPlanResponse(
                plan=plan,
                estimated_duration_weeks=12
            )
        else:
            # Fallback if JSON parsing fails
            return WorkoutPlanResponse(
                plan=WorkoutPlan(
                    weekly_plan=[],
                    principles=["Unable to generate plan"],
                    progression_tips=["Please try again"]
                ),
                estimated_duration_weeks=12
            )
    except json.JSONDecodeError:
        return WorkoutPlanResponse(
            plan=WorkoutPlan(
                weekly_plan=[],
                principles=["Plan generation error"],
                progression_tips=["Please try again"]
            ),
            estimated_duration_weeks=12
        )
