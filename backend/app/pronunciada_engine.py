"""Optional Pronunciada 1.1.7 CPU pronunciation scoring adapter.

This adapter is intentionally separate from the legacy OpenPronounce endpoint.
It converts uploads to bounded 16 kHz mono PCM WAV and returns calibrated
sentence/word/phone probabilities without inventing scores.
"""
from __future__ import annotations

import importlib.util
import math
import numbers
import os
import subprocess
import tempfile
from pathlib import Path
from threading import Lock
from typing import Any

from app.pronunciation import (
    ALLOWED_SUFFIXES,
    MAX_AUDIO_BYTES,
    MAX_EXPECTED_TEXT_LENGTH,
    PronunciationEngineUnavailable,
    probe_audio_duration,
)

SCORER_THREADS = max(1, min(4, int(os.getenv("PRONUNCIADA_THREADS", "2"))))
_scorer: Any = None
_scorer_lock = Lock()
_inference_lock = Lock()


def engine_status() -> dict:
    try:
        installed = importlib.util.find_spec("pronunciada") is not None
    except (ImportError, ValueError):
        installed = False
    return {
        "available": installed,
        "package_installed": installed,
        "engine": "Pronunciada 1.1.7" if installed else None,
        "inference_verified": False,
        "score_granularity": "sentence" if installed else "not_available",
        "word_level_scores": installed,
        "phoneme_level_scores": installed,
        "model": "ZIPA Q4 CPU (~52 MB, downloaded on first inference)" if installed else None,
        "message": (
            "Package detected. This status endpoint does not download model weights or verify "
            "inference; the first real analysis performs that check."
            if installed
            else "Pronunciada is not installed. Install backend/requirements-pronunciation.txt."
        ),
    }


def _get_scorer():
    global _scorer
    if _scorer is None:
        with _scorer_lock:
            if _scorer is None:
                try:
                    from pronunciada import Scorer
                except ImportError as exc:
                    raise PronunciationEngineUnavailable(
                        "Pronunciada chưa được cài trên máy chủ."
                    ) from exc
                try:
                    _scorer = Scorer("en", precision="q4", threads=SCORER_THREADS)
                except Exception as exc:
                    raise PronunciationEngineUnavailable(
                        "Không thể tải mô hình Pronunciada. Hãy kiểm tra kết nối lần đầu, "
                        "dung lượng ổ đĩa và RAM của máy chủ."
                    ) from exc
    return _scorer



def _json_safe(value: Any) -> Any:
    """Convert numeric scalar types from the inference library to plain JSON values."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, numbers.Real):
        number = float(value)
        return number if math.isfinite(number) else None
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return str(value)


def _probability(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise RuntimeError(f"Pronunciada returned an invalid {label} probability.")
    number = float(value)
    if not math.isfinite(number) or not 0.0 <= number <= 1.0:
        raise RuntimeError(f"Pronunciada returned an out-of-range {label} probability.")
    return number


def _optional_time(value: Any, label: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RuntimeError(f"Pronunciada returned an invalid {label} timestamp.")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise RuntimeError(f"Pronunciada returned an invalid {label} timestamp.")
    return round(number, 3)


def build_response(result: Any) -> dict:
    """Validate and convert Pronunciada's typed result to a stable JSON contract."""
    sentence_prob = _probability(getattr(result, "prob", None), "sentence")
    raw_words = getattr(result, "words", None)
    if not isinstance(raw_words, (list, tuple)) or not raw_words:
        raise RuntimeError("Pronunciada returned no aligned word scores.")

    words = []
    for index, word in enumerate(raw_words):
        text = getattr(word, "text", None)
        if not isinstance(text, str) or not text.strip():
            raise RuntimeError(f"Pronunciada returned an invalid word at index {index}.")
        phones = []
        for phone in (getattr(word, "phones", None) or []):
            ipa = getattr(phone, "ipa", None)
            if not isinstance(ipa, str):
                raise RuntimeError("Pronunciada returned an invalid phoneme label.")
            phones.append({
                "ipa": ipa,
                "probability": round(_probability(getattr(phone, "prob", None), "phoneme"), 4),
                "start": _optional_time(getattr(phone, "start", None), "phoneme start"),
                "end": _optional_time(getattr(phone, "end", None), "phoneme end"),
                "heard": _json_safe(getattr(phone, "heard", None)),
            })
        words.append({
            "text": text,
            "probability": round(_probability(getattr(word, "prob", None), "word"), 4),
            "start": _optional_time(getattr(word, "start", None), "word start"),
            "end": _optional_time(getattr(word, "end", None), "word end"),
            "phones": phones,
        })

    coaching = []
    feedback_sensitivity = "unavailable"
    feedback_method = getattr(result, "sound_feedback", None)
    if callable(feedback_method):
        try:
            feedback = feedback_method(sensitivity="careful")
            feedback_sensitivity = (
                str(feedback.get("sensitivity") or "careful")
                if isinstance(feedback, dict) else "careful"
            )
            raw_sounds = feedback.get("sounds", []) if isinstance(feedback, dict) else []
            sounds = raw_sounds[:30] if isinstance(raw_sounds, list) else []
            for item in sounds:
                if not isinstance(item, dict):
                    continue
                off = item.get("off") if isinstance(item.get("off"), dict) else {}
                heard = item.get("heard") if isinstance(item.get("heard"), dict) else None
                hint = item.get("hint") if isinstance(item.get("hint"), dict) else None
                coaching.append({
                    "kind": _json_safe(item.get("kind")),
                    "word": _json_safe(item.get("word")),
                    "expected": _json_safe(item.get("expected")),
                    # sound_feedback only supplies these claims when its confidence bars pass.
                    "heard": _json_safe(heard.get("ipa")) if heard else None,
                    "heard_confidence": _json_safe(heard.get("confidence")) if heard else None,
                    "error_probability": _json_safe(off.get("confidence")),
                    "hint": {
                        "feature": _json_safe(hint.get("feature")),
                        "expected": _json_safe(hint.get("expected")),
                        "heard": _json_safe(hint.get("heard")),
                        "direction": _json_safe(hint.get("direction")),
                        "confidence": _json_safe(hint.get("confidence")),
                        "tip_key": _json_safe(hint.get("tip_key")),
                    } if hint else None,
                    "start": _json_safe(item.get("start")),
                    "end": _json_safe(item.get("end")),
                    "tier": _json_safe(item.get("tier")),
                })
        except Exception:
            # A feedback failure must not invalidate otherwise valid acoustic scores.
            coaching = []
            feedback_sensitivity = "unavailable"

    audio = getattr(result, "audio", None)
    audio_quality = None
    if isinstance(audio, dict):
        audio_quality = {
            "issues": _json_safe(audio.get("issues", [])),
            "retry_recommended": bool(audio.get("retry_recommended", False)),
        }

    return {
        "schema_version": 1,
        "engine": "Pronunciada 1.1.7",
        "text": getattr(result, "text", ""),
        "score": round(sentence_prob * 100, 1),
        "score_probability": round(sentence_prob, 4),
        "score_granularity": "sentence",
        "word_level_scores": True,
        "phoneme_level_scores": True,
        "words": words,
        "coaching": coaching,
        "feedback_sensitivity": feedback_sensitivity,
        "audio_quality": audio_quality,
        "fluency_probability": (
            round(_probability(result.fluency, "fluency"), 4)
            if getattr(result, "fluency", None) is not None else None
        ),
        "completeness_probability": (
            round(_probability(result.completeness, "completeness"), 4)
            if getattr(result, "completeness", None) is not None else None
        ),
        "warnings": _json_safe(list(getattr(result, "warnings", []) or [])),
        "timing_ms": _json_safe(dict(getattr(result, "timing_ms", {}) or {})),
    }


def analyze_recording(audio_bytes: bytes, filename: str, expected_text: str) -> dict:
    if not audio_bytes:
        raise ValueError("Bản ghi âm đang trống.")
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise ValueError("Bản ghi âm vượt quá giới hạn 12 MB.")
    if not isinstance(expected_text, str) or not expected_text.strip():
        raise ValueError("Vui lòng chọn câu tiếng Anh cần luyện.")
    expected_text = expected_text.strip()
    if len(expected_text) > MAX_EXPECTED_TEXT_LENGTH:
        raise ValueError("Câu luyện tập quá dài (tối đa 300 ký tự).")
    suffix = Path(filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise ValueError("Định dạng âm thanh không được hỗ trợ.")

    with tempfile.TemporaryDirectory(prefix="ela-pronunciada-") as directory:
        source = Path(directory) / f"input{suffix}"
        normalized = Path(directory) / "normalized.wav"
        source.write_bytes(audio_bytes)
        probe_audio_duration(source)
        command = [
            "ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source),
            "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(normalized),
        ]
        try:
            subprocess.run(command, check=True, capture_output=True, timeout=20)
        except FileNotFoundError as exc:
            raise PronunciationEngineUnavailable(
                "Không tìm thấy ffmpeg trên máy chủ. Hãy cài ffmpeg trước khi chấm phát âm."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise ValueError("Không thể chuẩn hóa âm thanh trong thời gian cho phép.") from exc
        except subprocess.CalledProcessError as exc:
            raise ValueError("Không thể giải mã bản ghi âm. Hãy thử ghi âm lại.") from exc
        if not normalized.is_file() or normalized.stat().st_size < 1000:
            raise ValueError("Bản ghi âm không có dữ liệu giọng nói hợp lệ.")

        # Load model only after the upload has passed format and duration checks.
        scorer = _get_scorer()
        # Scorer instances retain model state; serialize calls to avoid unsafe concurrent inference.
        try:
            with _inference_lock:
                result = scorer.score(str(normalized), expected_text)
        except Exception as exc:
            raise PronunciationEngineUnavailable(
                "Pronunciada không thể phân tích bản ghi này. Hãy kiểm tra model weights và thử lại."
            ) from exc
        return build_response(result)
