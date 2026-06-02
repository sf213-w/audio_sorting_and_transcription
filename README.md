# 🎙️ WAV Transcriber

A local, privacy-friendly audio transcription tool powered by [OpenAI Whisper](https://github.com/openai/whisper). Transcribe a single WAV file or an entire folder in one command — no API keys, no internet required after setup.

---

## Requirements

- Python 3.8+
- [ffmpeg](https://www.gyan.dev/ffmpeg/builds/) (must be on your PATH)

---

## Setup

**1. Create and activate a virtual environment (Windows):**
```bash
python -m venv venv
venv\Scripts\activate
```

**2. Install dependencies:**
```bash
pip install openai-whisper
```

**3. Install ffmpeg:**

Download the pre-built Windows binary from https://www.gyan.dev/ffmpeg/builds/ (`ffmpeg-release-essentials.zip`), extract it, and add the `bin\` subfolder to your system PATH.

Verify it works:
```bash
ffmpeg -version
```

---

## Usage

### Transcribe a single file
```bash
python transcribe.py audio.wav
```

Save the output to a file:
```bash
python transcribe.py audio.wav --output transcript.txt
```

### Transcribe an entire folder
```bash
python transcribe.py ".\MY AUDIO FOLDER"
```

Each WAV file gets a matching `.txt` file saved alongside it. Files that already have a transcript are skipped automatically.

Save all transcripts to a separate output folder:
```bash
python transcribe.py ".\MY AUDIO FOLDER" --outdir ".\transcripts"
```

---

## Options

| Flag | Description | Default |
|------|-------------|---------|
| `--model` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large` | `base` |
| `--output` | Output `.txt` path (single-file mode only) | stdout |
| `--outdir` | Output folder for batch mode | Same folder as each WAV |
| `--language` | Language code e.g. `en`, `es`, `fr` | Auto-detected |
| `--no-skip` | Re-transcribe files even if a `.txt` already exists | Off |

---

## Choosing a Model

| Model | Speed | Accuracy | Notes |
|-------|-------|----------|-------|
| `tiny` | Fastest | Good | Best for quick drafts |
| `base` | Fast | Better | Good default |
| `small` | Moderate | Very good | Recommended for most use |
| `medium` | Slow | Excellent | Use for important recordings |
| `large` | Slowest | Best | Maximum accuracy |

The model is downloaded automatically on first use and cached locally.

---

## Notes

- **FP16 warning** — if you see `FP16 is not supported on CPU; using FP32 instead`, this is harmless. It just means you're running on CPU (no GPU), which is slower but works fine.
- **First run** — the chosen model downloads once (~74 MB for `tiny`, ~139 MB for `base`, up to ~2.9 GB for `large`).
- **Supported input** — `.wav` and `.WAV` files. For other formats (MP3, M4A, etc.), convert to WAV first using ffmpeg:
  ```bash
  ffmpeg -i input.mp3 output.wav
  ```
