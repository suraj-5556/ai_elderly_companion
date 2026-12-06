# AI Elderly Care Companion

FastAPI web app using Jinja2 `templates/`, LangChain (`create_agent` + `ChatGoogleGenerativeAI`), LangGraph's built-in `SqliteSaver` short-term memory, `SummarizationMiddleware` (auto-summarizes at 80% of the context window), and Sarvam AI WebSocket voice streaming, with domain classes aligned to `diagrams/s24_class_diagram.puml`.

## Structure
- `config.py` — Central settings for default language, Gemini model, `TEMPERATURE`, max output tokens, summarization thresholds, and Sarvam voice settings
- `app.py` — FastAPI server (`/`, `/history`, `/api/health`, `/api/chat`, `/api/history`, `/api/tts/stream`)
- `templates/index.html` — Responsive chat UI with progressive MP3 audio streaming
- `templates/history.html` — Short-term memory viewer and chat switcher (`/history`)
- `modules/models.py` — `Caregiver` and `EmergencyManager` classes matching the Class Diagram
- `modules/gemini_companion.py` — `AICompanion` (`create_agent` + `SummarizationMiddleware` + `SqliteSaver`)
- `modules/sarvam_voice.py` — `SarvamVoiceStreamer` using `AsyncSarvamAI` WebSocket TTS streaming
- `diagrams/` — Architecture, DFD, ER, UML, and workflow diagrams

## Setup & Run (Standalone Repo)

1. **Create and activate a virtual environment** inside the project folder:

   **Windows (PowerShell):**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment keys:**
   Copy `.env.example` to `.env` and add your keys (`GEMINI_API_KEY` and `SARVAM_API_KEY`):

   **Windows (PowerShell):**
   ```powershell
   Copy-Item .env.example .env
   ```

   **macOS / Linux:**
   ```bash
   cp .env.example .env
   ```

   > Edit `config.py` if you want to change `DEFAULT_LANGUAGE`, `TEMPERATURE`, `GEMINI_MODEL`, `SARVAM_TTS_MODEL`, or `SARVAM_SPEAKER`.

4. **Start the FastAPI app:**
   ```bash
   uvicorn app:app --env-file .env --host 127.0.0.1 --port 8080
   ```

5. **Open in browser:**
   - **Chat UI**: http://127.0.0.1:8080
   - **Short-Term Memory & Switch Chats**: http://127.0.0.1:8080/history
   - **FastAPI Swagger Docs**: http://127.0.0.1:8080/docs
   - **Health Check**: http://127.0.0.1:8080/api/health
