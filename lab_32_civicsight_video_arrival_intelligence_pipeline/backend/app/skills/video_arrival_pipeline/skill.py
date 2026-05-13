from __future__ import annotations

from ...graph.pipeline import build_video_arrival_graph
from ...state import VideoArrivalState


class VideoArrivalPipelineSkill:
    name = "video-arrival-pipeline"

    def __init__(self) -> None:
        self._graph = build_video_arrival_graph()

    def run(self, state: VideoArrivalState) -> VideoArrivalState:
        return self._graph.invoke(state)
