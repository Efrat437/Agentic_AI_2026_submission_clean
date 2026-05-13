from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ..config import VECTOR_STORE_DIR
from ..state import VideoArrivalState
from .state_annotation import annotate_state


def _chunk_text(text: str, chunk_size: int = 500, overlap: int = 60) -> list[str]:
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def _deterministic_embedding(chunk: str, dims: int = 16) -> list[float]:
    digest = hashlib.sha256(chunk.encode("utf-8")).digest()
    values = []
    for i in range(dims):
        values.append(round(digest[i] / 255.0, 6))
    return values


def index_agent(state: VideoArrivalState) -> VideoArrivalState:
    text = state.get("refined_transcript") or state.get("raw_transcript", "")
    chunks = _chunk_text(text)

    store_path = VECTOR_STORE_DIR / "chunks.jsonl"
    with store_path.open("a", encoding="utf-8") as fp:
        for idx, chunk in enumerate(chunks):
            row = {
                "video_sha256": state.get("video_sha256", ""),
                "chunk_id": idx,
                "chunk": chunk,
                "embedding": _deterministic_embedding(chunk),
                "transcript_file_path": state.get("transcript_file_path", ""),
            }
            fp.write(json.dumps(row, ensure_ascii=True) + "\n")

    state["chunks_stored"] = len(chunks)
    state.setdefault("metadata", {})
    state["metadata"].update(
        {
            "chunks_stored": len(chunks),
            "vector_store_path": str(store_path),
        }
    )
    annotate_state(
        state,
        agent_name="chunk_embed_store",
        accepted=["refined_transcript", "transcript_file_path"],
        produced=["chunks_stored", "metadata.vector_store_path"],
        note="Chunked transcript and stored deterministic embeddings",
    )
    return state
