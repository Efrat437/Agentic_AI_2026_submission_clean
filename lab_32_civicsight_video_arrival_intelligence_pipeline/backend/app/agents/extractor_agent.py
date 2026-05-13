from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
from pathlib import Path

from moviepy.editor import VideoFileClip

from ..config import AUDIO_DIR, UPLOADS_DIR
from ..state import VideoArrivalState
from .state_annotation import annotate_state


def _resolve_ffmpeg() -> str:
    env_path = os.getenv("FFMPEG_BIN", "").strip()
    if env_path and Path(env_path).exists():
        return env_path

    direct = shutil.which("ffmpeg")
    if direct:
        return direct

    local_app_data = os.getenv("LOCALAPPDATA", "")
    if local_app_data:
        winget_candidate = (
            Path(local_app_data)
            / "Microsoft"
            / "WinGet"
            / "Packages"
            / "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
            / "ffmpeg-8.1.1-full_build"
            / "bin"
            / "ffmpeg.exe"
        )
        if winget_candidate.exists():
            return str(winget_candidate)

    raise RuntimeError(
        "ffmpeg is not installed or not available in PATH. "
        "Set FFMPEG_BIN to your ffmpeg executable path."
    )


def extractor_agent(state: VideoArrivalState) -> VideoArrivalState:
    ffmpeg_bin = _resolve_ffmpeg()
    os.environ["IMAGEIO_FFMPEG_EXE"] = ffmpeg_bin

    video_bytes = state["video_bytes"]
    sha = hashlib.sha256(video_bytes).hexdigest()
    suffix = Path(state["original_filename"]).suffix or ".mp4"

    video_path = UPLOADS_DIR / f"{sha}{suffix}"
    wav_path = AUDIO_DIR / f"{sha}.wav"
    m4a_path = AUDIO_DIR / f"{sha}.m4a"

    if not video_path.exists():
        video_path.write_bytes(video_bytes)

    # Primary extraction path uses VideoFileClip, as requested.
    try:
        clip = VideoFileClip(str(video_path))
        clip.audio.write_audiofile(
            str(wav_path),
            codec="pcm_s16le",
            fps=16000,
            ffmpeg_params=["-ac", "1"],
            logger=None,
        )
        clip.close()
    except Exception:
        # Fallback path: extract stream quickly, then normalize for STT robustness.
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(video_path),
                "-vn",
                "-acodec",
                "copy",
                str(m4a_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(m4a_path),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-f",
                "wav",
                str(wav_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    state["video_sha256"] = sha
    state["video_path"] = str(video_path)
    state["audio_path"] = str(wav_path)
    state.setdefault("metadata", {})
    state["metadata"].update(
        {
            "video_sha256": sha,
            "video_size_bytes": len(video_bytes),
            "video_path": str(video_path),
            "audio_path": str(wav_path),
            "audio_extractor": "moviepy.VideoFileClip+ffmpeg-fallback",
            "ffmpeg_bin": ffmpeg_bin,
        }
    )
    annotate_state(
        state,
        agent_name="extract_audio",
        accepted=["original_filename", "video_bytes", "mime_type"],
        produced=["video_sha256", "video_path", "audio_path", "metadata"],
        note="Audio normalized to mono 16kHz for STT reliability",
    )
    return state
