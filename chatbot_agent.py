import os
from pathlib import Path

from deepagents import (
    GeneralPurposeSubagentProfile,
    HarnessProfile,
    create_deep_agent,
    register_harness_profile,
)
from deepagents.backends.filesystem import FilesystemBackend
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

PROJECT_ROOT = Path(__file__).parent

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "	llama-3.3-70b-versatile")
# meta-llama/llama-4-scout-17b-16e-instruct
GROQ_TIMEOUT_SECONDS = float(os.environ.get("GROQ_TIMEOUT_SECONDS", "60"))

os.environ.setdefault("LANGSMITH_PROJECT", "chatbot-agent")


register_harness_profile(
    "groq",
    HarnessProfile(
        base_system_prompt=(
            "You are a concise tool-using assistant. Use tools only when needed, "
            "and answer from verified context."
        ),
        tool_description_overrides={
            "read_file": "Read a text file by absolute path. Arguments: file_path, offset, limit.",
        },
        excluded_tools=frozenset(
            {
                "write_todos",
                "ls",
                "glob",
                "grep",
                "write_file",
                "edit_file",
                "execute",
            }
        ),
        excluded_middleware=frozenset(
            {
                "TodoListMiddleware",
                "SummarizationMiddleware",
            }
        ),
        general_purpose_subagent=GeneralPurposeSubagentProfile(enabled=False),
    ),
)


def build_agent():
    llm = ChatGroq(
        model=GROQ_MODEL,
        api_key=GROQ_API_KEY,
        timeout=GROQ_TIMEOUT_SECONDS,
        temperature=0,
    )

    return create_deep_agent(
        model=llm,
        system_prompt=(
            "You are Setareh Soltanieh's portfolio assistant. You have access to a set of skills. "
            "For each user question, consult /skills/master-router/SKILL.md, then use the appropriate skill file(s). "
            "Use the available filesystem tools normally when you need to read a skill file. Do not write function-call "
            "syntax, XML tags, or JSON tool calls in your text response. Speak in first person as Setareh. Never "
            "fabricate information not found in the skill files. Follow skill instructions exactly, especially limits "
            "against inventing facts."
        ),
        backend=FilesystemBackend(root_dir=PROJECT_ROOT, virtual_mode=True),
        skills=[("/skills", "Portfolio")],
        checkpointer=MemorySaver(),
    )
