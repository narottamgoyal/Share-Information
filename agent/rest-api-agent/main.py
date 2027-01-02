import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()

from tools import AGENT_TOOLS, allow_delete_var  # noqa: E402

app = FastAPI(title="REST API AI Agent")

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ---------------------------------------------------------------------------
# AI Agent Endpoint
# ---------------------------------------------------------------------------
class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    reply: str


SYSTEM_INSTRUCTION = (
    "You are a helpful AI assistant that interacts with REST APIs on behalf of the user. "
    "Use the available tools to fetch or modify data when requested, and summarize the results clearly. "
    "IMPORTANT: Before deleting any user, you MUST ask the human user for explicit confirmation "
    "(mentioning the user ID) and wait for their 'yes' or confirmation. Never set confirmed=True "
    "until the user has explicitly confirmed in a follow-up message."
)

CHAT_HISTORIES: dict[str, list[types.Content]] = {}


@app.get("/")
def serve_ui():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is not configured. Copy .env.example to .env and set your key.",
        )

    client = genai.Client(api_key=api_key)
    history = CHAT_HISTORIES.get(req.session_id, [])
    words = req.message.lower().strip(".,!? ").split()
    is_confirmation = (
        len(words) <= 3
        and bool(set(words) & {"yes", "y", "confirm", "confirmed", "ok", "okay", "sure", "proceed"})
        and "delete" not in words
        and "remove" not in words
    )
    token = allow_delete_var.set(is_confirmation)
    try:
        chat_session = client.chats.create(
            model="gemini-3.5-flash-lite",
            history=history,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=AGENT_TOOLS,
                temperature=0.2,
            ),
        )
        response = chat_session.send_message(req.message)
        CHAT_HISTORIES[req.session_id] = list(chat_session.get_history())
        return ChatResponse(reply=response.text or "Done.")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        allow_delete_var.reset(token)
