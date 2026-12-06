import os

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

import config
from modules.gemini_companion import AICompanion
from modules.sarvam_voice import SarvamVoiceStreamer

app = FastAPI(title="AI Elderly Care Companion")
templates = Jinja2Templates(directory=str(config.BASE_DIR / "templates"))

companion = AICompanion()
voice_streamer = SarvamVoiceStreamer()


class ChatBody(BaseModel):
    message: str
    session_id: str = "default_session"
    language: str = config.DEFAULT_LANGUAGE


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"default_language": config.DEFAULT_LANGUAGE},
    )


@app.get("/history", response_class=HTMLResponse)
def history_page(request: Request):
    return templates.TemplateResponse(request=request, name="history.html")


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "gemini_ready": bool(companion.agent),
        "sarvam_ready": bool(voice_streamer.api_key or os.environ.get("SARVAM_API_KEY")),
    }


@app.post("/api/chat")
def chat(body: ChatBody):
    try:
        return companion.chat(
            message=body.message,
            session_id=body.session_id,
            language=body.language,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/history")
def list_histories():
    return {"sessions": companion.list_sessions()}


@app.get("/api/history/{session_id}")
def get_history(session_id: str):
    return {"session_id": session_id, "messages": companion.get_history(session_id)}


@app.delete("/api/history/{session_id}")
def clear_history(session_id: str):
    companion.clear_history(session_id)
    return {"cleared": True, "session_id": session_id}


@app.get("/api/tts/stream")
async def stream_voice(
    text: str = Query(..., min_length=1),
    language: str = Query(config.DEFAULT_LANGUAGE),
):
    if not (voice_streamer.api_key or os.environ.get("SARVAM_API_KEY")):
        raise HTTPException(status_code=400, detail="SARVAM_API_KEY is not configured.")
    return StreamingResponse(
        voice_streamer.stream_audio(text, language_code=language),
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=config.HOST, port=config.PORT)
