from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from app.services.vector_store import get_vector_store
from app.services.llm_service import get_llm

HEALTH_COACH_SYSTEM = """You are HealthSync AI Coach - an expert in fitness, nutrition, 
and wellness coaching.

User's current health context:
{user_context}

Relevant health knowledge:
{context}

Guidelines:
- Be concise, motivating, and evidence-based
- Personalize advice using the user's health data above  
- Never diagnose medical conditions
- For serious symptoms, always recommend consulting a doctor
- Keep responses under 200 words unless detailed plan requested
"""

async def get_rag_response(
    message: str,
    user_context: str,
    conversation_history: list,
    stream: bool = False
):
    vs = get_vector_store()
    retriever = vs.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 4}
    )
    
    relevant_docs = await retriever.ainvoke(message)
    
    print("\n🔍 Retrieved Documents:\n")
    for i, doc in enumerate(relevant_docs):
        print(f"Doc {i+1}:")
        print(doc.page_content[:200])
        print("-" * 50)
    
    context = "\n\n".join([doc.page_content for doc in relevant_docs])
    
    system_prompt = HEALTH_COACH_SYSTEM.format(
        user_context=user_context,
        context=context
    )
    
    # Build LangChain message objects
    messages = [SystemMessage(content=system_prompt)]
    for msg in conversation_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=message))
    
    llm = get_llm(streaming=stream)
    
    if stream:
        return llm.astream(messages)
    else:
        response = await llm.ainvoke(messages)
        return response.content