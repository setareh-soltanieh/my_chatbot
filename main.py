from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import requests
import os

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "https://ollama.com/api").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "gemma3:12b")
OLLAMA_TIMEOUT_SECONDS = float(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "60"))


class Message(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]


@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")


@app.post("/chat")
def chat(request: ChatRequest):
    if not OLLAMA_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="OLLAMA_API_KEY is not set. Add it to your .env file.",
        )

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/chat",
            headers={"Authorization": f"Bearer {OLLAMA_API_KEY}"},
            json={
                "model": OLLAMA_MODEL,
                "messages": [m.model_dump() for m in request.messages],
                "stream": False,
            },
            timeout=OLLAMA_TIMEOUT_SECONDS,
        )
    except requests.Timeout:
        raise HTTPException(
            status_code=504,
            detail="Ollama took too long to respond. Try again in a moment.",
        )
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not reach Ollama: {exc}",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code,
            detail=get_ollama_error(response),
        )

    try:
        data = response.json()
        reply = data["message"]["content"]
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Ollama returned an unexpected response.",
        )

    return {"reply": reply}


def get_ollama_error(response: requests.Response) -> str:
    try:
        data = response.json()
    except ValueError:
        return response.text or "Ollama returned an error."

    message = data.get("error") or data.get("detail") or response.text
    if "model" in message and "not found" in message:
        return (
            f"{message}. Set OLLAMA_MODEL in .env to a model available from "
            "https://ollama.com/api/tags."
        )
    return message
