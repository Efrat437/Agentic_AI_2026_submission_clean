from __future__ import annotations

import argparse
from pathlib import Path

from app.main import _initial_state, orchestrator


def main() -> None:
    parser = argparse.ArgumentParser(description="Run video-arrival-pipeline on a local file")
    parser.add_argument("video_path", type=str, help="Path to local video file")
    parser.add_argument("--mime", type=str, default="video/mp4", help="MIME type")
    args = parser.parse_args()

    video_path = Path(args.video_path)
    if not video_path.exists():
        raise FileNotFoundError(f"File not found: {video_path}")

    data = video_path.read_bytes()
    state = _initial_state(video_path.name, args.mime, data)
    result = orchestrator.run(state)

    print("\n=== LOCAL TEST RESULT ===")
    print(f"skill_used: {result.get('skill_used')}")
    print(f"transcript_file_path: {result.get('transcript_file_path')}")
    print(f"metadata_file_path: {result.get('metadata_file_path')}")
    print(f"output_preview: {(result.get('output') or '')[:200]}")


if __name__ == "__main__":
    main()
