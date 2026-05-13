from __future__ import annotations

from typing import Any

from ..state import VideoArrivalState


def annotate_state(
    state: VideoArrivalState,
    *,
    agent_name: str,
    accepted: list[str],
    produced: list[str],
    note: str = "",
) -> None:
    state.setdefault("state_annotations", [])
    state["state_annotations"].append(
        {
            "agent": agent_name,
            "accepted": accepted,
            "produced": produced,
            "note": note,
        }
    )
