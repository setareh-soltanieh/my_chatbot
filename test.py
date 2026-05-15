from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver
from deepagents.backends.filesystem import FilesystemBackend
from langchain_ollama import ChatOllama

import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

PROJECT_ROOT = Path(__file__).parent
SKILLS_DIR = PROJECT_ROOT / "skills"

OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "https://ollama.com").rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2:7b")
OLLAMA_HOST = OLLAMA_BASE_URL.removesuffix("/api")

# Checkpointer is REQUIRED for human-in-the-loop
checkpointer = MemorySaver()

client_kwargs = {"timeout": 300}
if OLLAMA_API_KEY:
    client_kwargs["headers"] = {"Authorization": f"Bearer {OLLAMA_API_KEY}"}


llm = ChatOllama(
        model="qwen2:7b",
        base_url="http://localhost:11434",
        client_kwargs=client_kwargs,
        num_ctx=8192,
    )

agent = create_deep_agent(
    model=llm,
    backend = FilesystemBackend(root_dir=PROJECT_ROOT, virtual_mode=True),
    skills=[str(SKILLS_DIR)],
    checkpointer=checkpointer,  # Required!
)

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Use the about-setareh skill to briefly introduce Setareh in 2 sentences.",
            }
        ]
    },
    config={"configurable": {"thread_id": "12345"}},
)

print(result)
