from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import chat, symptoms, workout, insights,kb
from app.services.vector_store import init_vector_store

app = FastAPI(title="HealthSync AI Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await init_vector_store()

app.include_router(chat.router, prefix="/ai", tags=["chat"])
app.include_router(symptoms.router, prefix="/ai", tags=["symptoms"])
app.include_router(workout.router, prefix="/ai", tags=["workout"])
app.include_router(insights.router, prefix="/ai", tags=["insights"])
app.include_router(kb.router, tags=["knowledge"])

@app.get("/health")
def health():
    return {"status": "ok", "service": "healthsync-ai"}