import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowLeft, ArrowRight, Check, Contrast, Languages, Mic, SlidersHorizontal } from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { SUPPORTED_LANGUAGES, t } from "../lib/i18n";
import type { GuidanceMode } from "../types";

export const OnboardingPage: React.FC = () => {
  const { settings, updateSettings } = useAccessibility();
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const lang = settings.language;

  const steps = [
    { title: t(lang, "onboardStepLang"), icon: Languages },
    { title: t(lang, "onboardStepMode"), icon: Mic },
    { title: t(lang, "onboardStepDisplay"), icon: Contrast },
    { title: t(lang, "onboardStepVoice"), icon: SlidersHorizontal },
  ];

  const handleFinish = async () => {
    if (user) {
      try {
        await api.patch("/user/profile", { onboarding_completed: true, preferred_language: settings.language });
        await refreshUser();
      } catch {
        // continue
      }
    }
    navigate("/dashboard");
  };

  return (
    <div className="min-h-screen bg-surface text-navy flex flex-col items-center justify-center p-4 sm:p-6">
      <div className="w-full max-w-2xl card p-6 sm:p-8 shadow-elevated space-y-6">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <img src="/icon.svg" alt="" className="h-9 w-9 rounded-xl" />
            <div>
              <h1 className="text-xl font-bold text-navy">{t(lang, "onboardTitle")}</h1>
              <p className="text-xs text-slate-600">
                {t(lang, "onboardStepOf", { current: step + 1, total: steps.length, title: steps[step].title })}
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => navigate("/dashboard")}
            className="text-sm font-medium text-teal hover:underline min-h-[40px] px-2"
          >
            {t(lang, "skipOnboarding")}
          </button>
        </div>

        <div className="grid grid-cols-4 gap-2">
          {steps.map((_s, idx) => (
            <div key={idx} className={`h-2 rounded-full transition ${idx <= step ? "bg-teal" : "bg-slate-200"}`} />
          ))}
        </div>

        {step === 0 && (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold">{t(lang, "onboardLangTitle")}</h2>
            <p className="text-sm text-slate-600">{t(lang, "onboardLangSub")}</p>
            <div className="grid sm:grid-cols-3 gap-3">
              {SUPPORTED_LANGUAGES.map((l) => (
                <button
                  key={l.code}
                  type="button"
                  onClick={() => void updateSettings({ language: l.code })}
                  aria-pressed={settings.language === l.code}
                  className={`p-5 rounded-2xl border-2 text-left transition min-h-[88px] ${
                    settings.language === l.code
                      ? "border-teal bg-teal-50 text-navy"
                      : "border-navy-100 bg-white hover:border-teal/50"
                  }`}
                >
                  <span className="block text-xl font-bold">{l.nativeName}</span>
                  <span className="block text-xs text-slate-600 mt-1">{l.name}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {step === 1 && (
          <div className="space-y-4">
            <h2 className="text-lg font-semibold">{t(lang, "onboardModeTitle")}</h2>
            <p className="text-sm text-slate-600">{t(lang, "onboardModeSub")}</p>
            <div className="grid sm:grid-cols-3 gap-3">
              {[
                { id: "both", label: t(lang, "modeBoth"), desc: t(lang, "modeBothDesc") },
                { id: "voice", label: t(lang, "modeVoice"), desc: t(lang, "modeVoiceDesc") },
                { id: "text", label: t(lang, "modeText"), desc: t(lang, "modeTextDesc") },
              ].map((opt) => (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() =>
                    void updateSettings({
                      interaction_mode: opt.id as "voice" | "text" | "both",
                      voice_enabled: opt.id !== "text",
                    })
                  }
                  aria-pressed={settings.interaction_mode === opt.id}
                  className={`p-4 rounded-2xl border-2 text-left transition min-h-[96px] ${
                    settings.interaction_mode === opt.id
                      ? "border-teal bg-teal-50"
                      : "border-navy-100 bg-white hover:border-teal/50"
                  }`}
                >
                  <span className="block font-semibold text-navy">{opt.label}</span>
                  <span className="block text-xs text-slate-600 mt-1">{opt.desc}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-5">
            <h2 className="text-lg font-semibold">{t(lang, "displayComfortTitle")}</h2>
            <div>
              <label htmlFor="onboard-text-scale" className="block text-sm font-semibold mb-2">
                {t(lang, "textSize")}: {Math.round(settings.text_scale * 100)}%
              </label>
              <input
                id="onboard-text-scale"
                type="range"
                min={0.9}
                max={1.45}
                step={0.05}
                value={settings.text_scale}
                onChange={(e) => void updateSettings({ text_scale: Number(e.target.value) })}
                className="w-full accent-teal"
              />
            </div>
            <div className="grid sm:grid-cols-2 gap-3">
              <label className="flex items-center justify-between p-4 rounded-xl border border-navy-100 cursor-pointer min-h-[56px]">
                <span className="font-medium text-sm">{t(lang, "highContrast")}</span>
                <input
                  type="checkbox"
                  checked={settings.high_contrast}
                  onChange={(e) => void updateSettings({ high_contrast: e.target.checked })}
                  className="h-5 w-5 accent-teal"
                />
              </label>
              <label className="flex items-center justify-between p-4 rounded-xl border border-navy-100 cursor-pointer min-h-[56px]">
                <span className="font-medium text-sm">{t(lang, "reducedMotion")}</span>
                <input
                  type="checkbox"
                  checked={settings.reduced_motion}
                  onChange={(e) => void updateSettings({ reduced_motion: e.target.checked })}
                  className="h-5 w-5 accent-teal"
                />
              </label>
              <label className="flex items-center justify-between p-4 rounded-xl border border-navy-100 cursor-pointer min-h-[56px] sm:col-span-2">
                <div>
                  <span className="font-medium text-sm block">{t(lang, "simplifiedUi")}</span>
                  <span className="text-xs text-slate-600">{t(lang, "simplifiedUiDesc")}</span>
                </div>
                <input
                  type="checkbox"
                  checked={settings.simplified_ui}
                  onChange={(e) => void updateSettings({ simplified_ui: e.target.checked })}
                  className="h-5 w-5 accent-teal"
                />
              </label>
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-5">
            <h2 className="text-lg font-semibold">{t(lang, "voiceGuidanceTitle")}</h2>
            <div>
              <label htmlFor="onboard-speech-rate" className="block text-sm font-semibold mb-2">
                {t(lang, "speechSpeed")}: {settings.speech_rate.toFixed(2)}×
              </label>
              <input
                id="onboard-speech-rate"
                type="range"
                min={0.6}
                max={1.4}
                step={0.1}
                value={settings.speech_rate}
                onChange={(e) => void updateSettings({ speech_rate: Number(e.target.value) })}
                className="w-full accent-teal"
              />
            </div>
            <div className="grid sm:grid-cols-2 gap-3">
              {(
                [
                  ["simple", t(lang, "guideSimple"), t(lang, "guideSimpleDesc")],
                  ["detailed", t(lang, "guideDetailed"), t(lang, "guideDetailedDesc")],
                  ["visual", t(lang, "guideVisual"), t(lang, "guideVisualDesc")],
                  ["voice", t(lang, "guideVoice"), t(lang, "guideVoiceDesc")],
                ] as Array<[GuidanceMode, string, string]>
              ).map(([mode, title, desc]) => (
                <button
                  key={mode}
                  type="button"
                  onClick={() => void updateSettings({ guidance_mode: mode })}
                  aria-pressed={settings.guidance_mode === mode}
                  className={`p-4 rounded-xl border-2 text-left transition ${
                    settings.guidance_mode === mode ? "border-teal bg-teal-50" : "border-navy-100 bg-white"
                  }`}
                >
                  <span className="font-semibold text-sm block">{title}</span>
                  <span className="text-xs text-slate-600">{desc}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="flex items-center justify-between pt-4 border-t border-slate-100">
          <button
            type="button"
            disabled={step === 0}
            onClick={() => setStep((s) => Math.max(0, s - 1))}
            className="btn-secondary"
          >
            <ArrowLeft className="h-4 w-4" aria-hidden="true" />
            {t(lang, "back")}
          </button>

          {step < steps.length - 1 ? (
            <button type="button" onClick={() => setStep((s) => s + 1)} className="btn-teal">
              {t(lang, "next")}
              <ArrowRight className="h-4 w-4" aria-hidden="true" />
            </button>
          ) : (
            <button type="button" onClick={() => void handleFinish()} className="btn-primary">
              <Check className="h-4 w-4" aria-hidden="true" />
              {t(lang, "finish")}
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
