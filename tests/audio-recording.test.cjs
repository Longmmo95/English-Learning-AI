const test = require("node:test");
const assert = require("node:assert/strict");
const {
  selectSupportedMimeType,
  extensionForMimeType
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
