"""
J.A.R.V.I.S v5.0
FastAPI + Ollama + ChromaDB + Whisper + DuckDuckGo
"""

import os
import uuid
import tempfile
import datetime
from typing import List, Optional

import ollama
import chromadb
from chromadb.config import Settings
from duckduckgo_search import DDGS
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from faster_whisper import WhisperModel

load_dotenv()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:5b")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./jarvis_memory")
MEMORY_RETRIEVAL_COUNT = int(os.getenv("MEMORY_RETRIEVAL_COUNT", "5"))
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

JARVIS_NAME = "J.A.R.V.I.S"
JARVIS_VERSION = "5.0"

SYSTEM_PROMPT = """
You are J.A.R.V.I.S (Just A Rather Very Intelligent System),
Tony Stark's AI assistant.
Speak intelligently, professionally, and occasionally address the user as 'sir'.
Use memory naturally when provided.
"""

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
whisper_model = WhisperModel("base", device="cpu", compute_type="int8")

chroma_client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH,
    settings=Settings(anonymized_telemetry=False),
)

memory_collection = chroma_client.get_or_create_collection(
    name="jarvis_memory"
)

app = FastAPI(title="JARVIS API", version=JARVIS_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class HistoryMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[HistoryMessage]] = []
    use_memory: bool = True

def embed_text(text: str):
    return embedding_model.encode(text).tolist()

def save_memory(user_msg: str, reply: str):
    text = f"User: {user_msg}\nJarvis: {reply}"
    memory_collection.add(
        ids=[str(uuid.uuid4())],
        embeddings=[embed_text(text)],
        documents=[text],
        metadatas=[{
            "timestamp": datetime.datetime.now(
                datetime.timezone.utc
            ).isoformat()
        }]
    )

def retrieve_memories(query: str):
    if memory_collection.count() == 0:
        return []
    result = memory_collection.query(
        query_embeddings=[embed_text(query)],
        n_results=min(MEMORY_RETRIEVAL_COUNT, memory_collection.count())
    )
    return result["documents"][0]

def web_search(query: str):
    try:
        out = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=3):
                out.append(
                    f"{r['title']}\n{r['body']}"
                )
        return "\n\n".join(out)
    except Exception:
        return ""

@app.get("/")
def root():
    return {
        "status": "online",
        "name": JARVIS_NAME,
        "version": JARVIS_VERSION,
        "model": OLLAMA_MODEL,
        "memory_entries": memory_collection.count()
    }

@app.post("/chat")
def chat(req: ChatRequest):
    memory_context = ""
    if req.use_memory:
        memories = retrieve_memories(req.message)
        if memories:
            memory_context = "\n".join(memories)

    search_context = web_search(req.message)

    messages = [{
        "role": "system",
        "content": SYSTEM_PROMPT
    }]

    for m in req.history:
        messages.append({
            "role": "user" if m.role == "user" else "assistant",
            "content": m.content
        })

    prompt = f"""
MEMORY:
{memory_context}

WEB:
{search_context}

USER:
{req.message}
"""

    messages.append({
        "role": "user",
        "content": prompt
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
            "memories_used": len(memory_context.splitlines()) if memory_context else 0,
            "input_tokens": 0,
            "output_tokens": 0
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.post("/voice")
async def voice(audio: UploadFile = File(...)):
    audio_bytes = await audio.read()

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".webm"
    ) as f:
        f.write(audio_bytes)
        temp_file = f.name

    try:
        segments, _ = whisper_model.transcribe(temp_file)
        transcript = " ".join(
            s.text for s in segments
        ).strip()

        return {
            "transcript": transcript
        }

    finally:
        try:
            os.remove(temp_file)
        except Exception:
            pass

@app.delete("/memory")
def clear_memory():
    global memory_collection

    chroma_client.delete_collection("jarvis_memory")

    memory_collection = chroma_client.get_or_create_collection(
        name="jarvis_memory"
    )

    return {"status": "cleared"}

if __name__ == "__main__":
    import uvicorn

    print(
        f"{JARVIS_NAME} v{JARVIS_VERSION} running on {HOST}:{PORT}"
    )

    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=DEBUG
    )
