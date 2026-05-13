from __future__ import annotations

from pathlib import Path
from typing import Any

import requests

from ..config import (
    OPENROUTER_API_KEY,
    OPENROUTER_BASE_URL,
    OPENROUTER_STT_MODEL,
    STT_PROVIDER,
    WHISPER_MODEL_SIZE,
)
from ..state import VideoArrivalState
from .state_annotation import annotate_state

_WHISPER_MODEL: Any | None = None


def _transcribe_with_openrouter(audio_path: Path) -> str:
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is required when STT_PROVIDER=openrouter")

    url = f"{OPENROUTER_BASE_URL}/audio/transcriptions"
    headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}"}

    with audio_path.open("rb") as fp:
        response = requests.post(
            url,
            headers=headers,
            data={"model": OPENROUTER_STT_MODEL},
            files={"file": (audio_path.name, fp, "audio/wav")},
            timeout=180,
        )

    if response.status_code >= 400:
        raise RuntimeError(f"OpenRouter STT failed: {response.status_code} {response.text}")

    payload = response.json()
    return (payload.get("text") or "").strip()


def _transcribe_with_whisper(audio_path: Path) -> str:
    global _WHISPER_MODEL
    try:
        from faster_whisper import WhisperModel  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Whisper mode requires optional dependency 'faster-whisper'. "
            "Install Visual C++ Build Tools and then run: pip install faster-whisper"
        ) from exc

    if _WHISPER_MODEL is None:
        _WHISPER_MODEL = WhisperModel(WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")

    segments, _ = _WHISPER_MODEL.transcribe(str(audio_path), vad_filter=True)
    return " ".join(seg.text.strip() for seg in segments if seg.text).strip()


def transcriber_agent(state: VideoArrivalState) -> VideoArrivalState:
    audio_path = Path(state["audio_path"])

    if STT_PROVIDER == "openrouter":
        raw = _transcribe_with_openrouter(audio_path)
        stt_engine = "openrouter"
    else:
        try:
            raw = _transcribe_with_whisper(audio_path)
            stt_engine = "whisper"
        except RuntimeError:
            if OPENROUTER_API_KEY:
                raw = _transcribe_with_openrouter(audio_path)
                stt_engine = "openrouter_fallback"
            else:
                raise

    if not raw:
        raise RuntimeError("STT returned empty transcript")
    if len(raw) < 20:
        raise ValueError("Transcript too short -> probably failed")

    state["raw_transcript"] = raw
    state.setdefault("metadata", {})
    state["metadata"].update(
        {
            "stt_provider": stt_engine,
            "stt_model": (
                OPENROUTER_STT_MODEL if stt_engine.startswith("openrouter") else WHISPER_MODEL_SIZE
            ),
        }
    )
    annotate_state(
        state,
        agent_name="transcribe",
        accepted=["audio_path"],
        produced=["raw_transcript", "metadata"],
        note="Rejects very short transcripts for quality control",
    )
    return state
