from typing import Literal
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, MessagesState, StateGraph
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

OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "https://ollama.com").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "gemma3:12b")
OLLAMA_TIMEOUT_SECONDS = float(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "60"))
OLLAMA_HOST = OLLAMA_BASE_URL.removesuffix("/api")


class Message(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]
    thread_id: str | None = None


def build_agent():
    client_kwargs = {"timeout": OLLAMA_TIMEOUT_SECONDS}
    if OLLAMA_API_KEY:
        client_kwargs["headers"] = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}

    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_HOST,
        client_kwargs=client_kwargs,
    )

    def call_model(state: MessagesState):
        response = llm.invoke(state["messages"])
        return {"messages": [response]}

    graph = StateGraph(MessagesState)
    graph.add_node("agent", call_model)
    graph.add_edge(START, "agent")
    graph.add_edge("agent", END)
    return graph.compile()


agent = build_agent()


@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")


@app.post("/chat")
def chat(request: ChatRequest):
    if requires_api_key() and not OLLAMA_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="OLLAMA_API_KEY is not set. Add it to your .env file, or use a local Ollama host.",
        )

    try:
        result = agent.invoke(
            {"messages": to_langchain_messages(request.messages)},
            config=get_agent_config(request),
        )
    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Ollama took too long to respond. Try again in a moment.",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=get_agent_error(exc),
        )

    reply = result["messages"][-1]
    if not isinstance(reply, AIMessage):
        raise HTTPException(
            status_code=502,
            detail="The agent returned an unexpected response.",
        )

    return {"reply": reply.text}


def get_agent_config(request: ChatRequest) -> dict:
    return {
        "run_name": "chatbot-agent",
        "tags": ["chatbot", "langgraph", "ollama"],
        "metadata": {
            "ollama_model": OLLAMA_MODEL,
            "ollama_host": OLLAMA_HOST,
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


def requires_api_key() -> bool:
    host = urlparse(OLLAMA_HOST).netloc.lower()
    return host in {"ollama.com", "www.ollama.com"}


def get_agent_error(exc: Exception) -> str:
    message = str(exc) or exc.__class__.__name__
    if "model" in message and "not found" in message:
        return (
            f"{message}. Set OLLAMA_MODEL in .env to a model available from "
            "https://ollama.com/api/tags."
        )
    return f"Could not reach the LangGraph agent: {message}"
