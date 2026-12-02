import sys
from types import ModuleType, SimpleNamespace

import pytest

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_lessons_contains_twelve_a1_lessons():
    response = client.get("/api/v1/lessons")
    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 12
    assert {item["id"] for item in payload["items"]} == {
        "greetings", "family", "daily-routine", "food-drinks", "shopping", "places-directions",
        "numbers-time", "home-rooms", "transport", "weather-clothes", "hobbies", "health"
    }


def test_get_greetings_lesson():
    response = client.get("/api/v1/lessons/greetings")
    assert response.status_code == 200
    lesson = response.json()
    assert lesson["level"] == "A1"
    assert len(lesson["vocabulary"]) == 6
    assert len(lesson["phrases"]) == 5


def test_family_lesson_has_eight_words_and_five_phrases():
    lesson = client.get("/api/v1/lessons/family").json()
    assert len(lesson["vocabulary"]) == 8
    assert len(lesson["phrases"]) == 5


def test_daily_routine_lesson():
    lesson = client.get("/api/v1/lessons/daily-routine").json()
    assert lesson["level"] == "A1"
    assert len(lesson["vocabulary"]) == 10
    assert len(lesson["phrases"]) == 5



def test_all_twelve_a1_lessons_include_grammar_and_a_valid_practice_question():
    payload = client.get("/api/v1/lessons").json()
    assert payload["total"] == 12
    for lesson in payload["items"]:
        grammar = lesson["grammar"]
        assert grammar["title"]
        assert grammar["explanation_vi"]
        assert grammar["example"]
        assert grammar["question_vi"]
        assert len(grammar["options"]) == 3
        assert grammar["answer"] in grammar["options"]
        detail = client.get(f"/api/v1/lessons/{lesson['id']}").json()
        assert detail["grammar"] == grammar


def test_unknown_lesson():
    assert client.get("/api/v1/lessons/not-real").status_code == 404


def test_pronunciation_status_reports_engine_honestly():
    result = client.get("/api/v1/pronunciation/status").json()
    assert result["available"] == result["package_installed"]
    assert result["score_granularity"] in {"sentence", "not_available"}
    assert result["feedback_granularity"] in {"word_and_phoneme", "not_available"}
    assert result["word_level_scores"] is False
    assert result["inference_verified"] is False
    assert result["engine"] in {"OpenPronounce", None}



def test_pronunciation_status_does_not_claim_word_scores_when_package_is_installed(monkeypatch):
    from app import pronunciation

    monkeypatch.setattr(
        pronunciation.importlib.util,
        "find_spec",
        lambda name: object() if name == "openpronounce" else None,
    )
    payload = pronunciation.engine_status()
    assert payload["package_installed"] is True
    assert payload["available"] is True
    assert payload["inference_verified"] is False
    assert payload["score_granularity"] == "sentence"
    assert payload["feedback_granularity"] == "word_and_phoneme"
    assert payload["word_level_scores"] is False
    assert payload["model_weights"] == "download_on_first_analysis_unverified"


def test_pronunciation_upload_returns_service_unavailable_without_engine(monkeypatch):
    import app.main as main_module
    from app.pronunciation import PronunciationEngineUnavailable

    def unavailable(*args, **kwargs):
        raise PronunciationEngineUnavailable("Engine missing")

    monkeypatch.setattr(main_module, "analyze_recording", unavailable)
    response = client.post(
        "/api/v1/pronunciation/analyze",
        files={"file": ("voice.webm", b"fake-audio", "audio/webm")},
        data={"expected_text": "Hello"},
    )
    assert response.status_code == 503
    assert "Engine missing" in response.json()["detail"]


def test_pronunciation_upload_validates_bad_input(monkeypatch):
    import app.main as main_module

    def invalid(*args, **kwargs):
        raise ValueError("Vui lòng chọn câu tiếng Anh cần luyện.")

    monkeypatch.setattr(main_module, "analyze_recording", invalid)
    response = client.post(
        "/api/v1/pronunciation/analyze",
        files={"file": ("voice.webm", b"fake-audio", "audio/webm")},
        data={"expected_text": " "},
    )
    assert response.status_code == 422



def test_pronunciation_adapter_rejects_empty_audio_without_model():
    from app.pronunciation import analyze_recording

    try:
        analyze_recording(b"", "empty.webm", "Hello")
    except ValueError as exc:
        assert "trống" in str(exc)
    else:
        raise AssertionError("Empty audio must be rejected")


def test_pronunciation_adapter_rejects_long_text_without_model():
    from app.pronunciation import analyze_recording

    try:
        analyze_recording(b"audio", "voice.webm", "a" * 301)
    except ValueError as exc:
        assert "300 ký tự" in str(exc)
    else:
        raise AssertionError("Long text must be rejected")



def test_cors_allows_the_published_frontend():
    response = client.options(
        "/api/v1/pronunciation/status",
        headers={
            "Origin": "https://longmmo95.github.io",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "https://longmmo95.github.io"


def test_cors_rejects_unlisted_origins():
    response = client.options(
        "/api/v1/pronunciation/status",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" not in response.headers


def test_additional_a1_lessons_have_ten_words_and_five_phrases():
    for lesson_id in ("food-drinks", "shopping", "places-directions", "numbers-time", "home-rooms", "transport", "weather-clothes", "hobbies", "health"):
        response = client.get(f"/api/v1/lessons/{lesson_id}")
        assert response.status_code == 200
        lesson = response.json()
        assert lesson["level"] == "A1"
        assert len(lesson["vocabulary"]) == 10
        assert len(lesson["phrases"]) == 5


@pytest.mark.parametrize("score", [None, True, "85", float("nan"), float("inf"), -1, 101])
def test_engine_result_rejects_invalid_scores(score):
    from app.pronunciation import validate_engine_result

    with pytest.raises(RuntimeError):
        validate_engine_result({"score": score, "differences": {"errors": []}})


@pytest.mark.parametrize("differences", [None, {}, {"errors": "not-a-list"}])
def test_engine_result_rejects_malformed_word_errors(differences):
    from app.pronunciation import validate_engine_result

    with pytest.raises(RuntimeError):
        validate_engine_result({"score": 85.5, "differences": differences})


def test_pronunciation_audio_duration_limit():
    from app.pronunciation import validate_audio_duration

    assert validate_audio_duration([0] * (16_000 * 30)) == 30
    with pytest.raises(ValueError, match="30 giây"):
        validate_audio_duration([0] * (16_000 * 31))


def test_engine_result_preserves_a_real_numeric_score():
    from app.pronunciation import validate_engine_result

    result = validate_engine_result({
        "score": 87.25,
        "differences": {"errors": [{"word": "hello"}]},
    })
    assert result["score"] == 87.25


def test_pronunciation_endpoint_rate_limits_repeated_requests(monkeypatch):
    import app.main as main_module

    monkeypatch.setattr(
        main_module,
        "analyze_recording",
        lambda *args, **kwargs: {"score": 80, "differences": {"errors": []}},
    )
    limited_ip = "198.51.100.77"
    main_module._request_times.pop(limited_ip, None)
    limited_client = TestClient(app, client=(limited_ip, 12345))
    try:
        for _ in range(main_module.PRONUNCIATION_REQUESTS_PER_MINUTE):
            response = limited_client.post(
                "/api/v1/pronunciation/analyze",
                files={"file": ("voice.webm", b"fake-audio", "audio/webm")},
                data={"expected_text": "Hello"},
            )
            assert response.status_code == 200
        blocked = limited_client.post(
            "/api/v1/pronunciation/analyze",
            files={"file": ("voice.webm", b"fake-audio", "audio/webm")},
            data={"expected_text": "Hello"},
        )
        assert blocked.status_code == 429
        assert blocked.headers["retry-after"]
    finally:
        main_module._request_times.pop(limited_ip, None)
        limited_client.close()


def test_pronunciation_upload_rejects_payload_over_12mb(monkeypatch):
    import app.main as main_module

    def should_not_run(*args, **kwargs):
        raise AssertionError("Oversized uploads must be rejected before model analysis")

    monkeypatch.setattr(main_module, "analyze_recording", should_not_run)
    response = client.post(
        "/api/v1/pronunciation/analyze",
        files={"file": ("large.webm", b"x" * (main_module.MAX_AUDIO_BYTES + 1), "audio/webm")},
        data={"expected_text": "Hello"},
    )
    assert response.status_code == 413

def test_pronunciation_upload_rejects_unsupported_audio_extension():
    response = client.post(
        "/api/v1/pronunciation/analyze",
        files={"file": ("voice.txt", b"fake-audio", "text/plain")},
        data={"expected_text": "Hello"},
    )
    assert response.status_code == 422
    assert "Định dạng âm thanh không được hỗ trợ" in response.json()["detail"]


def test_expanded_a1_curriculum_has_114_words_and_60_phrases():
    payload = client.get("/api/v1/lessons").json()
    assert sum(len(item["vocabulary"]) for item in payload["items"]) == 114
    assert sum(len(item["phrases"]) for item in payload["items"]) == 60
    assert len({word["word"].lower() for item in payload["items"] for word in item["vocabulary"]}) == 114




def test_probe_audio_duration_accepts_short_file_and_uses_timeout(monkeypatch, tmp_path):
    from app import pronunciation

    calls = {}

    def fake_run(command, **kwargs):
        calls["command"] = command
        calls["kwargs"] = kwargs
        return SimpleNamespace(stdout="29.75\n")

    monkeypatch.setattr(pronunciation.subprocess, "run", fake_run)
    duration = pronunciation.probe_audio_duration(tmp_path / "voice.webm")

    assert duration == pytest.approx(29.75)
    assert calls["command"][0] == "ffprobe"
    assert calls["kwargs"]["check"] is True
    assert calls["kwargs"]["timeout"] == 5


def test_probe_audio_duration_rejects_long_recording_before_decode(monkeypatch, tmp_path):
    from app import pronunciation

    monkeypatch.setattr(
        pronunciation.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(stdout="30.01\n"),
    )
    with pytest.raises(ValueError, match="30 giây"):
        pronunciation.probe_audio_duration(tmp_path / "long.webm")


def test_probe_audio_duration_rejects_unknown_metadata(monkeypatch, tmp_path):
    from app import pronunciation

    monkeypatch.setattr(
        pronunciation.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(stdout="N/A\n"),
    )
    with pytest.raises(ValueError, match="Không xác định"):
        pronunciation.probe_audio_duration(tmp_path / "unknown.webm")


def test_probe_audio_duration_reports_missing_ffprobe(monkeypatch, tmp_path):
    from app import pronunciation

    def missing(*args, **kwargs):
        raise FileNotFoundError("ffprobe")

    monkeypatch.setattr(pronunciation.subprocess, "run", missing)
    with pytest.raises(pronunciation.PronunciationEngineUnavailable, match="ffprobe"):
        pronunciation.probe_audio_duration(tmp_path / "voice.webm")


def test_analyze_recording_checks_container_duration_before_decoding(monkeypatch):
    from app import pronunciation

    module = ModuleType("openpronounce")
    module.load_audio = lambda path: (_ for _ in ()).throw(AssertionError("Decoder must not run"))
    module.compare_audio_with_text = lambda *args, **kwargs: {}
    monkeypatch.setitem(sys.modules, "openpronounce", module)

    def reject_long_file(path):
        raise ValueError("Bản ghi âm quá dài (tối đa 30 giây).")

    monkeypatch.setattr(pronunciation, "probe_audio_duration", reject_long_file)
    with pytest.raises(ValueError, match="30 giây"):
        pronunciation.analyze_recording(b"audio", "voice.wav", "Hello")

def test_pronunciada_status_does_not_claim_inference_is_verified(monkeypatch):
    from app import pronunciada_engine

    monkeypatch.setattr(
        pronunciada_engine.importlib.util,
        "find_spec",
        lambda name: object() if name == "pronunciada" else None,
    )
    payload = pronunciada_engine.engine_status()
    assert payload["package_installed"] is True
    assert payload["available"] is True
    assert payload["engine"] == "Pronunciada 1.1.7"
    assert payload["inference_verified"] is False
    assert payload["score_granularity"] == "sentence"
    assert payload["word_level_scores"] is True
    assert payload["phoneme_level_scores"] is True
    assert payload["model"].startswith("ZIPA Q4 CPU")


def test_pronunciada_scorer_uses_supported_q4_precision(monkeypatch):
    import sys
    from types import SimpleNamespace
    from app import pronunciada_engine

    received = {}

    class FakeScorer:
        def __init__(self, lang, precision, threads):
            received.update(lang=lang, precision=precision, threads=threads)

    monkeypatch.setitem(sys.modules, "pronunciada", SimpleNamespace(Scorer=FakeScorer))
    monkeypatch.setattr(pronunciada_engine, "_scorer", None)
    monkeypatch.setattr(pronunciada_engine, "SCORER_THREADS", 2)
    scorer = pronunciada_engine._get_scorer()
    assert isinstance(scorer, FakeScorer)
    assert received == {"lang": "en", "precision": "q4", "threads": 2}


def test_pronunciada_response_contains_valid_sentence_word_and_phone_probabilities():
    from types import SimpleNamespace
    from app.pronunciada_engine import build_response

    phone = SimpleNamespace(ipa="h", prob=0.91, start=0.02, end=0.08, heard=None)
    word = SimpleNamespace(text="Hello", prob=0.87, start=0.02, end=0.55, phones=[phone])
    result = SimpleNamespace(
        prob=0.84,
        words=[word],
        sound_feedback=lambda **kwargs: {
            "schema_version": 1,
            "sensitivity": kwargs.get("sensitivity"),
            "sounds": [
                {
                    "kind": "substitution", "word": "Hello", "expected": "h",
                    "off": {"confidence": 0.93},
                    "heard": {"ipa": "x", "confidence": 0.91},
                    "hint": {
                        "feature": "voicing", "expected": "voiced", "heard": "voiceless",
                        "direction": 0, "confidence": 0.95, "tip_key": "feature.voicing.add",
                    },
                    "start": 0.02, "end": 0.08, "tier": 3,
                },
                {
                    "kind": "substitution", "word": "world", "expected": "ɹ",
                    "off": {"confidence": 0.71}, "heard": None, "hint": None,
                    "start": 0.1, "end": 0.3, "tier": 1,
                },
            ],
        },
        audio={"issues": [], "retry_recommended": False},
        fluency=0.9,
        completeness=1.0,
        warnings=[],
        timing_ms={"total": 42},
    )
    payload = build_response(result)
    assert payload["schema_version"] == 1
    assert payload["score"] == 84.0
    assert payload["word_level_scores"] is True
    assert payload["words"][0]["text"] == "Hello"
    assert payload["words"][0]["probability"] == 0.87
    assert payload["words"][0]["phones"][0]["ipa"] == "h"
    assert payload["words"][0]["phones"][0]["probability"] == 0.91
    assert payload["feedback_sensitivity"] == "careful"
    assert payload["coaching"][0]["heard"] == "x"
    assert payload["coaching"][0]["heard_confidence"] == 0.91
    assert payload["coaching"][0]["error_probability"] == 0.93
    assert payload["coaching"][0]["hint"]["tip_key"] == "feature.voicing.add"
    assert payload["coaching"][1]["heard"] is None
    assert payload["coaching"][1]["hint"] is None


def test_pronunciada_feedback_failure_does_not_invalidate_acoustic_scores():
    from types import SimpleNamespace
    from app.pronunciada_engine import build_response

    phone = SimpleNamespace(ipa="h", prob=0.91, start=0.02, end=0.08, heard=None)
    word = SimpleNamespace(text="Hello", prob=0.87, start=0.02, end=0.55, phones=[phone])

    def broken_feedback(**kwargs):
        raise RuntimeError("feedback unavailable")

    result = SimpleNamespace(prob=0.84, words=[word], sound_feedback=broken_feedback)
    payload = build_response(result)
    assert payload["score"] == 84.0
    assert payload["words"][0]["probability"] == 0.87
    assert payload["coaching"] == []
    assert payload["feedback_sensitivity"] == "unavailable"


def test_pronunciada_response_rejects_invalid_word_probability():
    from types import SimpleNamespace
    from app.pronunciada_engine import build_response

    word = SimpleNamespace(text="Hello", prob=1.5, start=0.0, end=0.5, phones=[])
    result = SimpleNamespace(prob=0.8, words=[word], sound_feedback=lambda **kwargs: {"sounds": []})
    with pytest.raises(RuntimeError, match="word probability"):
        build_response(result)


def test_precise_pronunciation_endpoint_returns_word_level_contract(monkeypatch):
    import app.main as main_module

    expected = {
        "schema_version": 1,
        "engine": "Pronunciada 1.1.7",
        "text": "",
        "score": 84.0,
        "score_probability": 0.84,
        "score_granularity": "sentence",
        "word_level_scores": True,
        "phoneme_level_scores": True,
        "words": [{"text": "Hello", "probability": 0.87, "phones": []}],
        "coaching": [],
        "audio_quality": None,
        "fluency_probability": None,
        "completeness_probability": None,
        "warnings": [],
        "timing_ms": {},
    }
    monkeypatch.setattr(
        main_module,
        "analyze_pronunciada_recording",
        lambda audio, filename, text: expected,
    )
    response = client.post(
        "/api/v1/pronunciation/analyze-precise",
        files={"file": ("voice.webm", b"fake-audio", "audio/webm")},
        data={"expected_text": "Hello"},
    )
    assert response.status_code == 200
    assert response.json() == expected


def test_precise_pronunciation_endpoint_accepts_m4a_upload(monkeypatch):
    import app.main as main_module
    from app.pronunciation import ALLOWED_SUFFIXES

    assert ".m4a" in ALLOWED_SUFFIXES
    received = {}

    def accept_m4a(audio, filename, text):
        received.update(audio=audio, filename=filename, text=text)
        return {"accepted": True}

    monkeypatch.setattr(main_module, "analyze_pronunciada_recording", accept_m4a)
    response = client.post(
        "/api/v1/pronunciation/analyze-precise",
        files={"file": ("practice.m4a", b"m4a-audio", "audio/mp4")},
        data={"expected_text": "Good morning"},
    )

    assert response.status_code == 200
    assert response.json() == {"accepted": True}
    assert received == {
        "audio": b"m4a-audio",
        "filename": "practice.m4a",
        "text": "Good morning",
    }


def test_precise_pronunciation_endpoint_reports_missing_engine(monkeypatch):
    import app.main as main_module
    from app.pronunciation import PronunciationEngineUnavailable

    def unavailable(*args, **kwargs):
        raise PronunciationEngineUnavailable("Pronunciada missing")

    monkeypatch.setattr(main_module, "analyze_pronunciada_recording", unavailable)
    response = client.post(
        "/api/v1/pronunciation/analyze-precise",
        files={"file": ("voice.webm", b"fake-audio", "audio/webm")},
        data={"expected_text": "Hello"},
    )
    assert response.status_code == 503
    assert "Pronunciada missing" in response.json()["detail"]



def test_all_a1_lessons_have_complete_bilingual_content():
    payload = client.get("/api/v1/lessons").json()
    assert payload["total"] == 12

    for lesson in payload["items"]:
        assert lesson["level"] == "A1"
        assert lesson["title"].strip()
        assert lesson["description"].strip()
        assert lesson["vocabulary"]
        assert lesson["phrases"]

        for item in lesson["vocabulary"]:
            assert isinstance(item.get("word"), str) and item["word"].strip()
            assert isinstance(item.get("meaning_vi"), str) and item["meaning_vi"].strip()

        for phrase in lesson["phrases"]:
            assert isinstance(phrase.get("english"), str) and phrase["english"].strip()
            assert isinstance(phrase.get("vietnamese"), str) and phrase["vietnamese"].strip()

        grammar = lesson["grammar"]
        assert isinstance(grammar.get("feedback_vi"), str) and grammar["feedback_vi"].strip()
        assert len(set(grammar["options"])) == len(grammar["options"])
