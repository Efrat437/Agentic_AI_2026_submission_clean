from __future__ import annotations

from .skills.video_arrival_pipeline.skill import VideoArrivalPipelineSkill
from .state import VideoArrivalState


class VideoArrivalOrchestrator:
    def __init__(self) -> None:
        self.skill = VideoArrivalPipelineSkill()

    def run(self, state: VideoArrivalState) -> VideoArrivalState:
        state["skill_name"] = self.skill.name
        return self.skill.run(state)
