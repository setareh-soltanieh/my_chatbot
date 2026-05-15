from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from chatbot_agent import GROQ_API_KEY, GROQ_MODEL, build_agent
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

os.environ.setdefault("LANGSMITH_PROJECT", "chatbot-agent")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")


class Message(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]
    thread_id: str | None = None


agent = build_agent()


@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")


@app.post("/chat")
def chat(request: ChatRequest):
    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GROQ_API_KEY is not set. Add it to your .env file.",
        )

    try:
        result = agent.invoke(
            {"messages": to_langchain_messages(request.messages)},
            config=get_agent_config(request),
        )
    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Groq took too long to respond. Try again in a moment.",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=get_agent_error(exc),
        )

    reply_text = get_reply_text(result["messages"])
    if not reply_text:
        raise HTTPException(
            status_code=502,
            detail="The agent returned an unexpected response.",
        )

    return {"reply": reply_text}


def get_agent_config(request: ChatRequest) -> dict:
    return {
        "run_name": "chatbot-agent",
        "tags": ["chatbot", "langgraph", "groq"],
        "metadata": {
            "groq_model": GROQ_MODEL,
            "message_count": len(request.messages),
        },
        "configurable": {
            "thread_id": request.thread_id or "chat-ui",
        },
    }


def to_langchain_messages(messages: list[Message]) -> list[BaseMessage]:
    converted: list[BaseMessage] = []
    for message in messages:
        match message.role:
            case "system":
                converted.append(SystemMessage(content=message.content))
            case "user":
                converted.append(HumanMessage(content=message.content))
            case "assistant":
                converted.append(AIMessage(content=message.content))
            case "tool":
                converted.append(ToolMessage(content=message.content, tool_call_id="chat-ui-tool"))
    return converted


def get_reply_text(messages: list[BaseMessage]) -> str:
    for message in reversed(messages):
        if isinstance(message, AIMessage) and message.text:
            return message.text
    return ""


def get_agent_error(exc: Exception) -> str:
    message = str(exc) or exc.__class__.__name__
    if "model" in message and "not found" in message:
        return (
            f"{message}. Set GROQ_MODEL in .env to a model available from "
            "https://api.groq.com/openai/v1/models."
        )
    if "tool_use_failed" in message:
        return (
            f"{message}. The selected Groq model failed to produce a valid native tool call. "
            "Try GROQ_MODEL=qwen/qwen3-32b or openai/gpt-oss-120b."
        )
    return f"Could not reach the LangGraph agent: {message}"
