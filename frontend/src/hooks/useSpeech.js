import { useCallback, useEffect, useRef, useState } from "react";

const LANGUAGE_CODES = { en: "en-IN", hi: "hi-IN", kn: "kn-IN" };

export function useSpeech({ language = "en", onTranscript, onError }) {
  const recognitionRef = useRef(null);
  const [supported, setSupported] = useState(false);
  const [listening, setListening] = useState(false);

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    setSupported(Boolean(SpeechRecognition));
    return () => {
      try { recognitionRef.current?.abort(); } catch { /* no-op */ }
    };
  }, []);

  const start = useCallback(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      onError?.("Speech recognition is not available in this browser. Type your request below.");
      return;
    }
    try {
      const recognition = new SpeechRecognition();
      recognition.lang = LANGUAGE_CODES[language] || "en-IN";
      recognition.interimResults = true;
      recognition.continuous = false;
      recognition.maxAlternatives = 1;
      recognition.onstart = () => setListening(true);
      recognition.onresult = (event) => {
        const text = Array.from(event.results).map((result) => result[0]?.transcript || "").join(" ").trim();
        if (text) onTranscript?.(text, event.results[event.results.length - 1].isFinal);
      };
      recognition.onerror = (event) => {
        setListening(false);
        onError?.(event.error === "not-allowed" ? "Microphone permission was blocked. You can type instead." : `Microphone: ${event.error}`);
      };
      recognition.onend = () => setListening(false);
      recognitionRef.current = recognition;
      recognition.start();
    } catch (error) {
      setListening(false);
      onError?.(error.message || "Could not start the microphone.");
    }
  }, [language, onTranscript, onError]);

  const stop = useCallback(() => {
    try { recognitionRef.current?.stop(); } catch { /* no-op */ }
    setListening(false);
  }, []);

  return { supported, listening, start, stop };
}

export function speak(text, language = "en") {
  if (!("speechSynthesis" in window) || !text) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = LANGUAGE_CODES[language] || "en-IN";
  utterance.rate = 1;
  window.speechSynthesis.speak(utterance);
}
