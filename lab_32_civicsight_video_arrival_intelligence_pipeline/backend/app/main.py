from __future__ import annotations

from pathlib import Path
import warnings

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from langchain_core._api.deprecation import LangChainPendingDeprecationWarning

# LangGraph 0.2.x imports a serializer that currently constructs Reviver() with
# implicit defaults, which emits this pending deprecation warning at import time.
warnings.filterwarnings(
    "ignore",
    message=r"The default value of `allowed_objects` will change in a future version\..*",
    category=LangChainPendingDeprecationWarning,
)

from .config import ALLOWED_VIDEO_PREFIX, MAX_UPLOAD_MB
from .orchestrator import VideoArrivalOrchestrator
from .state import VideoArrivalState

app = FastAPI(title="CivicSight Video Arrival Intelligence Pipeline")
orchestrator = VideoArrivalOrchestrator()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _validate_upload(filename: str, content_type: str, content: bytes) -> None:
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    if not content_type or not content_type.startswith(ALLOWED_VIDEO_PREFIX):
        raise HTTPException(status_code=400, detail="Invalid MIME type. Expected video/*")

    size_mb = len(content) / (1024 * 1024)
    if size_mb > MAX_UPLOAD_MB:
        raise HTTPException(status_code=400, detail=f"File too large. Max {MAX_UPLOAD_MB}MB")

    suffix = Path(filename).suffix.lower()
    if suffix not in {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}:
        raise HTTPException(status_code=400, detail="Unsupported video file extension")


def _initial_state(filename: str, mime_type: str, video_bytes: bytes) -> VideoArrivalState:
    return {
        "skill_name": "video-arrival-pipeline",
        "original_filename": filename,
        "mime_type": mime_type,
        "video_bytes": video_bytes,
        "video_sha256": "",
        "video_path": "",
        "audio_path": "",
        "raw_transcript": "",
        "refined_transcript": "",
        "summary": "",
        "key_entities": [],
        "timestamps": [],
        "transcript_file_path": "",
        "metadata_file_path": "",
        "chunks_stored": 0,
        "answer": "",
        "skill_used": False,
        "output": "",
        "metadata": {},
        "state_annotations": [],
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/video-arrival")
async def upload_video_arrival(
    video_file: UploadFile = File(...),
    mime_type: str = Form(default=""),
):
    content = await video_file.read()
    inferred_mime = mime_type or (video_file.content_type or "")
    _validate_upload(video_file.filename or "upload.mp4", inferred_mime, content)

    state = _initial_state(video_file.filename or "upload.mp4", inferred_mime, content)

    try:
        result = orchestrator.run(state)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "skill_name": result.get("skill_name", "video-arrival-pipeline"),
        "skill_used": result.get("skill_used", False),
        "OUTPUT": result.get("output", ""),
        "transcript": result.get("raw_transcript", ""),
        "refined_transcript": result.get("refined_transcript", ""),
        "summary": result.get("summary", ""),
        "key_entities": result.get("key_entities", []),
        "timestamps": result.get("timestamps", []),
        "answer": result.get("answer", ""),
        "transcript_file_path": result.get("transcript_file_path", ""),
        "metadata_file_path": result.get("metadata_file_path", ""),
        "metadata": result.get("metadata", {}),
        "state_annotations": result.get("state_annotations", []),
    }
