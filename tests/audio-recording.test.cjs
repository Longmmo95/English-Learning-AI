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
