import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, HelpCircle, LifeBuoy, Lock, RotateCcw, Send, SlidersHorizontal, UserCircle2 } from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { SUPPORTED_LANGUAGES, t } from "../lib/i18n";
import type { DocumentRecord, GuidanceMode, LanguageCode, SupportRequestItem } from "../types";

export const AccessibilitySettingsPage: React.FC = () => {
  const { settings, updateSettings, resetSettings } = useAccessibility();
  const [savedToast, setSavedToast] = useState(false);
  const lang = settings.language;

  const update = async (patch: Parameters<typeof updateSettings>[0]) => {
    await updateSettings(patch);
    setSavedToast(true);
    window.setTimeout(() => setSavedToast(false), 1800);
  };

  const guideModes: Array<[GuidanceMode, string]> = [
    ["simple", t(lang, "guideSimple")],
    ["detailed", t(lang, "guideDetailed")],
    ["visual", t(lang, "guideVisual")],
    ["voice", t(lang, "guideVoice")],
  ];

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy flex items-center gap-2">
            <SlidersHorizontal className="h-6 w-6 text-teal" /> {t(lang, "settingsTitle")}
          </h1>
          <p className="text-sm text-slate-600 mt-1">{t(lang, "settingsSub")}</p>
        </div>
        <button type="button" onClick={resetSettings} className="btn-secondary !py-2 !min-h-[38px]">
          <RotateCcw className="h-4 w-4" /> {t(lang, "resetDefaults")}
        </button>
      </div>

      {savedToast && <div role="status" className="rounded-xl bg-teal-50 border border-teal-100 px-3 py-2 text-xs font-semibold text-teal-800">{t(lang, "prefsUpdated")}</div>}

      <section className="card space-y-3">
        <h2 className="font-bold text-navy">{t(lang, "languagePrefTitle")}</h2>
        <div className="grid sm:grid-cols-3 gap-3">
          {SUPPORTED_LANGUAGES.map((l) => (
            <button key={l.code} type="button" onClick={() => void update({ language: l.code })} aria-pressed={lang === l.code} className={`p-4 rounded-xl border-2 text-left transition ${lang === l.code ? "border-teal bg-teal-50" : "border-navy-100 bg-white"}`}>
              <span className="block font-bold text-lg text-navy">{l.nativeName}</span>
              <span className="block text-xs text-slate-600">{l.name}</span>
            </button>
          ))}
        </div>
      </section>

      <section className="card space-y-5">
        <h2 className="font-bold text-navy">{t(lang, "visualComfortTitle")}</h2>
        <div>
          <label htmlFor="settings-text-scale" className="block text-sm font-semibold mb-1.5">
            {t(lang, "textSize")}: {Math.round(settings.text_scale * 100)}%
          </label>
          <input id="settings-text-scale" type="range" min={0.85} max={1.6} step={0.05} value={settings.text_scale} onChange={(e) => void update({ text_scale: Number(e.target.value) })} className="w-full accent-teal" />
        </div>
        <div className="grid sm:grid-cols-2 gap-3">
          {[
            { key: "high_contrast", label: t(lang, "highContrast"), desc: t(lang, "highContrastDesc") },
            { key: "reduced_motion", label: t(lang, "reducedMotion"), desc: t(lang, "reducedMotionDesc") },
            { key: "simplified_ui", label: t(lang, "simplifiedUi"), desc: t(lang, "simplifiedUiDesc") },
            { key: "captions_enabled", label: t(lang, "captionsTitle"), desc: t(lang, "captionsDesc") },
          ].map((item) => (
            <label key={item.key} className="flex items-start justify-between gap-3 p-4 rounded-xl bg-surface cursor-pointer">
              <div>
                <span className="font-semibold text-sm text-navy block">{item.label}</span>
                <span className="text-xs text-slate-600">{item.desc}</span>
              </div>
              <input type="checkbox" checked={Boolean(settings[item.key as keyof typeof settings])} onChange={(e) => void update({ [item.key]: e.target.checked })} className="h-5 w-5 accent-teal shrink-0 mt-0.5" />
            </label>
          ))}
        </div>
      </section>

      <section className="card space-y-4">
        <h2 className="font-bold text-navy">{t(lang, "voiceConfidenceTitle")}</h2>
        <div>
          <label htmlFor="settings-speech-rate" className="block text-sm font-semibold mb-1.5">
            {t(lang, "speechSpeed")}: {settings.speech_rate.toFixed(2)}×
          </label>
          <input id="settings-speech-rate" type="range" min={0.5} max={1.75} step={0.1} value={settings.speech_rate} onChange={(e) => void update({ speech_rate: Number(e.target.value) })} className="w-full accent-teal" />
        </div>
        <div className="grid sm:grid-cols-2 gap-3">
          {guideModes.map(([mode, label]) => (
            <button key={mode} type="button" onClick={() => void update({ guidance_mode: mode })} aria-pressed={settings.guidance_mode === mode} className={`p-3 rounded-xl border-2 text-left text-sm font-semibold ${settings.guidance_mode === mode ? "border-teal bg-teal-50 text-navy" : "border-navy-100 bg-white text-slate-700"}`}>
              {label}
            </button>
          ))}
        </div>
      </section>
    </div>
  );
};

export const ProfilePage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [msg, setMsg] = useState<string | null>(null);

  if (!user) {
    return (
      <div className="card max-w-lg mx-auto text-center py-10 space-y-3">
        <Lock className="h-8 w-8 text-teal mx-auto" />
        <h1 className="text-xl font-bold text-navy">{t(lang, "profileTitle")}</h1>
        <Link to="/login" className="btn-primary inline-flex">{t(lang, "signIn")}</Link>
      </div>
    );
  }

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.patch("/user/profile", { full_name: fullName, phone: phone || undefined });
    await refreshUser();
    setMsg(t(lang, "profileSaved"));
  };

  return (
    <div className="max-w-2xl space-y-5">
      <h1 className="text-2xl font-bold text-navy flex items-center gap-2"><UserCircle2 className="h-6 w-6 text-teal" /> {t(lang, "profileTitle")}</h1>
      <form onSubmit={handleSave} className="card space-y-4">
        {msg && <div role="status" className="rounded-xl bg-teal-50 p-3 text-sm text-teal-800">{msg}</div>}
        <div>
          <label htmlFor="prof-name" className="block text-sm font-semibold mb-1">{t(lang, "labelFullName")}</label>
          <input id="prof-name" value={fullName} onChange={(e) => setFullName(e.target.value)} className="input-field" />
        </div>
        <div>
          <label htmlFor="prof-email" className="block text-sm font-semibold mb-1">{t(lang, "emailReadOnly")}</label>
          <input id="prof-email" value={user.email} disabled className="input-field bg-slate-100" />
        </div>
        <div>
          <label htmlFor="prof-phone" className="block text-sm font-semibold mb-1">{t(lang, "labelPhoneOptional")}</label>
          <input id="prof-phone" value={phone} onChange={(e) => setPhone(e.target.value)} className="input-field" />
        </div>
        <button type="submit" className="btn-primary">{t(lang, "saveProfileBtn")}</button>
      </form>
    </div>
  );
};

export const HelpCentrePage: React.FC = () => {
  const { settings } = useAccessibility();
  const lang = settings.language;
  return (
    <div className="space-y-6 max-w-4xl">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy flex items-center gap-2"><HelpCircle className="h-6 w-6 text-teal" /> {t(lang, "helpTitle")}</h1>
          <p className="text-sm text-slate-600 mt-1">{t(lang, "helpSub")}</p>
        </div>
        <Link to="/support/request" className="btn-teal"><LifeBuoy className="h-4 w-4" /> {t(lang, "requestHelpBtn")}</Link>
      </div>
      <div className="grid sm:grid-cols-2 gap-4">
        {[
          { q: t(lang, "faq1Q"), a: t(lang, "faq1A") },
          { q: t(lang, "faq2Q"), a: t(lang, "faq2A") },
          { q: t(lang, "faq3Q"), a: t(lang, "faq3A") },
          { q: t(lang, "faq4Q"), a: t(lang, "faq4A") },
        ].map((faq) => (
          <div key={faq.q} className="card space-y-1.5">
            <h2 className="font-bold text-navy text-sm">{faq.q}</h2>
            <p className="text-sm text-slate-600">{faq.a}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export const SupportRequestPage: React.FC = () => {
  const { user } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const qc = useQueryClient();
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");
  const [preferredLanguage, setPreferredLanguage] = useState<LanguageCode>(settings.language);
  const [contactPreference, setContactPreference] = useState<"in_app" | "email" | "phone">("in_app");
  const [selectedDocs, setSelectedDocs] = useState<string[]>([]);
  const [consentGiven, setConsentGiven] = useState(false);
  const [submittedMsg, setSubmittedMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const docsQuery = useQuery({
    queryKey: ["support-docs", user?.id],
    queryFn: () => api.get<{ documents: DocumentRecord[] }>("/documents"),
    enabled: Boolean(user),
  });

  const reqQuery = useQuery({
    queryKey: ["support-reqs", user?.id],
    queryFn: () => api.get<{ requests: SupportRequestItem[] }>("/support/requests"),
    enabled: Boolean(user),
  });

  if (!user) {
    return (
      <div className="card max-w-lg mx-auto text-center py-10 space-y-3">
        <Lock className="h-8 w-8 text-teal mx-auto" />
        <h1 className="text-xl font-bold text-navy">{t(lang, "supportReqTitle")}</h1>
        <p className="text-sm text-slate-600">{t(lang, "supportReqSignInHint")}</p>
        <Link to="/login" className="btn-primary inline-flex">{t(lang, "signIn")}</Link>
      </div>
    );
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setSubmittedMsg(null);
    try {
      await api.post("/support/requests", {
        subject,
        description,
        preferred_language: preferredLanguage,
        contact_preference: contactPreference,
        consent_share_document_ids: selectedDocs,
        share_consent_given: consentGiven,
      });
      setSubject("");
      setDescription("");
      setSelectedDocs([]);
      setConsentGiven(false);
      setSubmittedMsg(t(lang, "supportSavedMsg"));
      await qc.invalidateQueries({ queryKey: ["support-reqs"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
    }
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <h1 className="text-2xl font-bold text-navy">{t(lang, "supportReqTitle")}</h1>
      {submittedMsg && <div role="status" className="rounded-xl bg-teal-50 border border-teal-100 p-3 text-sm text-teal-800 flex gap-2"><CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" /> {submittedMsg}</div>}
      {errorMsg && <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">{errorMsg}</div>}

      <form onSubmit={handleSubmit} className="card space-y-4">
        <div>
          <label htmlFor="sup-subject" className="block text-sm font-semibold mb-1">{t(lang, "labelSubject")}</label>
          <input id="sup-subject" required value={subject} onChange={(e) => setSubject(e.target.value)} className="input-field" placeholder={t(lang, "subjectPlaceholder")} />
        </div>
        <div>
          <label htmlFor="sup-desc" className="block text-sm font-semibold mb-1">{t(lang, "labelHowHelp")}</label>
          <textarea id="sup-desc" required rows={4} minLength={10} value={description} onChange={(e) => setDescription(e.target.value)} className="input-field" />
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label htmlFor="sup-lang" className="block text-sm font-semibold mb-1">{t(lang, "labelPreferredLang")}</label>
            <select id="sup-lang" value={preferredLanguage} onChange={(e) => setPreferredLanguage(e.target.value as LanguageCode)} className="input-field">
              {SUPPORTED_LANGUAGES.map((l) => <option key={l.code} value={l.code}>{l.nativeName}</option>)}
            </select>
          </div>
          <div>
            <label htmlFor="sup-contact" className="block text-sm font-semibold mb-1">{t(lang, "labelContactPref")}</label>
            <select id="sup-contact" value={contactPreference} onChange={(e) => setContactPreference(e.target.value as "in_app" | "email" | "phone")} className="input-field">
              <option value="in_app">{t(lang, "contactInApp")}</option>
              <option value="email">{t(lang, "contactEmail")}</option>
              <option value="phone">{t(lang, "contactPhone")}</option>
            </select>
          </div>
        </div>

        {(docsQuery.data?.documents || []).length > 0 && (
          <div className="p-4 rounded-xl bg-surface space-y-2">
            <p className="text-xs font-bold text-navy">{t(lang, "optionalShareDocs")}</p>
            {docsQuery.data!.documents.map((doc) => (
              <label key={doc.id} className="flex items-center gap-2 text-xs">
                <input type="checkbox" checked={selectedDocs.includes(doc.id)} onChange={(e) => setSelectedDocs((prev) => (e.target.checked ? [...prev, doc.id] : prev.filter((id) => id !== doc.id)))} />
                <span>{doc.original_filename}</span>
              </label>
            ))}
            {selectedDocs.length > 0 && (
              <label className="flex items-center gap-2 text-xs font-semibold text-teal pt-1">
                <input type="checkbox" checked={consentGiven} onChange={(e) => setConsentGiven(e.target.checked)} />
                <span>{t(lang, "shareConsentLabel")}</span>
              </label>
            )}
          </div>
        )}

        <button type="submit" className="btn-teal"><Send className="h-4 w-4" /> {t(lang, "submitSupportBtn")}</button>
      </form>

      {(reqQuery.data?.requests || []).length > 0 && (
        <section className="card space-y-3">
          <h2 className="font-bold text-navy text-base">{t(lang, "previousRequestsTitle")}</h2>
          {reqQuery.data!.requests.map((r) => (
            <div key={r.id} className="p-3 rounded-xl bg-surface text-xs space-y-0.5">
              <p className="font-bold text-navy">{r.subject} <span className="ml-2 badge-sample">{r.status}</span></p>
              <p className="text-slate-600">{r.description}</p>
            </div>
          ))}
        </section>
      )}
    </div>
  );
};
