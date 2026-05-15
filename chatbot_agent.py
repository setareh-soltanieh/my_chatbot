import os
from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

PROJECT_ROOT = Path(__file__).parent
SKILLS_DIR = PROJECT_ROOT / "skills"

OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "https://ollama.com").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2:7b")
OLLAMA_TIMEOUT_SECONDS = float(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "60"))
OLLAMA_HOST = OLLAMA_BASE_URL.removesuffix("/api")

os.environ.setdefault("LANGSMITH_PROJECT", "chatbot-agent")


def build_agent():
    client_kwargs = {"timeout": OLLAMA_TIMEOUT_SECONDS}
    if OLLAMA_API_KEY:
        client_kwargs["headers"] = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}

    llm = ChatOllama(
        model=OLLAMA_MODEL,
        base_url="http://localhost:11434",
        client_kwargs=client_kwargs,
        num_ctx=8192,
    )

    return create_deep_agent(
        model=llm,
        system_prompt=(
            "You are the Chatbot project's main assistant. Use the configured skills when "
            "the user asks about a topic covered by a skill. When loading a skill file, call "
            "read_file with the argument name file_path. Follow skill instructions exactly, "
            "especially limits against inventing facts."
        ),
        backend=FilesystemBackend(root_dir=PROJECT_ROOT, virtual_mode=True),
        skills=[str(SKILLS_DIR)],
        checkpointer=MemorySaver(),
    )
