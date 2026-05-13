# Skill: video-arrival-pipeline

## Description
Handles video upload, extracts high-quality audio using FFmpeg (with VideoFileClip path), transcribes speech, refines transcript without summarization, stores transcript and metadata, then indexes chunks.

## Input
- video_file (binary, required)
- mime_type (string, required)

## State Annotation Contract
Each agent accepts a typed state object and appends a state annotation describing:
- accepted keys
- produced keys
- optional note

This creates explicit input/output traceability across all graph steps.

## Output
- transcript (string)
- refined_transcript (string)
- summary (string)
- transcript_file_path (string)
- metadata_file_path (string)

## Dependencies
- FFmpeg installed and available in PATH
- Whisper model or OpenRouter STT access

## Steps
1. Validate video file and MIME type
2. Save video in uploads/
3. Extract audio to audio/ with normalization (`-ac 1 -ar 16000`)
4. Transcribe audio
5. Clean transcript (no summarization)
6. Save transcript and metadata in transcripts/
7. Chunk/embed/store to vector_store/chunks.jsonl
8. Return structured JSON

## Performance-Oriented Code Pattern
```python
def transcribe_guard(raw: str) -> str:
	if not raw:
		raise RuntimeError("STT returned empty transcript")
	if len(raw) < 20:
		raise ValueError("Transcript too short -> probably failed")
	return raw

def audio_normalization_ffmpeg(input_path: str, output_wav: str) -> None:
	# Mono + 16kHz improves speech-to-text stability.
	# ffmpeg -i input.mp4 -vn -ac 1 -ar 16000 -f wav output.wav
	...
```

## Enriched Output
In addition to transcript fields, the refinement stage produces:
- bullet points
- key entities
- timestamps

## Fallbacks
- If cleaning fails, raw transcript is used
- If summary fails, summary is empty string
