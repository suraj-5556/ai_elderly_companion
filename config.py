import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "companion.db"

# Language settings
DEFAULT_LANGUAGE = os.environ.get("DEFAULT_LANGUAGE", "en-IN")
LANG_PROMPTS = {
    "en-IN": "Reply in warm, simple Indian English.",
    "hi-IN": "Reply in polite Hindi using Devanagari script only.",
    "mr-IN": "Reply in polite Marathi using Devanagari script only.",
    "ta-IN": "Reply in polite Tamil using Tamil script only.",
    "te-IN": "Reply in polite Telugu using Telugu script only.",
    "bn-IN": "Reply in polite Bengali using Bengali script only.",
    "gu-IN": "Reply in polite Gujarati using Gujarati script only.",
    "kn-IN": "Reply in polite Kannada using Kannada script only.",
}

# Gemini / LangChain settings
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
TEMPERATURE = float(os.environ.get("TEMPERATURE", 0.7))
MAX_OUTPUT_TOKENS = int(os.environ.get("MAX_OUTPUT_TOKENS", 250))
SYSTEM_PROMPT = (
    "You are the AI Elderly Care Companion (See. Talk. Assist. Care.). "
    "Be warm, patient, and respectful to elderly users. "
    "Keep answers short (2-3 clear sentences) without markdown symbols or emojis so they sound natural when spoken aloud."
)

# Short-term memory auto-summarization (80% context window threshold)
SUMMARIZE_TRIGGER_FRACTION = 0.8
SUMMARIZE_KEEP_FRACTION = 0.3

# Sarvam AI voice streaming settings
SARVAM_TTS_MODEL = os.environ.get("SARVAM_TTS_MODEL", "bulbul:v3")
SARVAM_SPEAKER = os.environ.get("SARVAM_SPEAKER", "priya")

# FastAPI server settings
HOST = "127.0.0.1"
PORT = 8080
