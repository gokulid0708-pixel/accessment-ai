import type { LanguageCode } from "../types";
import { getBcp47 } from "./i18n";

interface SpeechRecognitionAlternativeLike {
  transcript: string;
  confidence?: number;
}

interface SpeechRecognitionResultLike {
  isFinal?: boolean;
  length: number;
  [index: number]: SpeechRecognitionAlternativeLike;
}

interface SpeechRecognitionEventLike {
  resultIndex?: number;
  results: ArrayLike<SpeechRecognitionResultLike>;
}

interface SpeechRecognitionLike {
  lang: string;
  interimResults: boolean;
  maxAlternatives: number;
  continuous: boolean;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort?: () => void;
}

type SpeechRecognitionCtor = new () => SpeechRecognitionLike;

function getRecognitionCtor(): SpeechRecognitionCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as unknown as {
    SpeechRecognition?: SpeechRecognitionCtor;
    webkitSpeechRecognition?: SpeechRecognitionCtor;
  };
  return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

export function isSpeechRecognitionSupported(): boolean {
  return Boolean(getRecognitionCtor());
}

export function isSpeechSynthesisSupported(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}

/** Pick the highest-signal alternative from SpeechRecognition (prefers digits & higher confidence). */
function pickBestAlternative(result: SpeechRecognitionResultLike): { transcript: string; confidence?: number } {
  let best: SpeechRecognitionAlternativeLike = result[0] || { transcript: "" };
  let bestScore = -1;
  for (let i = 0; i < (result.length || 1); i++) {
    const alt = result[i];
    if (!alt?.transcript) continue;
    const digitBonus = /\d/.test(alt.transcript) ? 0.08 : 0;
    const conf = typeof alt.confidence === "number" && alt.confidence > 0 ? alt.confidence : 0.7 - i * 0.05;
    const score = conf + digitBonus;
    if (score > bestScore) {
      bestScore = score;
      best = alt;
    }
  }
  return { transcript: (best.transcript || "").trim(), confidence: best.confidence };
}

export interface ListenCallbacks {
  onResult: (transcript: string, meta?: { confidence?: number; durationMs: number }) => void;
  onInterim?: (interimText: string) => void;
  onError: (message: string) => void;
  onEnd: () => void;
}

export function startListening(
  language: LanguageCode,
  callbacks: ListenCallbacks,
  options?: { continuous?: boolean }
): { stop: () => void; abort: () => void } | null {
  const Ctor = getRecognitionCtor();
  if (!Ctor) {
    callbacks.onError(
      "Voice recognition is not supported in this browser. Please use Google Chrome or Microsoft Edge, or type your details below."
    );
    return null;
  }

  const startedAt = typeof performance !== "undefined" ? performance.now() : Date.now();
  const recognition = new Ctor();
  recognition.lang = getBcp47(language);
  recognition.interimResults = true; // Instant live caption feedback while speaking
  recognition.maxAlternatives = 3; // Better accuracy for Indian accents & mixed numbers
  recognition.continuous = Boolean(options?.continuous);

  let deliveredFinal = false;

  recognition.onresult = (event) => {
    const startIdx = event.resultIndex ?? 0;
    let interimBuffer = "";
    for (let i = startIdx; i < event.results.length; i++) {
      const res = event.results[i];
      const best = pickBestAlternative(res);
      if (res.isFinal) {
        if (best.transcript) {
          deliveredFinal = true;
          const now = typeof performance !== "undefined" ? performance.now() : Date.now();
          callbacks.onResult(best.transcript, {
            confidence: best.confidence,
            durationMs: Math.round(now - startedAt),
          });
        }
      } else {
        interimBuffer += `${best.transcript} `;
      }
    }
    if (interimBuffer.trim() && callbacks.onInterim) {
      callbacks.onInterim(interimBuffer.trim());
    }
  };

  recognition.onerror = (event) => {
    const msg =
      event.error === "not-allowed" || event.error === "service-not-allowed"
        ? "Microphone permission was denied. Please allow microphone access in your browser address bar, or type your details below."
        : event.error === "no-speech"
          ? "No speech was detected. Tap Speak and speak clearly closer to your microphone."
          : event.error === "network"
            ? "Browser speech service could not reach the network. Check your internet connection or use text input."
            : event.error === "aborted"
              ? ""
              : `Voice input error (${event.error}). You can continue with text input.`;
    if (msg) callbacks.onError(msg);
  };

  recognition.onend = () => {
    callbacks.onEnd();
    if (!deliveredFinal && callbacks.onInterim) {
      callbacks.onInterim("");
    }
  };

  try {
    recognition.start();
    return {
      stop: () => {
        try {
          recognition.stop();
        } catch {
          // ignore
        }
      },
      abort: () => {
        try {
          if (recognition.abort) recognition.abort();
          else recognition.stop();
        } catch {
          // ignore
        }
      },
    };
  } catch {
    callbacks.onError("Could not initialize the microphone. Ensure no other tab is locking it, or use text input.");
    return null;
  }
}

export function speakText(
  text: string,
  language: LanguageCode,
  rate: number,
  callbacks?: { onEnd?: () => void; onError?: () => void }
): boolean {
  if (!isSpeechSynthesisSupported()) {
    callbacks?.onError?.();
    return false;
  }
  try {
    window.speechSynthesis.cancel();
    const cleaned = text.replace(/\*\*/g, "").replace(/[#_]/g, "");
    const utterance = new SpeechSynthesisUtterance(cleaned);
    utterance.lang = getBcp47(language);
    utterance.rate = Math.min(1.75, Math.max(0.5, rate));
    const voices = window.speechSynthesis.getVoices();
    const match = voices.find((v) => v.lang.toLowerCase().startsWith(language));
    if (match) utterance.voice = match;
    utterance.onend = () => callbacks?.onEnd?.();
    utterance.onerror = () => callbacks?.onError?.();
    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    callbacks?.onError?.();
    return false;
  }
}

export function stopSpeaking(): void {
  if (isSpeechSynthesisSupported()) {
    window.speechSynthesis.cancel();
  }
}

export function pauseSpeaking(): void {
  if (isSpeechSynthesisSupported()) {
    window.speechSynthesis.pause();
  }
}

export function resumeSpeaking(): void {
  if (isSpeechSynthesisSupported()) {
    window.speechSynthesis.resume();
  }
}
