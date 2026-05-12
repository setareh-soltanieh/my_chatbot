# Chatbot

A small FastAPI chatbot UI backed by a single LangGraph agent using LangChain's Ollama chat model.

## Setup

Create a `.env` file with your Ollama API key:

```env
OLLAMA_API_KEY=your_api_key_here
OLLAMA_MODEL=gemma3:12b
OLLAMA_BASE_URL=https://ollama.com
```

`OLLAMA_MODEL` is optional. This project defaults to `gemma3:12b` because that model was available from `/api/tags` for this account, while plain `gemma3` returned `model 'gemma3' not found`.

`OLLAMA_BASE_URL` can point at Ollama Cloud (`https://ollama.com`) or a local Ollama server (`http://localhost:11434`). If your existing `.env` still uses `https://ollama.com/api`, the app normalizes it for LangChain.

To see which models your key can use:

```powershell
$headers = @{ Authorization = "Bearer $env:OLLAMA_API_KEY" }
Invoke-RestMethod https://ollama.com/api/tags -Headers $headers
```

## Agent shape

The `/chat` endpoint now sends the UI conversation into a compiled LangGraph:

```text
START -> agent -> END
```

The `agent` node is a LangChain `ChatOllama` model call. This keeps the behavior close to the original single LLM call while giving you a LangGraph place to add tools, memory, routing, or extra nodes later.

## LangSmith tracing

LangGraph and LangChain automatically send traces to LangSmith when tracing is enabled. Add these values to `.env`:

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=chatbot-agent
```

Each `/chat` request is logged with the run name `chatbot-agent`, tags for `chatbot`, `langgraph`, and `ollama`, and metadata for the Ollama model, host, and message count. The browser also sends a `thread_id` so one page session appears as one conversation thread in LangSmith.

## Run

```powershell
.\.venv\Scripts\fastapi.exe dev main.py
```

Then open:

```text
http://127.0.0.1:8000
```

If the FastAPI CLI help output crashes on Windows with a Unicode encoding error, run the app directly with Uvicorn instead:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```
