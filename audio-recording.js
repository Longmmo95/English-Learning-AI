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
      } catch (_) {}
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
      bilabial: "khép hoặc chạm hai môi",
      labial: "dùng môi",
      labiodental: "đặt răng trên nhẹ lên môi dưới",
      dental: "đưa đầu lưỡi chạm nhẹ hoặc đặt sát răng trên",
      alveolar: "đưa đầu lưỡi tới vùng lợi ngay sau răng trên",
      postalveolar: "đưa phần trước lưỡi hơi lùi ra sau vùng lợi",
      retroflex: "cong đầu lưỡi nhẹ về phía sau",
      alveolopalatal: "nâng phần trước lưỡi về vùng sau lợi và vòm cứng",
      palatal: "nâng phần giữa lưỡi gần vòm cứng",
      "labial-palatal": "kết hợp cử động môi với việc nâng phần trước lưỡi",
      velar: "nâng phần sau lưỡi lên vùng ngạc mềm",
      "labial-velar": "kết hợp tròn môi và nâng phần sau lưỡi",
      uvular: "đưa phần sau lưỡi gần lưỡi gà",
      pharyngeal: "thu hẹp khoang họng khi tạo âm",
      epiglottal: "tạo âm sâu ở vùng nắp thanh quản",
      glottal: "tạo âm tại thanh môn, vùng dây thanh",
      front: "đưa phần trước lưỡi lên gần vùng răng trên",
      post: "đưa lưỡi lùi về phía sau lợi",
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
        if (manner === "continuant" || manner === "fricative") return "Tạo khe hẹp để luồng hơi đi qua liên tục, tạo tiếng xát khi phát âm " + ipa + ".";
        if (manner === "affricate") return "Bắt đầu bằng chặn ngắn rồi cho hơi xì ra khi phát âm " + ipa + ".";
        if (manner === "nasal") return "Cho hơi đi qua mũi khi phát âm " + ipa + ".";
        if (manner === "oral") return "Cho hơi đi qua miệng khi phát âm " + ipa + ".";
        if (manner === "approximant") return "Đưa các cơ quan phát âm lại gần nhau nhưng không tạo tiếng xát rõ khi phát âm " + ipa + ".";
        if (manner === "flap") return "Chạm nhanh đầu lưỡi một lần khi phát âm " + ipa + ".";
        if (manner === "trill") return "Rung đầu lưỡi khi phát âm " + ipa + ".";
        if (manner === "implosive") return "Khép điểm phát âm rồi tạo luồng khí hút vào trong khi phát âm " + ipa + ".";
        if (manner === "click") return "Tạo tiếng tách bằng cách nhả nhanh điểm chặn của lưỡi khi phát âm " + ipa + ".";
        return "Điều chỉnh cách luồng hơi thoát ra khi phát âm " + ipa + ".";
      }
      default: return "Nghe mẫu và luyện lại âm " + ipa + " chậm, rõ.";
    }
  }

  function selectEnglishVoice(voices, language) {
    const available = Array.isArray(voices) ? voices : [];
    const target = String(language || "en-US").toLowerCase();
    const primary = target.split("-")[0];
    const exact = available.find(voice => String(voice.lang || "").toLowerCase() === target);
    if (exact) return exact;
    const sameLanguage = available.find(voice => String(voice.lang || "").toLowerCase().startsWith(primary + "-")
      || String(voice.lang || "").toLowerCase() === primary);
    if (sameLanguage) return sameLanguage;
    return primary === "en"
      ? available.find(voice => String(voice.lang || "").toLowerCase().startsWith("en")) || null
      : null;
  }

  function speakText(text, options, environment) {
    const settings = options && typeof options === "object" ? options : {};
    const host = environment || root;
    const synth = host && host.speechSynthesis;
    const Utterance = host && host.SpeechSynthesisUtterance;
    const phrase = String(text || "").trim();
    if (!phrase) return { ok: false, reason: "empty" };
    if (!synth || typeof synth.speak !== "function" || typeof Utterance !== "function") {
      return { ok: false, reason: "unsupported" };
    }
    try {
      const utterance = new Utterance(phrase);
      const language = String(settings.lang || "en-US");
      const requestedRate = Number(settings.rate);
      utterance.lang = language;
      utterance.rate = Number.isFinite(requestedRate) ? Math.min(1.15, Math.max(0.65, requestedRate)) : 0.88;
      utterance.pitch = 1;
      utterance.volume = 1;
      let voices = [];
      try { voices = typeof synth.getVoices === "function" ? synth.getVoices() : []; } catch (_) {}
      const voice = selectEnglishVoice(voices, language);
      if (voice) utterance.voice = voice;
      if (typeof settings.onStart === "function") utterance.onstart = settings.onStart;
      if (typeof settings.onEnd === "function") utterance.onend = settings.onEnd;
      if (typeof settings.onError === "function") {
        utterance.onerror = event => {
          const code = event && event.error;
          if (code === "canceled" || code === "interrupted") return;
          settings.onError(event || { error: "synthesis-failed" });
        };
      }
      // Avoid cancelling an idle synthesizer: iOS Safari can drop the first
      // utterance after an unnecessary cancel(). Cancel only an active queue.
      if (synth.speaking || synth.pending) {
        try { synth.cancel(); } catch (_) {}
      }
      synth.speak(utterance);
      if (synth.paused && typeof synth.resume === "function") synth.resume();
      return { ok: true, utterance, voice: voice || null };
    } catch (error) {
      if (typeof settings.onError === "function") settings.onError({ error: "synthesis-failed", cause: error });
      return { ok: false, reason: "synthesis-failed", error };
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

  const api = Object.freeze({ selectSupportedMimeType, extensionForMimeType, normalizeApiBase, shouldShowPronunciationScores, pronunciationHintVi, selectEnglishVoice, speakText });
  if (root) root.ELAAudioRecording = api;
  if (typeof module === "object" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : null);
