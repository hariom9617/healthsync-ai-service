from fastapi import APIRouter
from app.services.rag_service import get_rag_response
from app.models.schemas import InsightsRequest, InsightsResponse, Insight, WeeklyStats
import json
import re

router = APIRouter()

@router.post("/insights", response_model=InsightsResponse)
async def generate_insights(req: InsightsRequest):
    """Generate personalized insights based on weekly health stats."""
    
    stats_summary = f"""
    Weekly Stats:
    - Average Sleep: {req.weekly_stats.avg_sleep_hours} hours
    - Average Steps: {req.weekly_stats.avg_steps:,}
    - Average Calories: {req.weekly_stats.avg_calories:,}
    - Workouts Completed: {req.weekly_stats.workouts_completed}
    - Active Days: {req.weekly_stats.active_days}
    - Rest Days: {req.weekly_stats.rest_days}
    """
    
    focus_areas_str = ", ".join(req.focus_areas) if req.focus_areas else "general wellness"
    
    insights_prompt = f"""
    Analyze these weekly health stats and provide personalized insights:
    {stats_summary}
    User context: {req.user_context}
    Focus areas: {focus_areas_str}
    
    Return JSON only:
    {{
        "insights": [
            {{
                "title": "Insight Title",
                "insight": "Detailed explanation",
                "action_item": "Specific actionable advice",
                "category": "nutrition|sleep|training|recovery"
            }}
        ],
        "summary": "Brief weekly summary",
        "priority_actions": ["action1", "action2"]
    }}
    """
    
    response = await get_rag_response(
        message=insights_prompt,
        user_context=req.user_context,
        conversation_history=[],
        stream=False
    )
    
    try:
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            insights_data = data.get("insights", [])
            insights = [Insight(**insight) for insight in insights_data]
            
            return InsightsResponse(
                insights=insights,
                summary=data.get("summary", "Weekly analysis complete"),
                priority_actions=data.get("priority_actions", [])
            )
        else:
            # Fallback if JSON parsing fails
            return InsightsResponse(
                insights=[],
                summary="Unable to generate insights",
                priority_actions=["Please try again"]
            )
    except json.JSONDecodeError:
        return InsightsResponse(
            insights=[],
            summary="Insight generation error",
            priority_actions=["Please try again"]
        )

@router.post("/insights/load-kb")
async def load_knowledge_base():
    """Load knowledge base into vector store (admin endpoint)."""
    from app.knowledge_base.loader import load_knowledge_base
    
    try:
        chunks_loaded = await load_knowledge_base()
        return {"chunks_loaded": chunks_loaded, "message": "Knowledge base loaded successfully"}
    except Exception as e:
        return {"chunks_loaded": 0, "message": f"Error loading knowledge base: {str(e)}"}
