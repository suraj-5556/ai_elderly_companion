import base64
import os
from typing import AsyncIterator

from sarvamai import AsyncSarvamAI, AudioOutput, ErrorResponse, EventResponse

import config


class SarvamVoiceStreamer:
    """Streams TTS audio chunks from Sarvam AI WebSocket API."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = config.SARVAM_TTS_MODEL,
        speaker: str = config.SARVAM_SPEAKER,
    ):
        self.api_key = api_key or os.environ.get("SARVAM_API_KEY")
        self.model = model
        self.speaker = speaker

    async def stream_audio(
        self,
        text: str,
        language_code: str = config.DEFAULT_LANGUAGE,
    ) -> AsyncIterator[bytes]:
        key = self.api_key or os.environ.get("SARVAM_API_KEY")
        if not key:
            raise RuntimeError("SARVAM_API_KEY is not set.")

        client = AsyncSarvamAI(api_subscription_key=key)
        async with client.text_to_speech_streaming.connect(
            model=self.model,
            send_completion_event="true",
        ) as ws:
            await ws.configure(
                target_language_code=language_code,
                speaker=self.speaker,
                output_audio_codec="mp3",
                min_buffer_size=30,
            )
            await ws.convert(text[:2400])
            await ws.flush()

            async for msg in ws:
                if isinstance(msg, AudioOutput) and getattr(msg.data, "audio", None):
                    yield base64.b64decode(msg.data.audio)
                elif isinstance(msg, EventResponse) and getattr(msg.data, "event_type", None) == "final":
                    break
                elif isinstance(msg, ErrorResponse):
                    detail = getattr(msg.data, "message", None) or str(msg)
                    raise RuntimeError(f"Sarvam TTS error: {detail}")
