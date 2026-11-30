(function (root) {
  "use strict";

  const PREFERRED_MIME_TYPES = [
    "audio/webm;codecs=opus",
    "audio/webm",
    "audio/mp4",
    "audio/mp4;codecs=mp4a.40.2",
    "audio/ogg;codecs=opus",
    "audio/ogg"
  ];

  function selectSupportedMimeType(MediaRecorderCtor) {
    if (!MediaRecorderCtor || typeof MediaRecorderCtor.isTypeSupported !== "function") return "";
    for (const mimeType of PREFERRED_MIME_TYPES) {
      try {
        if (MediaRecorderCtor.isTypeSupported(mimeType)) return mimeType;
      } catch (_) {
        // A browser may reject an optional MIME probe; continue to the next format.
      }
    }
    return "";
  }

  function extensionForMimeType(value) {
    const mimeType = String(value || "").toLowerCase().split(";")[0].trim();
    if (mimeType === "audio/mp4" || mimeType === "audio/x-m4a" || mimeType === "audio/aac") return "m4a";
    if (mimeType === "audio/webm" || mimeType === "video/webm") return "webm";
    if (mimeType === "audio/ogg" || mimeType === "application/ogg") return "ogg";
    if (mimeType === "audio/wav" || mimeType === "audio/wave" || mimeType === "audio/x-wav") return "wav";
    if (mimeType === "audio/mpeg" || mimeType === "audio/mp3") return "mp3";
    if (mimeType === "audio/flac" || mimeType === "audio/x-flac") return "flac";
    return null;
  }

  const api = Object.freeze({ selectSupportedMimeType, extensionForMimeType });
  if (root) root.ELAAudioRecording = api;
  if (typeof module === "object" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : null);
