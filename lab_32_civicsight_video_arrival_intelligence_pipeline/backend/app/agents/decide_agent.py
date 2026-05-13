from __future__ import annotations

from ..state import VideoArrivalState
from .state_annotation import annotate_state


def decide_agent(state: VideoArrivalState) -> VideoArrivalState:
    state["skill_used"] = True
    state.setdefault("metadata", {})
    state["metadata"].update(
        {
            "pipeline_route": [
                "decide",
                "extract_audio",
                "transcribe",
                "clean",
                "save",
                "chunk_embed_store",
                "answer",
            ]
        }
    )
    annotate_state(
        state,
        agent_name="decide",
        accepted=["original_filename", "mime_type", "video_bytes"],
        produced=["skill_used", "metadata.pipeline_route"],
        note="State route selected for video-arrival pipeline",
    )
    return state
