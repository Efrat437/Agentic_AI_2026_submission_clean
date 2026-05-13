from __future__ import annotations

from ..state import VideoArrivalState
from .state_annotation import annotate_state


def answer_agent(state: VideoArrivalState) -> VideoArrivalState:
    text = state.get("refined_transcript") or state.get("raw_transcript", "")
    preview = text[:200].strip()
    state["answer"] = preview
    state.setdefault("metadata", {})
    state["metadata"].update({"answer_preview_length": len(preview)})
    annotate_state(
        state,
        agent_name="answer",
        accepted=["refined_transcript", "raw_transcript"],
        produced=["answer", "metadata.answer_preview_length"],
        note="Generates preview answer from final transcript",
    )
    return state
