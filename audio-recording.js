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

  function shouldShowPronunciationScores(audioQuality) {
    return !(audioQuality && typeof audioQuality === "object" && audioQuality.retry_recommended === true);
  }

  function pronunciationHintVi(hint, expectedSound) {
    if (!hint || typeof hint !== "object") return "";
    const confidence = Number(hint.confidence);
    if (!Number.isFinite(confidence) || confidence < 0.9) return "";
    const feature = String(hint.feature || "");
    const target = String(expectedSound || "").trim();
    const ipa = target ? "/" + target + "/" : "âm mục tiêu";
    const enabled = value => value === true || value === "yes" || value === 1 || value === "true";
    const place = {
      labial: "dùng môi",
      front: "đặt đầu lưỡi gần phía sau răng",
      post: "đặt lưỡi lùi về phía sau lợi",
      dorsal: "dùng phần sau lưỡi",
      laryngeal: "tạo âm ở vùng cổ họng"
    };
    switch (feature) {
      case "voicing": return hint.expected === "voiced" ? "Bật rung dây thanh khi phát âm " + ipa + "." : "Giữ dây thanh không rung khi phát âm " + ipa + ".";
      case "aspirated": return enabled(hint.expected) ? "Bật một luồng hơi nhẹ sau " + ipa + "." : "Giảm luồng hơi bật ra sau " + ipa + ".";
      case "lateral": return enabled(hint.expected) ? "Để luồng hơi thoát qua hai bên lưỡi khi phát âm " + ipa + "." : "Không để luồng hơi thoát qua hai bên lưỡi khi phát âm " + ipa + ".";
      case "palatalised": return enabled(hint.expected) ? "Nâng phần giữa lưỡi gần vòm miệng, tạo sắc thái âm y khi phát âm " + ipa + "." : "Phát âm " + ipa + " mà không thêm sắc thái âm y.";
      case "long": return enabled(hint.expected) ? "Kéo dài " + ipa + " thêm một chút." : "Rút ngắn " + ipa + "; tránh giữ âm quá lâu.";
      case "rounded": return enabled(hint.expected) ? "Tròn môi khi phát âm " + ipa + "." : "Thả môi, không chu môi khi phát âm " + ipa + ".";
      case "nasal": return enabled(hint.expected) ? "Cho luồng hơi thoát qua mũi khi phát âm " + ipa + "." : "Cho hơi thoát qua miệng, không qua mũi, khi phát âm " + ipa + ".";
      case "rhotic": return enabled(hint.expected) ? "Thêm sắc thái r đúng mức khi phát âm " + ipa + "." : "Giữ " + ipa + " không bị cuộn hoặc nhuốm màu r.";
      case "tense": return enabled(hint.expected) ? "Giữ cơ quan phát âm căng và chắc hơn khi tạo " + ipa + "." : "Thả lỏng cơ quan phát âm khi tạo " + ipa + ".";
      case "height": return Number(hint.direction) > 0 ? "Nâng lưỡi lên một chút và mở miệng ít hơn khi phát âm " + ipa + "." : "Mở miệng rộng hơn một chút khi phát âm " + ipa + ".";
      case "backness": return Number(hint.direction) > 0 ? "Đưa lưỡi về phía trước khi phát âm " + ipa + "." : "Kéo lưỡi lùi về phía sau khi phát âm " + ipa + ".";
      case "place": return "Tạo " + ipa + " bằng cách " + (place[String(hint.expected)] || "điều chỉnh vị trí lưỡi và môi") + ".";
      case "manner": {
        const manner = String(hint.expected || "");
        if (manner === "stop") return "Khép luồng hơi hoàn toàn rồi bật ra khi phát âm " + ipa + ".";
        if (manner === "continuant") return "Giữ luồng hơi đi liên tục khi phát âm " + ipa + ".";
        if (manner === "affricate") return "Bắt đầu bằng chặn ngắn rồi cho hơi xì ra khi phát âm " + ipa + ".";
        if (manner === "nasal") return "Cho hơi đi qua mũi khi phát âm " + ipa + ".";
        if (manner === "oral") return "Cho hơi đi qua miệng khi phát âm " + ipa + ".";
        if (manner === "flap") return "Chạm nhanh đầu lưỡi một lần khi phát âm " + ipa + ".";
        if (manner === "trill") return "Rung đầu lưỡi khi phát âm " + ipa + ".";
        return "Điều chỉnh cách luồng hơi thoát ra khi phát âm " + ipa + ".";
      }
      default: return "Nghe mẫu và luyện lại âm " + ipa + " chậm, rõ.";
    }
  }

  function normalizeApiBase(value) {
    let url;
    try {
      url = new URL(String(value || "").trim());
    } catch (_) {
      return null;
    }

    const loopbackHosts = ["localhost", "127.0.0.1", "[::1]"];
    const secureRemote = url.protocol === "https:";
    const localHttp = url.protocol === "http:" && loopbackHosts.includes(url.hostname);
    if ((!secureRemote && !localHttp) || url.username || url.password || url.search || url.hash) {
      return null;
    }

    return url.origin + url.pathname.replace(/\/+$/, "");
  }

  const api = Object.freeze({ selectSupportedMimeType, extensionForMimeType, normalizeApiBase, shouldShowPronunciationScores, pronunciationHintVi });
  if (root) root.ELAAudioRecording = api;
  if (typeof module === "object" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : null);
