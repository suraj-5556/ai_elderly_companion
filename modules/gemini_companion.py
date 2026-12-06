import os
import sqlite3
from pathlib import Path

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain_core.messages import AIMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver

import config
from modules.models import Caregiver, EmergencyManager


def _extract_text(msg) -> str:
    txt = getattr(msg, "text", None)
    return (txt if isinstance(txt, str) and txt else str(msg.content)).strip()


class AICompanion:
    """Conversational companion using LangChain + LangGraph SqliteSaver + 80% Summarization."""

    def __init__(
        self,
        language: str = config.DEFAULT_LANGUAGE,
        db_path: Path = config.DB_PATH,
        model_name: str = config.GEMINI_MODEL,
        temperature: float = config.TEMPERATURE,
        max_output_tokens: int = config.MAX_OUTPUT_TOKENS,
    ):
        self.language = language
        self.model_name = model_name
        self.temperature = temperature
        self.emergencyManager = EmergencyManager()
        self.defaultCaregiver = Caregiver("cg_1", "Family Caregiver")

        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self.checkpointer = SqliteSaver(conn)
        self.checkpointer.setup()

        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.llm = (
            ChatGoogleGenerativeAI(
                model=self.model_name,
                google_api_key=api_key,
                temperature=self.temperature,
                max_output_tokens=max_output_tokens,
            )
            if api_key
            else None
        )
        self.agent = (
            create_agent(
                model=self.llm,
                tools=[],
                system_prompt=config.SYSTEM_PROMPT,
                middleware=[
                    SummarizationMiddleware(
                        model=self.llm,
                        trigger=("fraction", config.SUMMARIZE_TRIGGER_FRACTION),
                        keep=("fraction", config.SUMMARIZE_KEEP_FRACTION),
                    ),
                ],
                checkpointer=self.checkpointer,
            )
            if self.llm
            else None
        )

    def chat(self, message: str, session_id: str = "default", language: str | None = None) -> dict:
        if not self.agent:
            raise RuntimeError("GEMINI_API_KEY is not set.")

        lang = language or self.language
        clean_input = message.strip()
        is_emergency = self.emergencyManager.detectEmergency(clean_input)
        if is_emergency:
            alert = self.emergencyManager.generateAlert("distress_detected", clean_input)
            self.emergencyManager.notifyCaregiver(self.defaultCaregiver, alert)

        lang_hint = config.LANG_PROMPTS.get(lang, config.LANG_PROMPTS[config.DEFAULT_LANGUAGE])
        res = self.agent.invoke(
            {"messages": [{"role": "user", "content": f"[Language instruction: {lang_hint}]\n{clean_input}"}]},
            config={"configurable": {"thread_id": session_id}},
        )
        return {
            "reply": _extract_text(res["messages"][-1]),
            "language": lang,
            "emergency_alert": is_emergency,
        }

    def get_history(self, session_id: str) -> list[dict]:
        if not self.agent:
            return []
        state = self.agent.get_state({"configurable": {"thread_id": session_id}})
        msgs = state.values.get("messages", []) if state and state.values else []
        out = []
        for m in msgs:
            if isinstance(m, HumanMessage):
                txt = _extract_text(m)
                if txt.startswith("[Language instruction:") and "\n" in txt:
                    txt = txt.split("\n", 1)[1]
                out.append({"role": "human", "content": txt})
            elif isinstance(m, AIMessage):
                txt = _extract_text(m)
                if txt:
                    out.append({"role": "ai", "content": txt})
        return out

    def list_sessions(self) -> list[dict]:
        seen = []
        for item in self.checkpointer.list(None):
            tid = item.config.get("configurable", {}).get("thread_id")
            if tid and tid not in seen:
                seen.append(tid)
        sessions = []
        for tid in seen:
            msgs = self.get_history(tid)
            sessions.append({
                "session_id": tid,
                "message_count": len(msgs),
                "preview": msgs[-1]["content"][:80] if msgs else "",
            })
        return sessions

    def clear_history(self, session_id: str) -> None:
        self.checkpointer.delete_thread(session_id)
