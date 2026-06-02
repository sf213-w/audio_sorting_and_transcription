#!/usr/bin/env python3
"""
Audio Transcription Script
Transcribes a WAV file or entire directory of WAV files using OpenAI's Whisper model.

Usage:
    # Single file
    python transcribe.py audio.wav

    # Entire directory (saves a .txt next to each .wav)
    python transcribe.py ".\MY AUDIO FOLDER"

Options:
    --model     Whisper model size: tiny, base, small, medium, large (default: base)
    --output    Output file path for single-file mode (prints to stdout if omitted)
    --language  Language code, e.g. 'en', 'es', 'fr' (optional; auto-detects if omitted)
    --outdir    Output directory for batch mode (default: same folder as each WAV)
    --skip      Skip files that already have a .txt transcript (default: True)
"""

import argparse
import sys
import os
from pathlib import Path


def load_model(model_name: str):
    try:
        import whisper
    except ImportError:
        import subprocess
        print("Installing Whisper (one-time setup)…")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "openai-whisper", "-q"])
        import whisper

    print(f"Loading Whisper '{model_name}' model…")
    return whisper.load_model(model_name)


def transcribe_file(model, audio_path: str, language: str = None) -> str:
    """Transcribe a single audio file and return the text."""
    options = {}
    if language:
        options["language"] = language
    result = model.transcribe(audio_path, **options)
    return result["text"].strip()


def batch_transcribe(directory: str, model_name: str, language: str, outdir: str, skip_existing: bool):
    """Transcribe all WAV files in a directory."""
    wav_files = list(Path(directory).rglob("*.wav")) + list(Path(directory).rglob("*.WAV"))

    if not wav_files:
        print(f"No WAV files found in: {directory}")
        sys.exit(1)

    print(f"Found {len(wav_files)} WAV file(s).\n")
    model = load_model(model_name)

    succeeded, skipped, failed = 0, 0, 0

    for i, wav_path in enumerate(wav_files, 1):
        # Determine output path
        if outdir:
            out_path = Path(outdir) / (wav_path.stem + ".txt")
            out_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            out_path = wav_path.with_suffix(".txt")

        if skip_existing and out_path.exists():
            print(f"[{i}/{len(wav_files)}] Skipping (already transcribed): {wav_path.name}")
            skipped += 1
            continue

        print(f"[{i}/{len(wav_files)}] Transcribing: {wav_path.name}")
        try:
            text = transcribe_file(model, str(wav_path), language)
            out_path.write_text(text, encoding="utf-8")
            print(f"             Saved: {out_path}\n")
            succeeded += 1
        except Exception as e:
            print(f"             ERROR: {e}\n")
            failed += 1

    print("─" * 50)
    print(f"Done. {succeeded} transcribed, {skipped} skipped, {failed} failed.")


def main():
    parser = argparse.ArgumentParser(
        description="Transcribe WAV file(s) using OpenAI Whisper."
    )
    parser.add_argument("input", help="Path to a .wav file or a directory of .wav files.")
    parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: base).",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="[Single file] Path to save the transcription (prints to stdout if omitted).",
    )
    parser.add_argument(
        "--outdir",
        default=None,
        help="[Batch] Directory to write all .txt files (default: same folder as each WAV).",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Language code, e.g. 'en', 'es'. Auto-detected if omitted.",
    )
    parser.add_argument(
        "--no-skip",
        action="store_true",
        help="Re-transcribe files even if a .txt already exists.",
    )

    args = parser.parse_args()
    input_path = Path(args.input)

    # --- Directory (batch) mode ---
    if input_path.is_dir():
        batch_transcribe(
            directory=str(input_path),
            model_name=args.model,
            language=args.language,
            outdir=args.outdir,
            skip_existing=not args.no_skip,
        )

    # --- Single file mode ---
    elif input_path.is_file():
        model = load_model(args.model)
        print(f"Transcribing '{input_path}'…")
        try:
            text = transcribe_file(model, str(input_path), args.language)
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
            print(f"Transcription saved to: {args.output}")
        else:
            print("\n--- Transcription ---")
            print(text)
            print("---------------------")

    else:
        print(f"Error: '{args.input}' is not a valid file or directory.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()