#!/usr/bin/env python3
"""Exercise the real FastAPI -> ffprobe/ffmpeg -> Pronunciada CPU inference path.

The CI fixture is synthetic eSpeak audio. This verifies the upload/decoding/model
pipeline and word-level response contract; it does not measure learner-accent accuracy.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


CONTENT_TYPES = {
    ".m4a": "audio/mp4",
    ".mp4": "audio/mp4",
    ".wav": "audio/wav",
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".mp3": "audio/mpeg",
    ".flac": "audio/flac",
}


def probability(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RuntimeError(f"API returned an invalid {label} probability.")
    number = float(value)
    if not math.isfinite(number) or not 0.0 <= number <= 1.0:
        raise RuntimeError(f"API returned an out-of-range {label} probability.")
    return number


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", required=True, type=Path)
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    if not args.audio.is_file() or args.audio.stat().st_size < 1000:
        raise SystemExit(f"Audio fixture is missing or too small: {args.audio}")
    if not args.text.strip():
        raise SystemExit("Reference text must not be empty.")

    content_type = CONTENT_TYPES.get(args.audio.suffix.lower())
    if not content_type:
        raise SystemExit(f"Unsupported smoke-test audio extension: {args.audio.suffix}")

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/pronunciation/analyze-precise",
            files={
                "file": (
                    args.audio.name,
                    args.audio.read_bytes(),
                    content_type,
                )
            },
            data={"expected_text": args.text.strip()},
        )

    if response.status_code != 200:
        raise RuntimeError(
            f"Pronunciation API returned HTTP {response.status_code}: {response.text}"
        )

    payload = response.json()
    if payload.get("engine") != "Pronunciada 1.1.7":
        raise RuntimeError("API did not return the expected Pronunciada engine.")
    if payload.get("word_level_scores") is not True:
        raise RuntimeError("API did not confirm real word-level scores.")
    if payload.get("phoneme_level_scores") is not True:
        raise RuntimeError("API did not confirm phoneme-level scores.")

    if payload.get("feedback_sensitivity") != "careful":
        raise RuntimeError("API did not confirm careful sound-feedback sensitivity.")
    coaching = payload.get("coaching")
    if not isinstance(coaching, list):
        raise RuntimeError("API returned an invalid sound-feedback list.")
    heard_sound_count = 0
    hint_count = 0
    for item in coaching:
        if not isinstance(item, dict):
            raise RuntimeError("API returned an invalid sound-feedback item.")
        if item.get("heard") is not None:
            heard_confidence = probability(item.get("heard_confidence"), "heard-sound confidence")
            if heard_confidence < 0.8:
                raise RuntimeError("API exposed a replacement sound below the 0.8 confidence gate.")
            heard_sound_count += 1
        hint = item.get("hint")
        if hint is not None:
            if not isinstance(hint, dict):
                raise RuntimeError("API returned an invalid articulatory hint.")
            hint_confidence = probability(hint.get("confidence"), "hint confidence")
            if hint_confidence < 0.9:
                raise RuntimeError("API exposed an articulatory hint below the 0.9 confidence gate.")
            hint_count += 1

    sentence_probability = probability(payload.get("score_probability"), "sentence")
    words = payload.get("words")
    if not isinstance(words, list) or not words:
        raise RuntimeError("API returned no aligned word-level results.")

    word_probabilities = []
    phoneme_count = 0
    for index, word in enumerate(words, start=1):
        if not isinstance(word, dict) or not isinstance(word.get("text"), str):
            raise RuntimeError(f"API returned an invalid aligned word #{index}.")
        word_probabilities.append(round(probability(word.get("probability"), f"word #{index}"), 4))
        phones = word.get("phones")
        if not isinstance(phones, list):
            raise RuntimeError(f"API returned invalid phoneme details for word #{index}.")
        for phone in phones:
            if not isinstance(phone, dict) or not isinstance(phone.get("ipa"), str):
                raise RuntimeError("API returned an invalid phoneme item.")
            probability(phone.get("probability"), "phoneme")
            phoneme_count += 1

    if phoneme_count == 0:
        raise RuntimeError("API returned no phoneme-level probabilities.")

    print(
        json.dumps(
            {
                "engine": "Pronunciada 1.1.7",
                "device": "CPU",
                "precision": "q4",
                "upload_format": args.audio.suffix.lower(),
                "api_status": response.status_code,
                "sentence_probability": round(sentence_probability, 4),
                "aligned_word_count": len(word_probabilities),
                "word_probabilities": word_probabilities,
                "phoneme_count": phoneme_count,
                "feedback_sensitivity": payload.get("feedback_sensitivity"),
                "coaching_count": len(coaching),
                "confident_heard_sound_count": heard_sound_count,
                "confident_hint_count": hint_count,
                "api_pipeline_verified": True,
                "inference_verified": True,
                "note": "Synthetic eSpeak audio; pipeline smoke test only, not learner-accuracy validation.",
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
