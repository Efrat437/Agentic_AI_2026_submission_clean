from __future__ import annotations

from typing import Any, TypedDict


class VideoArrivalState(TypedDict):
    skill_name: str
    original_filename: str
    mime_type: str
    video_bytes: bytes

    video_sha256: str
    video_path: str
    audio_path: str

    raw_transcript: str
    refined_transcript: str
    summary: str
    key_entities: list[str]
    timestamps: list[str]

    transcript_file_path: str
    metadata_file_path: str

    chunks_stored: int
    answer: str
    skill_used: bool

    output: str
    metadata: dict[str, Any]
    state_annotations: list[dict[str, Any]]
