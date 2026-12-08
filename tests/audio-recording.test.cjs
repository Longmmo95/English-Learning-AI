const test = require("node:test");
const assert = require("node:assert/strict");
const {
  selectSupportedMimeType,
  extensionForMimeType,
  shouldShowPronunciationScores,
  pronunciationHintVi
} = require("../audio-recording.js");

test("prefers WebM/Opus when the browser supports it", () => {
  const recorder = { isTypeSupported: type => type === "audio/webm;codecs=opus" || type === "audio/mp4" };
  assert.equal(selectSupportedMimeType(recorder), "audio/webm;codecs=opus");
});

test("selects MP4 for Safari-like MediaRecorder implementations", () => {
  const recorder = { isTypeSupported: type => type === "audio/mp4" };
  assert.equal(selectSupportedMimeType(recorder), "audio/mp4");
});

test("falls back to Ogg when WebM and MP4 are unavailable", () => {
  const recorder = { isTypeSupported: type => type === "audio/ogg;codecs=opus" };
  assert.equal(selectSupportedMimeType(recorder), "audio/ogg;codecs=opus");
});

test("returns an empty MIME type when no optional format probe succeeds", () => {
  assert.equal(selectSupportedMimeType({ isTypeSupported: () => false }), "");
  assert.equal(selectSupportedMimeType(null), "");
  assert.equal(selectSupportedMimeType({}), "");
});

test("maps browser recording MIME types to backend-supported extensions", () => {
  assert.equal(extensionForMimeType("audio/mp4;codecs=mp4a.40.2"), "m4a");
  assert.equal(extensionForMimeType("audio/webm;codecs=opus"), "webm");
  assert.equal(extensionForMimeType("audio/ogg;codecs=opus"), "ogg");
  assert.equal(extensionForMimeType("audio/wav"), "wav");
  assert.equal(extensionForMimeType("audio/mpeg"), "mp3");
});

test("does not mislabel unknown browser audio formats as WebM", () => {
  assert.equal(extensionForMimeType("audio/3gpp"), null);
  assert.equal(extensionForMimeType(""), null);
});

test("normalizes HTTPS backend URLs and removes trailing slashes", () => {
  const { normalizeApiBase } = require("../audio-recording.js");
  assert.equal(normalizeApiBase("  https://api.example.com/v1/  "), "https://api.example.com/v1");
});

test("allows HTTP only for explicit loopback development hosts", () => {
  const { normalizeApiBase } = require("../audio-recording.js");
  assert.equal(normalizeApiBase("http://localhost:8000/"), "http://localhost:8000");
  assert.equal(normalizeApiBase("http://127.0.0.1:8000/api/"), "http://127.0.0.1:8000/api");
  assert.equal(normalizeApiBase("http://[::1]:8000"), "http://[::1]:8000");
});

test("rejects insecure remote URLs and unsupported protocols even on localhost", () => {
  const { normalizeApiBase } = require("../audio-recording.js");
  assert.equal(normalizeApiBase("http://api.example.com"), null);
  assert.equal(normalizeApiBase("ftp://localhost:8000"), null);
  assert.equal(normalizeApiBase("file:///tmp/api"), null);
});

test("rejects backend URLs containing credentials, query strings or fragments", () => {
  const { normalizeApiBase } = require("../audio-recording.js");
  assert.equal(normalizeApiBase("https://user:pass@api.example.com"), null);
  assert.equal(normalizeApiBase("https://api.example.com?token=secret"), null);
  assert.equal(normalizeApiBase("https://api.example.com/#admin"), null);
});

test("rejects empty and malformed backend URLs", () => {
  const { normalizeApiBase } = require("../audio-recording.js");
  assert.equal(normalizeApiBase(""), null);
  assert.equal(normalizeApiBase("not-a-url"), null);
});

test("hides pronunciation scores when the model recommends re-recording", () => {
  assert.equal(shouldShowPronunciationScores({ retry_recommended: true }), false);
  assert.equal(shouldShowPronunciationScores({ retry_recommended: false }), true);
  assert.equal(shouldShowPronunciationScores(null), true);
});

test("Vietnamese articulation hints are shown only at the 90 percent confidence gate", () => {
  assert.equal(
    pronunciationHintVi({ feature: "height", direction: -1, confidence: 0.89 }, "æ"),
    ""
  );
  assert.equal(
    pronunciationHintVi({ feature: "height", direction: -1, confidence: 0.9 }, "æ"),
    "Mở miệng rộng hơn một chút khi phát âm /æ/."
  );
  assert.match(
    pronunciationHintVi({ feature: "voicing", expected: "voiced", confidence: 0.96 }, "ð"),
    /Bật rung dây thanh/
  );
});

test("maps standard IPA places of articulation to Vietnamese guidance", () => {
  assert.equal(
    pronunciationHintVi({ feature: "place", expected: "dental", confidence: 0.95 }, "θ"),
    "Tạo /θ/ bằng cách đưa đầu lưỡi chạm nhẹ hoặc đặt sát răng trên."
  );
  assert.equal(
    pronunciationHintVi({ feature: "place", expected: "velar", confidence: 0.95 }, "k"),
    "Tạo /k/ bằng cách nâng phần sau lưỡi lên vùng ngạc mềm."
  );
});

test("provides a specific Vietnamese cue for English fricatives", () => {
  assert.equal(
    pronunciationHintVi({ feature: "manner", expected: "fricative", confidence: 0.95 }, "θ"),
    "Tạo khe hẹp để luồng hơi đi qua liên tục, tạo tiếng xát khi phát âm /θ/."
  );
});

test("backness hints move the tongue opposite the detected deviation", () => {
  assert.equal(
    pronunciationHintVi({ feature: "backness", direction: 1, confidence: 0.95 }, "æ"),
    "Đưa lưỡi về phía trước khi phát âm /æ/."
  );
  assert.equal(
    pronunciationHintVi({ feature: "backness", direction: -1, confidence: 0.95 }, "u"),
    "Kéo lưỡi lùi về phía sau khi phát âm /u/."
  );
});


test("selects an English voice with exact locale preference and language fallback", () => {
  const { selectEnglishVoice } = require("../audio-recording.js");
  const voices = [
    { name: "Vietnamese", lang: "vi-VN" },
    { name: "English UK", lang: "en-GB" },
    { name: "English US", lang: "en-US" }
  ];
  assert.equal(selectEnglishVoice(voices, "en-US").name, "English US");
  assert.equal(selectEnglishVoice(voices, "en-AU").name, "English UK");
  assert.equal(selectEnglishVoice([{ name: "Other English", lang: "en" }], "en-US").name, "Other English");
  assert.equal(selectEnglishVoice(voices, "fr-FR"), null);
});

test("starts English speech synchronously without cancelling an idle iOS synthesizer", () => {
  const { speakText } = require("../audio-recording.js");
  const spoken = [];
  let cancels = 0, resumes = 0, utterance;
  class MockUtterance { constructor(text) { this.text = text; } }
  const environment = {
    SpeechSynthesisUtterance: MockUtterance,
    speechSynthesis: {
      speaking: false, pending: false, paused: true,
      getVoices: () => [{ name: "US English", lang: "en-US" }],
      cancel: () => { cancels++; },
      speak: value => { utterance = value; spoken.push(value); },
      resume: () => { resumes++; }
    }
  };
  const result = speakText("Good morning", { rate: 0.78 }, environment);
  assert.equal(result.ok, true);
  assert.equal(spoken.length, 1);
  assert.equal(utterance.text, "Good morning");
  assert.equal(utterance.lang, "en-US");
  assert.equal(utterance.rate, 0.78);
  assert.equal(utterance.voice.name, "US English");
  assert.equal(cancels, 0);
  assert.equal(resumes, 1);
});

test("cancels only an active utterance before starting the next phrase", () => {
  const { speakText } = require("../audio-recording.js");
  let cancels = 0, spoken = 0;
  class MockUtterance { constructor(text) { this.text = text; } }
  const environment = {
    SpeechSynthesisUtterance: MockUtterance,
    speechSynthesis: {
      speaking: true, pending: false, paused: false, getVoices: () => [],
      cancel: () => { cancels++; }, speak: () => { spoken++; }
    }
  };
  const result = speakText("Hello", {}, environment);
  assert.equal(result.ok, true);
  assert.equal(cancels, 1);
  assert.equal(spoken, 1);
});

test("reports unsupported speech and empty text without throwing", () => {
  const { speakText } = require("../audio-recording.js");
  assert.deepEqual(speakText("Hello", {}, {}), { ok: false, reason: "unsupported" });
  assert.deepEqual(speakText("   ", {}, {}), { ok: false, reason: "empty" });
});

test("forwards speech lifecycle events and ignores expected cancellation errors", () => {
  const { speakText } = require("../audio-recording.js");
  let onStart = 0, onEnd = 0, onError = 0, utterance;
  class MockUtterance { constructor(text) { this.text = text; } }
  const environment = {
    SpeechSynthesisUtterance: MockUtterance,
    speechSynthesis: {
      speaking: false, pending: false, paused: false, getVoices: () => [],
      speak: value => { utterance = value; }
    }
  };
  const result = speakText("Thank you", {
    onStart: () => { onStart++; }, onEnd: () => { onEnd++; }, onError: () => { onError++; }
  }, environment);
  assert.equal(result.ok, true);
  utterance.onstart(); utterance.onend();
  utterance.onerror({ error: "canceled" }); utterance.onerror({ error: "network" });
  assert.equal(onStart, 1);
  assert.equal(onEnd, 1);
  assert.equal(onError, 1);
});
