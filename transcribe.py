#!/usr/bin/env python3
"""
Audio Transcription Script
Transcribes a WAV file using OpenAI's Whisper model (runs locally, no API key needed).

Usage:
    python transcribe.py <audio_file.wav> [options]

Options:
    --model     Whisper model size: tiny, base, small, medium, large (default: base)
    --output    Output file path (optional; prints to stdout if not specified)
    --language  Language code, e.g. 'en', 'es', 'fr' (optional; auto-detects if omitted)
"""

import argparse
import sys
import os


def install_dependencies():
    """Install required packages if not already installed."""
    import subprocess
    packages = ["openai-whisper", "torch"]
    for pkg in packages:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "-q"])


def transcribe(audio_path: str, model_name: str = "base", language: str = None) -> str:
    """
    Transcribe a WAV file using Whisper.

    Args:
        audio_path:  Path to the .wav file.
        model_name:  Whisper model size (tiny | base | small | medium | large).
        language:    BCP-47 language code, or None for auto-detection.

    Returns:
        The transcribed text as a string.
    """
    try:
        import whisper
    except ImportError:
        print("Installing Whisper and dependencies (one-time setup)…")
        install_dependencies()
        import whisper

    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    print(f"Loading Whisper '{model_name}' model…")
    model = whisper.load_model(model_name)

    print(f"Transcribing '{audio_path}'…")
    options = {}
    if language:
        options["language"] = language

    result = model.transcribe(audio_path, **options)
    return result["text"].strip()


def main():
    parser = argparse.ArgumentParser(
        description="Transcribe a WAV audio file using OpenAI Whisper."
    )
    parser.add_argument("audio_file", help="Path to the input .wav file")
    parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: base). Larger = more accurate but slower.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Path to save the transcription text file (optional).",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Language code, e.g. 'en', 'es'. Auto-detected if omitted.",
    )

    args = parser.parse_args()

    try:
        text = transcribe(args.audio_file, model_name=args.model, language=args.language)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"\nTranscription saved to: {args.output}")
    else:
        print("\n--- Transcription ---")
        print(text)
        print("---------------------")


if __name__ == "__main__":
    main()