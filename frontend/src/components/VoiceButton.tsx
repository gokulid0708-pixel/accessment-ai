import React from "react";
import { Loader2, Mic, MicOff, Square, Volume2 } from "lucide-react";
import type { LanguageCode, VoiceState } from "../types";
import { t } from "../lib/i18n";

interface VoiceButtonProps {
  state: VoiceState;
  language: LanguageCode;
  onToggle: () => void;
  onStopSpeaking?: () => void;
  size?: "md" | "lg";
}

export const VoiceButton: React.FC<VoiceButtonProps> = ({
  state,
  language,
  onToggle,
  onStopSpeaking,
  size = "lg",
}) => {
  const isListening = state === "listening";
  const isProcessing = state === "processing";
  const isSpeaking = state === "speaking";
  const isError = state === "error";

  const statusText = {
    idle: t(language, "voiceIdle"),
    listening: t(language, "voiceListening"),
    processing: t(language, "voiceProcessing"),
    speaking: t(language, "voiceSpeaking"),
    error: t(language, "voiceError"),
  }[state];

  const dim = size === "lg" ? "h-24 w-24" : "h-14 w-14";

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative flex items-center justify-center">
        {isListening && (
          <span
            aria-hidden="true"
            className="absolute inset-0 rounded-full bg-red-500/25 animate-ping"
          />
        )}
        <button
          type="button"
          onClick={isSpeaking && onStopSpeaking ? onStopSpeaking : onToggle}
          disabled={isProcessing}
          aria-pressed={isListening}
          aria-label={statusText}
          className={`relative inline-flex items-center justify-center rounded-full shadow-elevated transition focus-visible:outline-offset-4 ${dim} ${
            isListening
              ? "bg-red-600 text-white hover:bg-red-700"
              : isProcessing
                ? "bg-navy-600 text-white cursor-wait"
                : isSpeaking
                  ? "bg-accent text-navy hover:bg-amber-400"
                  : isError
                    ? "bg-slate-600 text-white hover:bg-slate-700"
                    : "bg-teal text-white hover:bg-teal-700"
          }`}
        >
          {isProcessing ? (
            <Loader2 className={size === "lg" ? "h-10 w-10 animate-spin" : "h-6 w-6 animate-spin"} />
          ) : isListening ? (
            <Square className={size === "lg" ? "h-9 w-9 fill-current" : "h-5 w-5 fill-current"} />
          ) : isSpeaking ? (
            <Volume2 className={size === "lg" ? "h-10 w-10" : "h-6 w-6"} />
          ) : isError ? (
            <MicOff className={size === "lg" ? "h-10 w-10" : "h-6 w-6"} />
          ) : (
            <Mic className={size === "lg" ? "h-10 w-10" : "h-6 w-6"} />
          )}
        </button>
      </div>
      <div
        role="status"
        aria-live="polite"
        className={`text-sm font-medium text-center px-3 py-1 rounded-full ${
          isListening
            ? "bg-red-50 text-red-700 border border-red-200"
            : isSpeaking
              ? "bg-accent-50 text-accent-700 border border-accent-100"
              : isError
                ? "bg-slate-100 text-slate-700"
                : "text-slate-600"
        }`}
      >
        {statusText}
      </div>
    </div>
  );
};
