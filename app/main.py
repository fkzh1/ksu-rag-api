"""واجهة API لفريق الواجهة الأمامية (Frontend).

التشغيل:  uvicorn app.main:app --port 8001 --reload
(الباك اند على 8000، والشات بوت على 8001 عشان ما يتعارضون)
التوثيق التلقائي:  http://localhost:8001/docs
"""
import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Literal, Optional

from . import bot, config, llm, retrieval

app = FastAPI(title="KSU Chatbot - AI Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[Message] = []
    provider: Optional[Literal["openai", "llama"]] = None  # اختياري: يغيّر النموذج لهذا الطلب
    student_id: Optional[int] = None  # رقم الطالب في الباك اند (students.student_id) لأسئلة بياناته الشخصية


@app.get("/health")
def health():
    backend_ok = False
    try:
        backend_ok = requests.get(f"{config.BACKEND_URL}/", timeout=2).status_code == 200
    except requests.RequestException:
        pass
    return {
        "status": "ok",
        "default_provider": config.LLM_PROVIDER,
        "rag_backend": retrieval.backend_name(),
        "backend_url": config.BACKEND_URL,
        "backend_ok": backend_ok,
    }


@app.post("/chat")
def chat(req: ChatRequest):
    try:
        return bot.answer(req.question, [m.model_dump() for m in req.history],
                          req.provider, req.student_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
def chat_stream(req: ChatRequest):
    messages, _ = bot.build_messages(req.question, [m.model_dump() for m in req.history],
                                     req.student_id)
    return StreamingResponse(llm.chat_stream(messages, req.provider), media_type="text/plain; charset=utf-8")
from fastapi.responses import FileResponse

@app.get("/")
def home():
    return {"status": "ok", "service": "ksu-rag-api"}
