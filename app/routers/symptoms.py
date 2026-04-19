from fastapi import APIRouter
from app.services.rag_service import get_rag_response
from app.models.schemas import SymptomRequest, SymptomResponse
import json
import re

router = APIRouter()

@router.post("/symptoms", response_model=SymptomResponse)
async def check_symptoms(req: SymptomRequest):
    """Analyze symptoms from fitness/lifestyle perspective."""
    
    symptom_prompt = f"""
    User symptoms: {', '.join(req.symptoms)}
    User context: {req.user_context}
    
    Analyze these symptoms from a fitness/lifestyle perspective.
    Return JSON only:
    {{
        "possible_causes": ["cause1", "cause2"],
        "lifestyle_factors": ["factor1"],
        "urgency": "low|medium|high",
        "recommendation": "actionable advice",
        "see_doctor": true|false
    }}
    """
    
    response = await get_rag_response(
        message=symptom_prompt,
        user_context=req.user_context,
        conversation_history=[],
        stream=False
    )
    
    try:
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            return SymptomResponse(**data)
        else:
            # Fallback if JSON parsing fails
            return SymptomResponse(
                possible_causes=["Unable to analyze"],
                lifestyle_factors=["Consult healthcare provider"],
                urgency="medium",
                recommendation=response,
                see_doctor=True
            )
    except json.JSONDecodeError:
        return SymptomResponse(
            possible_causes=["Analysis error"],
            lifestyle_factors=["Consult healthcare provider"],
            urgency="medium",
            recommendation=response,
            see_doctor=True
        )
