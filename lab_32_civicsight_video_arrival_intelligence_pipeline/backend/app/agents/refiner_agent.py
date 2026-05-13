from __future__ import annotations

import re

import requests

from ..config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_CHAT_MODEL
from ..state import VideoArrivalState
from .state_annotation import annotate_state


def _clean_locally(raw: str) -> str:
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    compact = " ".join(lines)
    return " ".join(compact.split())


def _refine_with_openrouter(raw: str) -> str:
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is missing")

    url = f"{OPENROUTER_BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": OPENROUTER_CHAT_MODEL,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a transcript cleaning assistant. Keep all content and order, "
                    "fix grammar/noise, and never summarize or omit details."
                ),
            },
            {"role": "user", "content": raw},
        ],
    }

    response = requests.post(url, headers=headers, json=payload, timeout=180)
    if response.status_code >= 400:
        raise RuntimeError(f"OpenRouter refinement failed: {response.status_code} {response.text}")

    data = response.json()
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("OpenRouter refinement returned no choices")

    content = (choices[0].get("message") or {}).get("content", "")
    cleaned = content.strip()
    if not cleaned:
        raise RuntimeError("OpenRouter refinement returned empty text")
    return cleaned


def _extract_timestamps(text: str) -> list[str]:
    pattern = re.compile(r"\b(?:\d{1,2}:)?\d{1,2}:\d{2}\b")
    return sorted(set(pattern.findall(text)))


def _extract_key_entities(text: str, max_entities: int = 12) -> list[str]:
    candidates = re.findall(r"\b[A-Z][A-Za-z0-9_-]{2,}\b", text)
    unique: list[str] = []
    for item in candidates:
        if item not in unique:
            unique.append(item)
        if len(unique) >= max_entities:
            break
    return unique


def _bullet_summary(text: str, max_points: int = 6) -> list[str]:
    chunks = re.split(r"(?<=[.!?])\s+", text.strip())
    bullets: list[str] = []
    for chunk in chunks:
        cleaned = chunk.strip()
        if len(cleaned) < 18:
            continue
        bullets.append(cleaned)
        if len(bullets) >= max_points:
            break
    return bullets


def refiner_agent(state: VideoArrivalState) -> VideoArrivalState:
    raw = state.get("raw_transcript", "").strip()
    if not raw:
        raise RuntimeError("Raw transcript is empty")

    try:
        refined = _refine_with_openrouter(raw)
        refinement_mode = "openrouter"
    except Exception:
        # Requirement: if refinement fails, preserve raw transcript.
        refined = raw
        refinement_mode = "fallback_raw"

    state["refined_transcript"] = refined

    # Summary is optional and never blocks success.
    try:
        bullets = _bullet_summary(refined)
        entities = _extract_key_entities(refined)
        timestamps = _extract_timestamps(refined)
        summary_lines = ["- bullet points:"]
        summary_lines.extend([f"  - {line}" for line in bullets])
        summary_lines.append("- key entities:")
        summary_lines.extend([f"  - {entity}" for entity in entities])
        summary_lines.append("- timestamps:")
        summary_lines.extend([f"  - {t}" for t in timestamps])
        summary = "\n".join(summary_lines)
    except Exception:
        bullets = []
        entities = []
        timestamps = []
        summary = ""

    state["summary"] = summary
    state["key_entities"] = entities
    state["timestamps"] = timestamps
    state.setdefault("metadata", {})
    state["metadata"].update(
        {
            "refinement_mode": refinement_mode,
            "chat_model": OPENROUTER_CHAT_MODEL,
            "key_entities": entities,
            "timestamps": timestamps,
            "bullet_points_count": len(bullets),
        }
    )
    annotate_state(
        state,
        agent_name="clean",
        accepted=["raw_transcript"],
        produced=["refined_transcript", "summary", "metadata"],
        note="Produces bullet points, key entities, and timestamps",
    )
    return state
