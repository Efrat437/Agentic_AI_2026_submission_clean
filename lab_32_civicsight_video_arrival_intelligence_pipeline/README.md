# Lab 32 - CivicSight Video Arrival Intelligence Pipeline

This lab implements a robust LangGraph skill pipeline for video upload, audio extraction, transcription, refinement, indexing, and answer generation.

## Implemented Flow

Upload
-> LangGraph
-> decide
-> extract audio
-> transcribe
-> clean
-> save
-> chunk/embed/store
-> answer

The skill name is `video-arrival-pipeline` and it is invoked by an orchestrator, so the API is not bypassing the skill.

## State Annotation

The graph uses explicit state annotation tracking where each agent:
- accepts a typed subset of state
- produces new typed fields
- appends a state annotation record to `state_annotations`

This gives a transparent input/output chain per step for debugging and evaluation.

## Project Structure

```text
lab_32_civicsight_video_arrival_intelligence_pipeline/
  backend/
    app/
      agents/
      graph/
      skills/video_arrival_pipeline/
      config.py
      orchestrator.py
      main.py
    scripts/run_local_file_test.py
    uploads/
    audio/
    transcripts/
    vector_store/
    requirements.txt
    .env.example
  client/
    index.html
    package.json
    src/
```

## Requirements

- Python 3.10+
- FFmpeg installed and available in PATH
- Optional OpenRouter API key for transcript cleaning or OpenRouter STT
- Optional local Whisper mode: install `faster-whisper` manually (can require Visual C++ Build Tools on Windows)

## Backend Setup

```powershell
cd lab_32_civicsight_video_arrival_intelligence_pipeline/backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Optional robust local-STT setup (recommended on Windows):

```powershell
cd lab_32_civicsight_video_arrival_intelligence_pipeline/backend
py -3.12 -m venv .venv312
.\.venv312\Scripts\activate
pip install -r requirements.txt
pip install faster-whisper
```

If your shell cannot find ffmpeg yet, set in `.env`:

```text
FFMPEG_BIN=C:\Users\ADMIN\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-full_build\bin\ffmpeg.exe
```

## Client Setup

Client is a separate React app under `lab_32_civicsight_video_arrival_intelligence_pipeline/client` so frontend and backend are decoupled and can evolve independently.

Why this location is efficient:

- Clear separation of concerns (UI vs orchestration backend)
- Independent deployability (static frontend + API backend)
- Easier testing, versioning, and team ownership boundaries

Run the client:

```powershell
cd lab_32_civicsight_video_arrival_intelligence_pipeline/client
npm install
npm run dev
```

Then open the local Vite URL (usually `http://localhost:5173`).

## API Endpoint

- `POST /api/video-arrival`
- form-data fields:
  - `video_file` (required)
  - `mime_type` (optional; inferred from upload when absent)

### Response Keys

- `OUTPUT`
- `transcript_file_path`
- `skill_used` (validation that skill was executed)
- `metadata` (includes pipeline route and storage details)
- `summary`, `answer`, and transcript variants

## Local File Test

Run the pipeline without HTTP:

```powershell
cd lab_32_civicsight_video_arrival_intelligence_pipeline/backend
python scripts/run_local_file_test.py C:\path\to\video.mp4 --mime video/mp4
```

This verifies:

- skill invocation path
- transcript `.txt` write
- metadata output

## Notes About Robustness

- MIME and non-empty file validation is enforced.
- Deterministic filename uses SHA-256 of video bytes.
- Extractor uses `VideoFileClip` first, then FFmpeg fallback with mono + 16kHz normalization (`-ac 1 -ar 16000`).
- Transcript quality guard rejects very short text (`len(raw) < 20`).
- Refinement fallback uses raw transcript if chat cleanup fails.
- Summary fallback returns empty string if summary creation fails.
- Refiner adds bullet points, key entities, and timestamps.
- If Whisper package is unavailable, STT automatically falls back to OpenRouter when API key exists.
- Transcript and metadata are persisted per upload.

## Where To Extend Efficiently

- Add retrieval QA logic in `app/agents/answer_agent.py`.
- Swap deterministic embeddings with a real embedding model in `app/agents/index_agent.py`.
- Add richer prompts in `app/agents/refiner_agent.py`.
- Add durable vector DB integration by replacing JSONL in `vector_store/`.
