# REST API AI Agent

A FastAPI + Google Gemini (`google-genai`) AI agent that translates natural-language requests into REST API calls and presents a simple web chat UI.

## Setup

1. Create and activate a virtual environment (optional, recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Configure environment variables:
   ```powershell
   Copy-Item .env.example .env
   ```
   Edit `.env` and set `GEMINI_API_KEY`.

4. Run the server:
   ```powershell
   uvicorn main:app --reload
   ```
   Open http://127.0.0.1:8000 in your browser.

## Adding Your Own REST APIs

1. Open `tools.py`.
2. Add a Python function with clear type hints and a docstring describing what the API does and its parameters.
3. Add the function to `AGENT_TOOLS`.
4. Update `API_BASE_URL` (and `API_AUTH_TOKEN` if needed) in `.env`.
