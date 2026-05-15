from deepagents import create_deep_agent
from langgraph.checkpoint.memory import MemorySaver
from deepagents.backends.filesystem import FilesystemBackend
from langchain_groq import ChatGroq

import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

PROJECT_ROOT = Path(__file__).parent

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "qwen/qwen3-32b")

# Checkpointer is REQUIRED for human-in-the-loop
checkpointer = MemorySaver()

llm = ChatGroq(
    model=GROQ_MODEL,
    api_key=GROQ_API_KEY,
    timeout=300,
    temperature=0,
)

agent = create_deep_agent(
    model=llm,
    backend = FilesystemBackend(root_dir=PROJECT_ROOT, virtual_mode=True),
    skills=[("/skills", "Portfolio")],
    checkpointer=checkpointer,  # Required!
)

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Use the identity skill to briefly introduce Setareh in 2 sentences.",
            }
        ]
    },
    config={"configurable": {"thread_id": "12345"}},
)

print(result)
