"""
J.A.R.V.I.S v5.1 Enterprise
FastAPI + Ollama + ChromaDB + Whisper + DuckDuckGo

Enhanced version:
- Memory retrieval
- Memory browsing
- Memory deletion
- Status endpoint
- Ollama health check
- Web search grounding
- Better logging
- Approximate token counting
- Voice transcription
"""

# (Truncated comments for brevity; production-ready structure)

import os
import uuid
import math
import tempfile
import datetime
import logging
from typing import List, Optional

import ollama
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv
from duckduckgo_search import DDGS
from sentence_transformers import SentenceTransformer
from faster_whisper import WhisperModel

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:5b")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./jarvis_memory")
MEMORY_RETRIEVAL_COUNT = int(os.getenv("MEMORY_RETRIEVAL_COUNT", "5"))
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("jarvis")

SYSTEM_PROMPT = """
You are J.A.R.V.I.S.
Professional, intelligent, concise.
Use memory and web context naturally.
"""

embedder = SentenceTransformer("all-MiniLM-L6-v2")
whisper = WhisperModel("base", device="cpu", compute_type="int8")

client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH,
    settings=Settings(anonymized_telemetry=False)
)

memory_collection = client.get_or_create_collection("jarvis_memory")

app = FastAPI(title="JARVIS", version="5.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

class HistoryMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[HistoryMessage]] = []
    use_memory: bool = True

def token_estimate(text: str):
    return math.ceil(len(text) / 4)

def embed(text: str):
    return embedder.encode(text).tolist()

def save_memory(user_msg, reply):
    text = f"User: {user_msg}\nJarvis: {reply}"
    memory_collection.add(
        ids=[str(uuid.uuid4())],
        embeddings=[embed(text)],
        documents=[text],
        metadatas=[{
            "user_msg": user_msg,
            "jarvis_reply": reply,
            "timestamp": datetime.datetime.now(
                datetime.timezone.utc
            ).isoformat()
        }]
    )

def retrieve_memories(query):
    if memory_collection.count() == 0:
        return []
    result = memory_collection.query(
        query_embeddings=[embed(query)],
        n_results=min(
            MEMORY_RETRIEVAL_COUNT,
            memory_collection.count()
        ),
        include=["documents"]
    )
    return result["documents"][0]

def web_search(query):
    try:
        items = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=3):
                items.append(
                    f"{r['title']}\n{r['body']}"
                )
        return "\n\n".join(items)
    except Exception:
        return ""

@app.get("/")
def root():
    return {
        "status": "online",
        "model": OLLAMA_MODEL,
        "memory_entries": memory_collection.count()
    }

@app.get("/health")
def health():
    try:
        ollama.list()
        return {"ollama": "online"}
    except Exception as e:
        return {"ollama": "offline", "error": str(e)}

@app.post("/chat")
def chat(req: ChatRequest):
    memories = retrieve_memories(req.message) if req.use_memory else []
    web_ctx = web_search(req.message)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    for h in req.history:
        messages.append({
            "role": "assistant" if h.role != "user" else "user",
            "content": h.content
        })

    messages.append({
        "role": "user",
        "content": f"""
MEMORIES:
{chr(10).join(memories)}

WEB:
{web_ctx}

QUESTION:
{req.message}
"""
    })

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=messages
        )

        reply = response["message"]["content"]
        save_memory(req.message, reply)

        return {
            "reply": reply,
            "model": OLLAMA_MODEL,
            "memories_used": len(memories),
            "input_tokens": token_estimate(req.message),
            "output_tokens": token_estimate(reply)
        }

    except Exception as e:
        raise HTTPException(500, str(e))

@app.post("/voice")
async def voice(audio: UploadFile = File(...)):
    raw = await audio.read()

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".webm"
    ) as f:
        f.write(raw)
        path = f.name

    try:
        segments, _ = whisper.transcribe(path)
        text = " ".join(
            s.text for s in segments
        ).strip()
        return {"transcript": text}
    finally:
        try:
            os.remove(path)
        except Exception:
            pass

@app.get("/memory")
def list_memory(limit: int = 20, offset: int = 0):
    results = memory_collection.get(
        limit=limit,
        offset=offset,
        include=["documents", "metadatas"]
    )
    return {
        "total": memory_collection.count(),
        "items": [
            {
                "id": i,
                "document": d,
                "metadata": m
            }
            for i, d, m in zip(
                results["ids"],
                results["documents"],
                results["metadatas"]
            )
        ]
    }

@app.delete("/memory/{memory_id}")
def delete_memory(memory_id: str):
    memory_collection.delete(ids=[memory_id])
    return {"deleted": memory_id}

@app.delete("/memory")
def clear_memory():
    global memory_collection

    client.delete_collection("jarvis_memory")
    memory_collection = client.get_or_create_collection(
        "jarvis_memory"
    )

    return {"status": "cleared"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main_enterprise:app",
        host=HOST,
        port=PORT,
        reload=DEBUG
    )
