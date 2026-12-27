import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ExternalLink, Pause, Play, RotateCcw, Send, ShieldCheck, Square, Trash2, Volume2 } from "lucide-react";
import { VoiceButton } from "../components/VoiceButton";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { api } from "../lib/api";
import { SUPPORTED_LANGUAGES, t } from "../lib/i18n";
import { isSpeechRecognitionSupported, pauseSpeaking, resumeSpeaking, speakText, startListening, stopSpeaking } from "../lib/speech";
import type { AssistantResponse, LanguageCode, SourceReference, VoiceState } from "../types";

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  language: LanguageCode;
  citations?: SourceReference[];
  suggested_actions?: Array<{ label: string; route: string }>;
  verified?: boolean;
  detectedStyle?: string;
}

export const AssistantPage: React.FC = () => {
  const { settings, setLanguage, updateSettings } = useAccessibility();
  const lang = settings.language;

  const [messages, setMessages] = useState<ChatMessage[]>([
    { id: "welcome", role: "assistant", content: t(lang, "assistantWelcome"), language: lang, verified: true },
  ]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [voiceState, setVoiceState] = useState<VoiceState>("idle");
  const [errorBanner, setErrorBanner] = useState<string | null>(null);
  const [isPaused, setIsPaused] = useState(false);
  const lastAssistantTextRef = useRef<string>("");
  const listenerRef = useRef<{ stop: () => void; abort: () => void } | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);

  // Keep welcome message synchronized with active language when conversation hasn't started
  useEffect(() => {
    setMessages((prev) =>
      prev.length === 1 && prev[0].id === "welcome"
        ? [{ ...prev[0], content: t(lang, "assistantWelcome"), language: lang }]
        : prev
    );
  }, [lang]);

  const capabilitiesQuery = useQuery({
    queryKey: ["assistant-capabilities"],
    queryFn: () =>
      api.get<{
        llm: { provider: string; configured: boolean; note: string };
        bhashini: { configured: boolean; note: string };
      }>("/assistant/capabilities"),
  });

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: settings.reduced_motion ? "auto" : "smooth" });
  }, [messages, settings.reduced_motion]);

  useEffect(() => {
    return () => {
      listenerRef.current?.abort();
      stopSpeaking();
    };
  }, []);

  const readAloud = (text: string, speakLang: LanguageCode) => {
    lastAssistantTextRef.current = text;
    if (!settings.voice_enabled) return;
    setVoiceState("speaking");
    setIsPaused(false);
    const ok = speakText(text, speakLang, settings.speech_rate, {
      onEnd: () => setVoiceState("idle"),
      onError: () => setVoiceState("idle"),
    });
    if (!ok) setVoiceState("idle");
  };

  const sendMessage = async (text: string, source: "text" | "browser_stt" = "text") => {
    const trimmed = text.trim();
    if (!trimmed) return;
    setErrorBanner(null);
    setInput("");
    setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: "user", content: trimmed, language: lang }]);
    setVoiceState("processing");

    try {
      const endpoint = source === "browser_stt" ? "/assistant/voice" : "/assistant/chat";
      const res = await api.post<AssistantResponse>(
        endpoint,
        source === "browser_stt"
          ? { transcript: trimmed, language: lang, conversation_id: conversationId, audio_source: "browser_stt" }
          : { message: trimmed, language: lang, conversation_id: conversationId, guidance_mode: settings.guidance_mode }
      );
      setConversationId(res.conversation_id);
      const botMsg: ChatMessage = {
        id: `a-${Date.now()}`,
        role: "assistant",
        content: res.reply,
        language: res.intent.language,
        citations: res.citations,
        suggested_actions: res.suggested_actions,
        verified: res.verified,
        detectedStyle: res.intent.detected_input_style,
      };
      setMessages((prev) => [...prev, botMsg]);
      if (source === "browser_stt" || settings.guidance_mode === "voice") {
        readAloud(res.reply, res.intent.language);
      } else {
        lastAssistantTextRef.current = res.reply;
        setVoiceState("idle");
      }
    } catch (err) {
      setErrorBanner(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
      setVoiceState("error");
    }
  };

  const handleVoiceToggle = () => {
    if (voiceState === "listening") {
      listenerRef.current?.stop();
      setVoiceState("idle");
      return;
    }
    setErrorBanner(null);
    if (!isSpeechRecognitionSupported()) {
      setErrorBanner(t(lang, "voiceError"));
      setVoiceState("error");
      return;
    }
    setVoiceState("listening");
    listenerRef.current = startListening(lang, {
      onResult: (transcript) => void sendMessage(transcript, "browser_stt"),
      onError: (msg) => {
        setErrorBanner(msg);
        setVoiceState("error");
      },
      onEnd: () => setVoiceState((prev) => (prev === "listening" ? "idle" : prev)),
    });
  };

  const prompts = [t(lang, "prompt1"), t(lang, "prompt2"), t(lang, "prompt3")];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-navy">{t(lang, "assistantTitle")}</h1>
          <p className="text-sm text-slate-600 mt-1">{t(lang, "assistantSub")}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {SUPPORTED_LANGUAGES.map((l) => (
            <button
              key={l.code}
              type="button"
              onClick={() => setLanguage(l.code)}
              aria-pressed={lang === l.code}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold border min-h-[36px] ${
                lang === l.code ? "bg-navy text-white border-navy" : "bg-white text-navy border-navy-100"
              }`}
            >
              {l.nativeName}
            </button>
          ))}
        </div>
      </div>

      <div className="rounded-xl bg-white border border-navy-100 px-4 py-2.5 text-xs text-slate-600 flex flex-wrap items-center gap-x-4 gap-y-1">
        <span className="inline-flex items-center gap-1.5 font-semibold text-teal-700">
          <ShieldCheck className="h-4 w-4" aria-hidden="true" />
          {t(lang, "ragModeLabel")}
        </span>
        <span>
          {t(lang, "llmModeLabel")}{" "}
          <strong>{capabilitiesQuery.data?.llm.configured ? capabilitiesQuery.data.llm.provider : t(lang, "llmLocalTemplates")}</strong>
        </span>
        <span>
          {t(lang, "speechModeLabel")}{" "}
          <strong>{capabilitiesQuery.data?.bhashini.configured ? t(lang, "speechBhashini") : t(lang, "speechBrowserFallback")}</strong>
        </span>
      </div>

      <div className="grid lg:grid-cols-12 gap-5 items-start">
        <section aria-label={t(lang, "conversationTitle")} className="lg:col-span-8 card p-0 overflow-hidden flex flex-col min-h-[540px] max-h-[72vh]">
          <div className="flex items-center justify-between px-4 py-3 border-b border-navy-100 bg-surface">
            <span className="text-sm font-semibold text-navy">{t(lang, "conversationTitle")}</span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => lastAssistantTextRef.current && readAloud(lastAssistantTextRef.current, lang)}
                className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border border-navy-100 text-xs font-medium hover:bg-navy-50"
              >
                <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                {t(lang, "repeatResponse")}
              </button>
              {voiceState === "speaking" && (
                <>
                  <button
                    type="button"
                    onClick={() => {
                      if (isPaused) {
                        resumeSpeaking();
                        setIsPaused(false);
                      } else {
                        pauseSpeaking();
                        setIsPaused(true);
                      }
                    }}
                    className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border border-navy-100 text-xs font-medium"
                  >
                    {isPaused ? <Play className="h-3.5 w-3.5" /> : <Pause className="h-3.5 w-3.5" />}
                    {isPaused ? t(lang, "resumeSpeaking") : t(lang, "pauseSpeaking")}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      stopSpeaking();
                      setVoiceState("idle");
                    }}
                    className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs font-medium"
                  >
                    <Square className="h-3.5 w-3.5" />
                    {t(lang, "stopSpeaking")}
                  </button>
                </>
              )}
              <button
                type="button"
                onClick={() => {
                  stopSpeaking();
                  setMessages([{ id: "welcome", role: "assistant", content: t(lang, "assistantWelcome"), language: lang, verified: true }]);
                  setConversationId(undefined);
                }}
                aria-label={t(lang, "clearChat")}
                className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-white border border-navy-100 text-xs font-medium hover:bg-red-50 hover:text-red-700"
              >
                <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                {t(lang, "clearChat")}
              </button>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.map((msg) => (
              <div key={msg.id} className={`flex flex-col ${msg.role === "user" ? "items-end" : "items-start"}`}>
                <div
                  className={`max-w-[88%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-line ${
                    msg.role === "user" ? "bg-navy text-white rounded-br-sm" : "bg-surface border border-navy-100 text-navy rounded-bl-sm"
                  }`}
                >
                  {msg.content}
                  {msg.role === "assistant" && (
                    <div className="mt-2 pt-2 border-t border-slate-200/70 flex flex-wrap items-center gap-2 text-[11px]">
                      <button type="button" onClick={() => readAloud(msg.content, msg.language)} className="inline-flex items-center gap-1 text-teal font-semibold hover:underline">
                        <Volume2 className="h-3.5 w-3.5" aria-hidden="true" /> {t(lang, "listen")}
                      </button>
                      {msg.detectedStyle && <span className="text-slate-500">{t(lang, "detectedLabel")} {msg.detectedStyle}</span>}
                      {msg.verified === false && <span className="badge-sample">{t(lang, "unverifiedTopic")}</span>}
                    </div>
                  )}
                </div>

                {msg.citations && msg.citations.length > 0 && (
                  <div className="mt-2 max-w-[88%] space-y-1">
                    {msg.citations.map((c, idx) => (
                      <div key={idx} className="text-xs bg-teal-50/70 border border-teal-100 rounded-xl px-3 py-1.5 flex flex-wrap items-center gap-x-2">
                        <span className="font-semibold text-teal-800">{t(lang, "sourceLabel")}</span>
                        <span>{c.title}</span>
                        {c.last_verified_date && <span className="text-slate-500">({t(lang, "refChecked", { date: c.last_verified_date })})</span>}
                        {c.url && (
                          <a href={c.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-0.5 text-teal font-semibold hover:underline">
                            {t(lang, "officialPortal")} <ExternalLink className="h-3 w-3" />
                          </a>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {msg.suggested_actions && msg.suggested_actions.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-2">
                    {msg.suggested_actions.map((act) => (
                      <Link key={act.route} to={act.route} className="inline-flex items-center rounded-xl bg-white border border-teal px-3 py-1.5 text-xs font-semibold text-teal hover:bg-teal hover:text-white transition">
                        {act.label} →
                      </Link>
                    ))}
                  </div>
                )}
              </div>
            ))}
            <div ref={bottomRef} />
          </div>

          {errorBanner && <div role="alert" className="mx-4 mb-2 rounded-xl bg-amber-50 border border-amber-200 px-3 py-2 text-xs text-amber-900">{errorBanner}</div>}

          <form
            onSubmit={(e) => {
              e.preventDefault();
              void sendMessage(input, "text");
            }}
            className="border-t border-navy-100 p-3 bg-white flex gap-2"
          >
            <label htmlFor="assistant-input" className="sr-only">{t(lang, "assistantPlaceholder")}</label>
            <input
              id="assistant-input"
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={t(lang, "assistantPlaceholder")}
              className="input-field flex-1"
            />
            <button type="submit" disabled={!input.trim() || voiceState === "processing"} className="btn-primary shrink-0">
              <Send className="h-4 w-4" aria-hidden="true" />
              <span className="hidden sm:inline">{t(lang, "sendMessage")}</span>
            </button>
          </form>
        </section>

        <aside className="lg:col-span-4 space-y-4">
          <div className="card p-6 flex flex-col items-center gap-5">
            <h2 className="font-bold text-navy text-base">{t(lang, "voiceControlTitle")}</h2>
            <VoiceButton state={voiceState} language={lang} onToggle={handleVoiceToggle} onStopSpeaking={() => { stopSpeaking(); setVoiceState("idle"); }} />
            <div className="w-full pt-3 border-t border-slate-100 space-y-2">
              <label htmlFor="assistant-speed" className="block text-xs font-semibold text-navy">
                {t(lang, "speechSpeed")}: {settings.speech_rate.toFixed(2)}×
              </label>
              <input id="assistant-speed" type="range" min={0.6} max={1.5} step={0.1} value={settings.speech_rate} onChange={(e) => void updateSettings({ speech_rate: Number(e.target.value) })} className="w-full accent-teal" />
            </div>
          </div>
          <div className="card space-y-3">
            <h2 className="font-bold text-navy text-sm">{t(lang, "tryAsking")}</h2>
            <div className="space-y-2">
              {prompts.map((prompt) => (
                <button key={prompt} type="button" onClick={() => void sendMessage(prompt, "text")} className="w-full text-left p-3 rounded-xl bg-surface hover:bg-teal-50 border border-transparent hover:border-teal-100 text-xs font-medium text-navy transition">
                  “{prompt}”
                </button>
              ))}
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
};
