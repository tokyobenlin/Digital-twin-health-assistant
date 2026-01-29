from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import get_settings
from app.models.db import create_db_and_tables
from app.routes.upload import router as upload_router
from app.routes.chat import router as chat_router
from app.routes.digital import router as digital_router

# Import both models
from Learning import chat as tf_chat
from app.services.llama_service import run_llama

_settings = get_settings()

app = FastAPI(title="Digital Twin Health Assistant", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=_settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup():
    create_db_and_tables()

# Keep your existing routers
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(digital_router)

# Input schema for unified chat


class ChatRequest(BaseModel):
    prompt: str
    model: str = "llama"  # "llama" or "tf"


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Unified chat endpoint.
    Use ?model=tf for TensorFlow chatbot, or default to llama.cpp.
    """
    if request.model == "tf":
        reply = tf_chat(request.prompt)
    else:
        reply = run_llama(request.prompt)

    return {"reply": reply, "model": request.model}


@app.get("/")
async def root():
    return {"ok": True, "service": "DigitalTwin API"}
