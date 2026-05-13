from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from ..config import TRANSCRIPTS_DIR
from ..state import VideoArrivalState
from .state_annotation import annotate_state


def writer_agent(state: VideoArrivalState) -> VideoArrivalState:
    sha = state.get("video_sha256", "unknown")
    transcript_name = f"{sha}.txt"
    metadata_name = f"{sha}.metadata.json"

    transcript_path = TRANSCRIPTS_DIR / transcript_name
    metadata_path = TRANSCRIPTS_DIR / metadata_name

    final_text = state.get("refined_transcript") or state.get("raw_transcript", "")
    transcript_path.write_text(final_text, encoding="utf-8")

    state.setdefault("metadata", {})
    state["metadata"].update(
        {
            "skill_name": state.get("skill_name", "video-arrival-pipeline"),
            "original_filename": state.get("original_filename", ""),
            "mime_type": state.get("mime_type", ""),
            "written_at_utc": datetime.now(timezone.utc).isoformat(),
            "transcript_file_path": str(transcript_path),
        }
    )

    metadata_path.write_text(json.dumps(state["metadata"], indent=2), encoding="utf-8")

    state["transcript_file_path"] = str(transcript_path)
    state["metadata_file_path"] = str(metadata_path)
    state["output"] = final_text
    annotate_state(
        state,
        agent_name="save",
        accepted=["refined_transcript", "raw_transcript", "metadata"],
        produced=["transcript_file_path", "metadata_file_path", "output"],
        note="Writes transcript .txt and metadata .json",
    )
    return state
