import React, { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  Building2,
  Check,
  CheckCircle2,
  Clock,
  Download,
  ExternalLink,
  FileCheck,
  HelpCircle,
  Mic,
  Save,
  ShieldAlert,
  Sparkles,
  Square,
  Undo2,
  Volume2,
} from "lucide-react";
import { UniversalNavigator } from "../components/UniversalNavigator";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { pickText, SUPPORTED_LANGUAGES, t } from "../lib/i18n";
import { speakText, startListening } from "../lib/speech";
import type { FormDraft, FormTemplate } from "../types";

interface FieldMeta {
  value: string | number;
  display: string;
  confidence: number;
  source: string;
  mapped: boolean;
  is_overwrite?: boolean;
  previous_value?: string | number | null;
  needs_confirmation?: boolean;
  reason?: string | null;
}

interface ConfirmationItem {
  field: string;
  proposed_value: string | number;
  display_value: string;
  previous_value?: string | number | null;
  confidence: number;
  reason: string;
}

interface ExtractResponse {
  extracted_fields: Record<string, string | number>;
  display_values: Record<string, string>;
  field_metadata: Record<string, FieldMeta>;
  confirmation_required: ConfirmationItem[];
  detected_languages: string[];
  is_correction: boolean;
  merged_values: Record<string, string | number>;
  validation: {
    is_valid: boolean;
    errors: Record<string, string>;
    warnings: string[];
    missing_fields: string[];
    completion_percentage: number;
  };
  llm_used: boolean;
  timings_ms: { parser_ms: number; validation_ms: number; end_to_end_ms: number };
  note: string;
}

export const SmartFormPage: React.FC = () => {
  const { settings, setLanguage } = useAccessibility();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const lang = settings.language;

  const { data: templatesData } = useQuery({
    queryKey: ["form-templates"],
    queryFn: () => api.get<{ templates: FormTemplate[] }>("/forms/templates"),
  });

  const { data: draftsData } = useQuery({
    queryKey: ["form-drafts-load", user?.id],
    queryFn: () => api.get<{ drafts: FormDraft[] }>("/forms/drafts"),
    enabled: Boolean(user),
  });

  const templates = templatesData?.templates || [];
  const [selectedTemplateId, setSelectedTemplateId] = useState("");
  const [values, setValues] = useState<Record<string, string | number>>({});
  const [checkedDocs, setCheckedDocs] = useState<Record<string, boolean>>({});
  const [activeSection, setActiveSection] = useState<number | "all">("all");
  const [helpOpenField, setHelpOpenField] = useState<string | null>(null);
  const [isPracticeMode, setIsPracticeMode] = useState(params.get("practice") === "1");
  const [draftId, setDraftId] = useState<string | null>(params.get("draft"));
  const [utterance, setUtterance] = useState("");
  const [interimTranscript, setInterimTranscript] = useState("");
  const [listening, setListening] = useState(false);
  const [extracting, setExtracting] = useState(false);
  const [highlightedFields, setHighlightedFields] = useState<string[]>([]);
  const [fieldMeta, setFieldMeta] = useState<Record<string, FieldMeta>>({});
  const [confirmQueue, setConfirmQueue] = useState<ConfirmationItem[]>([]);
  const [lastTimings, setLastTimings] = useState<{ apiMs: number; parserMs: number; sttMs?: number; langs: string[] } | null>(null);
  const [validation, setValidation] = useState<ExtractResponse["validation"] | null>(null);
  const [showReview, setShowReview] = useState(false);
  const [userApproved, setUserApproved] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const listenerRef = useRef<{ stop: () => void; abort: () => void } | null>(null);
  const reqCounterRef = useRef(0);

  useEffect(() => () => listenerRef.current?.abort(), []);

  useEffect(() => {
    if (!selectedTemplateId && templates.length > 0) {
      const requestedService = params.get("service");
      const match = templates.find((tpl) => tpl.service_id === requestedService || tpl.service_slug === requestedService);
      setSelectedTemplateId((match || templates[0]).id);
    }
  }, [templates, selectedTemplateId, params]);

  const template = templates.find((tpl) => tpl.id === selectedTemplateId);

  useEffect(() => {
    const requestedDraft = params.get("draft");
    if (requestedDraft && draftsData?.drafts) {
      const found = draftsData.drafts.find((d) => d.id === requestedDraft);
      if (found) {
        setSelectedTemplateId(found.template_id);
        setValues(found.values || {});
        setIsPracticeMode(found.is_practice_mode);
        setDraftId(found.id);
      }
    }
  }, [params, draftsData]);

  const loadPracticeSample = () => {
    if (!template?.practice_sample_values) return;
    setIsPracticeMode(true);
    setValues({ ...template.practice_sample_values });
    setConfirmQueue([]);
    setFieldMeta({});
    setStatusMsg(t(lang, "practiceLoadedMsg"));
    setErrorMsg(null);
  };

  const handleExtract = async (textToExtract: string, sttDurationMs?: number) => {
    if (!template || !textToExtract.trim()) return;
    setErrorMsg(null);
    setExtracting(true);
    const reqId = ++reqCounterRef.current;
    const tApiStart = performance.now();

    try {
      const res = await api.post<ExtractResponse>("/forms/extract", {
        template_id: template.id,
        utterance: textToExtract,
        existing_values: values,
        language: lang,
      });
      if (reqId !== reqCounterRef.current) return;
      const apiMs = Math.round(performance.now() - tApiStart);
      setValues(res.merged_values);
      setValidation(res.validation);
      setFieldMeta((prev) => ({ ...prev, ...res.field_metadata }));
      setConfirmQueue(res.confirmation_required || []);
      setLastTimings({
        apiMs,
        parserMs: res.timings_ms?.end_to_end_ms ?? 0,
        sttMs: sttDurationMs,
        langs: res.detected_languages || [lang],
      });
      const updatedKeys = Object.keys(res.extracted_fields || {});
      setHighlightedFields(updatedKeys);
      window.setTimeout(() => setHighlightedFields([]), 3000);
      setStatusMsg(res.note);
      setUtterance("");
    } catch (err) {
      if (reqId === reqCounterRef.current) {
        setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
      }
    } finally {
      if (reqId === reqCounterRef.current) setExtracting(false);
    }
  };

  const handleVoiceToggle = () => {
    if (listening) {
      listenerRef.current?.stop();
      setListening(false);
      setInterimTranscript("");
      return;
    }
    setErrorMsg(null);
    setInterimTranscript("");
    setListening(true);
    listenerRef.current = startListening(lang, {
      onInterim: (interim) => setInterimTranscript(interim),
      onResult: (transcript, meta) => {
        setInterimTranscript("");
        setUtterance(transcript);
        void handleExtract(transcript, meta?.durationMs);
      },
      onError: (msg) => {
        setErrorMsg(msg);
        setListening(false);
        setInterimTranscript("");
      },
      onEnd: () => {
        setListening(false);
        setInterimTranscript("");
      },
    });
  };

  const confirmItem = (field: string) => {
    setConfirmQueue((prev) => prev.filter((item) => item.field !== field));
    setFieldMeta((prev) => ({
      ...prev,
      [field]: prev[field] ? { ...prev[field], needs_confirmation: false, confidence: 1 } : prev[field],
    }));
  };

  const rejectOverwrite = (item: ConfirmationItem) => {
    setValues((prev) => {
      const next = { ...prev };
      if (item.previous_value !== undefined && item.previous_value !== null) {
        next[item.field] = item.previous_value;
      } else {
        delete next[item.field];
      }
      return next;
    });
    setConfirmQueue((prev) => prev.filter((c) => c.field !== item.field));
  };

  const handleValidate = async () => {
    if (!template) return null;
    setErrorMsg(null);
    try {
      const res = await api.post<ExtractResponse["validation"]>("/forms/validate", {
        template_id: template.id,
        values,
        language: lang,
      });
      setValidation(res);
      if (res.is_valid) {
        setShowReview(true);
        setStatusMsg(t(lang, "allValidMsg"));
      } else {
        setActiveSection("all");
        setStatusMsg(t(lang, "fixHighlightedMsg"));
      }
      return res;
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "fixHighlightedMsg"));
      return null;
    }
  };

  const handleSaveDraft = async () => {
    if (!template) return;
    if (!user) {
      navigate("/login");
      return;
    }
    setErrorMsg(null);
    try {
      if (draftId) {
        const res = await api.patch<{ draft: FormDraft; validation: ExtractResponse["validation"] }>(`/forms/draft/${draftId}`, {
          values,
          status: showReview ? "reviewed" : "draft",
        });
        setValidation(res.validation);
        setStatusMsg(t(lang, "draftUpdatedMsg"));
      } else {
        const res = await api.post<{ draft: FormDraft; validation: ExtractResponse["validation"]; duplicate_draft_exists: boolean }>(
          "/forms/draft",
          {
            service_id: template.service_id,
            template_id: template.id,
            values,
            language: lang,
            is_practice_mode: isPracticeMode,
          }
        );
        setDraftId(res.draft.id);
        setValidation(res.validation);
        setStatusMsg(res.duplicate_draft_exists ? t(lang, "draftDupMsg") : t(lang, "draftSavedMsg"));
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
    }
  };

  const handleGeneratePdf = async () => {
    if (!template) return;
    if (!userApproved) {
      setErrorMsg(t(lang, "approveCheckError"));
      return;
    }
    setErrorMsg(null);
    try {
      const blob = await api.downloadPdf("/forms/generate-pdf", {
        template_id: template.id,
        draft_id: draftId,
        values,
        language: lang,
        user_approved: true,
        is_practice_mode: isPracticeMode,
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `accessmate-${template.service_slug}-prepared-draft.pdf`;
      a.click();
      URL.revokeObjectURL(url);

      if (user) {
        await api.post("/applications", {
          service_id: template.service_id,
          draft_id: draftId,
          title: pickText(template.title, lang),
          form_values: values,
          user_approved: true,
          is_practice_mode: isPracticeMode,
        });
      }
      setStatusMsg(t(lang, "pdfDownloadedMsg"));
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "approveCheckError"));
    }
  };

  const sections = template?.sections || [];
  const sectionStats = sections.map((sec) => {
    const secFields = (template?.fields || []).filter((f) => f.step === sec.id && f.required);
    const done = secFields.filter((f) => values[f.name] !== undefined && String(values[f.name]).trim() !== "").length;
    return { ...sec, done, total: secFields.length, complete: secFields.length === 0 || done === secFields.length };
  });

  const requiredFields = (template?.fields || []).filter((f) => f.required);
  const completedRequired = requiredFields.filter(
    (f) => values[f.name] !== undefined && String(values[f.name]).trim() !== ""
  ).length;
  const liveCompletion = requiredFields.length ? Math.round((completedRequired / requiredFields.length) * 100) : 100;

  const visibleSections =
    activeSection === "all"
      ? sections.length > 0
        ? sections
        : [{ id: 0, title: { en: pickText(template?.title, lang), ta: pickText(template?.title, lang), hi: pickText(template?.title, lang) } }]
      : sections.filter((s) => s.id === activeSection);

  const unmappedExtras = Object.entries(fieldMeta).filter(([, m]) => !m.mapped);
  const examples = [t(lang, "formEx1"), t(lang, "formEx2"), t(lang, "formEx3")];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-navy">{t(lang, "formsTitle")}</h1>
          <p className="text-sm text-slate-600 mt-1">{t(lang, "formsSub")}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button type="button" onClick={loadPracticeSample} className="btn-accent !py-2 !min-h-[40px]">
            <Sparkles className="h-4 w-4" /> {t(lang, "practiceMode")}
          </button>
          <button type="button" onClick={() => void handleSaveDraft()} className="btn-secondary !py-2 !min-h-[40px]">
            <Save className="h-4 w-4" /> {t(lang, "saveDraft")}
          </button>
        </div>
      </div>

      <UniversalNavigator activeStep={showReview ? "review" : "fill"} />

      {/* Honest practice notice */}
      <div className="rounded-xl bg-accent-50 border border-accent-100 p-3.5 text-xs text-accent-700 flex items-start gap-2.5">
        <ShieldAlert className="h-4 w-4 shrink-0 mt-0.5" aria-hidden="true" />
        <span>
          <strong>{t(lang, "prepOnlyBanner")}</strong> {t(lang, "prepOnlyDesc")}
          {isPracticeMode && <strong> {t(lang, "practiceActiveTag")}</strong>}
        </span>
      </div>

      {/* Department form selector + official metadata */}
      <div className="card space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center gap-4">
          <div className="flex-1">
            <label htmlFor="tpl-select" className="block text-sm font-semibold text-navy mb-1">
              {t(lang, "chooseFormTemplate")}
            </label>
            <select
              id="tpl-select"
              value={selectedTemplateId}
              onChange={(e) => {
                setSelectedTemplateId(e.target.value);
                setValues({});
                setCheckedDocs({});
                setActiveSection("all");
                setFieldMeta({});
                setConfirmQueue([]);
                setValidation(null);
                setShowReview(false);
                setUserApproved(false);
                setDraftId(null);
              }}
              className="input-field"
            >
              {templates.map((tpl) => (
                <option key={tpl.id} value={tpl.id}>{pickText(tpl.title, lang)}</option>
              ))}
            </select>
          </div>
          <div className="text-right shrink-0">
            <span className="text-xs text-slate-500 block">{t(lang, "completionLabel")}</span>
            <span className="text-2xl font-bold text-teal">{liveCompletion}%</span>
          </div>
        </div>

        {template?.department && (
          <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-slate-100 text-xs">
            <span className="inline-flex items-center gap-1.5 font-semibold text-navy">
              <Building2 className="h-4 w-4 text-teal" aria-hidden="true" />
              {t(lang, "departmentLabel")} {pickText(template.department, lang)}
            </span>
            {template.official_portal_url && (
              <a href={template.official_portal_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 font-semibold text-teal hover:underline">
                {t(lang, "officialPortal")} <ExternalLink className="h-3.5 w-3.5" />
              </a>
            )}
          </div>
        )}
        {template?.disclaimer && <p className="text-xs text-slate-600">{pickText(template.disclaimer, lang)}</p>}
      </div>

      {/* Form Sections Progress Tracker */}
      {sectionStats.length > 0 && !showReview && (
        <section aria-label={t(lang, "sectionProgressTitle")} className="space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setActiveSection("all")}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold border min-h-[36px] ${
                activeSection === "all" ? "bg-navy text-white border-navy" : "bg-white text-navy border-navy-100"
              }`}
            >
              {t(lang, "viewAllSections")}
            </button>
            {sectionStats.map((sec) => (
              <button
                key={sec.id}
                type="button"
                onClick={() => setActiveSection(sec.id)}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold border min-h-[36px] ${
                  activeSection === sec.id
                    ? "bg-teal text-white border-teal"
                    : sec.complete
                      ? "bg-teal-50 text-teal-800 border-teal-200"
                      : "bg-white text-navy border-navy-100"
                }`}
              >
                {sec.complete && <Check className="h-3.5 w-3.5" aria-hidden="true" />}
                <span>{pickText(sec.title, lang)}</span>
                <span className="opacity-75">({sec.done}/{sec.total})</span>
              </button>
            ))}
          </div>
          <div className="h-2 rounded-full bg-slate-200 overflow-hidden">
            <div className="h-full bg-teal transition-all duration-300" style={{ width: `${liveCompletion}%` }} />
          </div>
        </section>
      )}

      {/* Voice-to-Field Autofill Bar */}
      <section className="card bg-navy text-white border-navy-800 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-semibold text-sm flex items-center gap-2">
            <Mic className="h-4 w-4 text-accent" /> {t(lang, "voiceBarTitle")}
          </h2>
          <div role="group" aria-label={t(lang, "selectLanguage")} className="flex items-center gap-1 bg-white/10 p-1 rounded-lg">
            {SUPPORTED_LANGUAGES.map((l) => (
              <button
                key={l.code}
                type="button"
                onClick={() => setLanguage(l.code)}
                aria-pressed={lang === l.code}
                className={`px-2.5 py-1 rounded text-xs font-semibold transition ${
                  lang === l.code ? "bg-accent text-navy" : "text-white hover:bg-white/10"
                }`}
              >
                {l.nativeName}
              </button>
            ))}
          </div>
        </div>

        <div className="flex flex-col sm:flex-row gap-2">
          <label htmlFor="voice-utterance-input" className="sr-only">{t(lang, "voiceBarTitle")}</label>
          <input
            id="voice-utterance-input"
            type="text"
            value={listening && interimTranscript ? interimTranscript : utterance}
            onChange={(e) => setUtterance(e.target.value)}
            placeholder={t(lang, "voiceInputPlaceholder")}
            className="flex-1 rounded-xl bg-white text-navy px-4 py-3 min-h-[44px] text-sm"
          />
          <button
            type="button"
            onClick={handleVoiceToggle}
            className={`shrink-0 ${listening ? "btn-primary !bg-red-600 hover:!bg-red-700" : "btn-accent"}`}
          >
            {listening ? <Square className="h-4 w-4 fill-current" /> : <Mic className="h-4 w-4" />}
            {listening ? t(lang, "stopBtn") : t(lang, "speakBtn")}
          </button>
          <button
            type="button"
            disabled={extracting || !utterance.trim()}
            onClick={() => void handleExtract(utterance)}
            className="btn-teal shrink-0"
          >
            {extracting ? t(lang, "extractingBtn") : t(lang, "fillFieldsBtn")}
          </button>
        </div>

        {listening && (
          <p role="status" aria-live="polite" className="text-xs text-amber-200 flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-red-400 animate-ping" aria-hidden="true" />
            {interimTranscript ? `${t(lang, "hearingPrefix")} “${interimTranscript}”` : t(lang, "listeningNaturally")}
          </p>
        )}

        <div className="flex flex-wrap gap-1.5 pt-1">
          {examples.map((phrase) => (
            <button
              key={phrase}
              type="button"
              onClick={() => {
                setUtterance(phrase);
                void handleExtract(phrase);
              }}
              className="text-[11px] rounded-full bg-white/10 hover:bg-white/20 px-3 py-1 text-slate-100 transition text-left"
            >
              {t(lang, "tryPrefix")} “{phrase}”
            </button>
          ))}
        </div>

        {lastTimings && (
          <div className="flex flex-wrap items-center gap-3 text-[11px] text-teal-100 pt-1 border-t border-white/10">
            <span className="inline-flex items-center gap-1"><Clock className="h-3 w-3" /> {t(lang, "parserTiming")} <strong>{lastTimings.parserMs} ms</strong></span>
            <span>{t(lang, "apiTiming")} <strong>{lastTimings.apiMs} ms</strong></span>
            {lastTimings.sttMs !== undefined && <span>{t(lang, "sttTiming")} <strong>{lastTimings.sttMs} ms</strong></span>}
            <span>{t(lang, "langsDetected")} <strong>{lastTimings.langs.join(", ").toUpperCase()}</strong></span>
            <span className="text-accent font-semibold">{t(lang, "deterministicTag")}</span>
          </div>
        )}
      </section>

      {/* Confirmation Queue */}
      {confirmQueue.length > 0 && (
        <section role="region" aria-label={t(lang, "confirmTitle")} className="card border-2 border-accent bg-accent-50 space-y-3">
          <h2 className="font-bold text-sm text-navy flex items-center gap-2">
            <AlertTriangle className="h-4 w-4 text-accent-700" /> {t(lang, "confirmTitle")}
          </h2>
          <div className="space-y-2">
            {confirmQueue.map((item) => (
              <div key={item.field} className="flex flex-wrap items-center justify-between gap-3 p-3 rounded-xl bg-white border border-accent-100 text-xs">
                <div>
                  <p className="font-bold text-navy">{item.field.replace(/_/g, " ")}: <span className="text-teal">{item.display_value}</span></p>
                  <p className="text-slate-600">{item.reason}</p>
                </div>
                <div className="flex items-center gap-2">
                  <button type="button" onClick={() => confirmItem(item.field)} className="inline-flex items-center gap-1 rounded-lg bg-teal text-white px-3 py-1.5 font-semibold">
                    <Check className="h-3.5 w-3.5" /> {t(lang, "confirm")}
                  </button>
                  <button type="button" onClick={() => rejectOverwrite(item)} className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white text-navy px-3 py-1.5 font-semibold">
                    <Undo2 className="h-3.5 w-3.5" /> {t(lang, "undo")}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {unmappedExtras.length > 0 && (
        <div className="rounded-xl bg-teal-50 border border-teal-100 px-4 py-2.5 text-xs text-teal-900 flex flex-wrap gap-2 items-center">
          <span className="font-bold">{t(lang, "alsoUnderstood")}</span>
          {unmappedExtras.map(([key, meta]) => (
            <span key={key} className="rounded-full bg-white border border-teal-200 px-2.5 py-0.5">
              {key.replace(/_/g, " ")}: <strong>{meta.display}</strong>
            </span>
          ))}
        </div>
      )}

      {statusMsg && <div role="status" className="rounded-xl bg-teal-50 border border-teal-100 p-3 text-sm text-teal-800">{statusMsg}</div>}
      {errorMsg && <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">{errorMsg}</div>}

      {validation?.warnings && validation.warnings.length > 0 && (
        <div role="alert" className="rounded-xl bg-amber-50 border border-amber-200 p-4 space-y-1">
          <p className="font-bold text-amber-900 text-sm flex items-center gap-2"><AlertTriangle className="h-4 w-4" /> {t(lang, "warningsTitle")}</p>
          {validation.warnings.map((w, i) => <p key={i} className="text-xs text-amber-800">• {w}</p>)}
        </div>
      )}

      {/* Official-Style Sectioned Form Fields */}
      {template && !showReview && (
        <div className="space-y-5">
          {visibleSections.map((sec) => {
            const secFields = template.fields.filter((f) => sections.length === 0 || f.step === sec.id);
            return (
              <section key={sec.id} className="card space-y-4">
                <h2 className="text-base font-bold text-navy pb-2 border-b border-slate-100">
                  {pickText(sec.title, lang)}
                </h2>
                <div className="grid sm:grid-cols-2 gap-4">
                  {secFields.map((field) => {
                    const err = validation?.errors?.[field.name];
                    const label = pickText(field.label, lang);
                    const help = pickText(field.help, lang);
                    const meta = fieldMeta[field.name];
                    const isHighlighted = highlightedFields.includes(field.name);
                    return (
                      <div
                        key={field.name}
                        className={`${field.type === "textarea" ? "sm:col-span-2" : ""} rounded-xl p-2 -m-2 transition ${isHighlighted ? "bg-teal-50 ring-2 ring-teal/40" : ""}`}
                      >
                        <div className="flex items-center justify-between gap-2 mb-1">
                          <label htmlFor={`fld-${field.name}`} className="text-sm font-semibold text-navy flex flex-wrap items-center gap-1.5">
                            <span>{label} {field.required && <span className="text-red-600">*</span>}</span>
                            {meta?.mapped && (
                              <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-700 border border-teal-100">
                                {meta.display} · {Math.round(meta.confidence * 100)}%
                              </span>
                            )}
                          </label>
                          <div className="flex items-center gap-1 shrink-0">
                            <button
                              type="button"
                              onClick={() => setHelpOpenField(helpOpenField === field.name ? null : field.name)}
                              aria-label={t(lang, "contextualHelp")}
                              className="text-slate-500 hover:text-navy p-1 rounded"
                            >
                              <HelpCircle className="h-4 w-4" aria-hidden="true" />
                            </button>
                            <button
                              type="button"
                              onClick={() => speakText(`${label}. ${help}`, lang, settings.speech_rate)}
                              aria-label={`${t(lang, "listen")}: ${label}`}
                              className="text-teal hover:text-teal-800 p-1 rounded"
                            >
                              <Volume2 className="h-4 w-4" aria-hidden="true" />
                            </button>
                          </div>
                        </div>

                        {helpOpenField === field.name && (
                          <div className="mb-2 rounded-lg bg-teal-50 border border-teal-100 px-3 py-2 text-xs text-teal-900">
                            {help}
                          </div>
                        )}

                        {field.type === "textarea" ? (
                          <textarea id={`fld-${field.name}`} rows={3} value={values[field.name] ?? ""} onChange={(e) => setValues((p) => ({ ...p, [field.name]: e.target.value }))} aria-invalid={Boolean(err)} placeholder={field.example} className="input-field" />
                        ) : field.type === "select" ? (
                          <select id={`fld-${field.name}`} value={values[field.name] ?? ""} onChange={(e) => setValues((p) => ({ ...p, [field.name]: e.target.value }))} aria-invalid={Boolean(err)} className="input-field">
                            <option value="">{t(lang, "selectOption")}</option>
                            {(field.options || []).map((opt) => (
                              <option key={opt} value={opt}>
                                {field.option_labels?.[opt] ? pickText(field.option_labels[opt], lang) : opt}
                              </option>
                            ))}
                          </select>
                        ) : (
                          <input id={`fld-${field.name}`} type={field.type === "phone" ? "tel" : field.type} value={values[field.name] ?? ""} onChange={(e) => setValues((p) => ({ ...p, [field.name]: e.target.value }))} aria-invalid={Boolean(err)} placeholder={field.example} className="input-field" />
                        )}

                        <p className="text-xs text-slate-500 mt-1">{help}</p>
                        {err && <p role="alert" className="text-xs text-red-600 font-medium mt-1">{err}</p>}
                      </div>
                    );
                  })}
                </div>
              </section>
            );
          })}

          {/* Interactive Official Document Checklist */}
          {template.document_checklist && template.document_checklist.length > 0 && (
            <section className="card space-y-3">
              <h2 className="text-base font-bold text-navy">{t(lang, "documentChecklist")}</h2>
              <p className="text-xs text-slate-600">{t(lang, "docChecklistSub")}</p>
              <div className="grid sm:grid-cols-2 gap-2.5">
                {template.document_checklist.map((doc) => (
                  <label key={doc.id} className="flex items-start gap-2.5 p-3 rounded-xl bg-surface cursor-pointer text-sm">
                    <input
                      type="checkbox"
                      checked={Boolean(checkedDocs[doc.id])}
                      onChange={(e) => setCheckedDocs((p) => ({ ...p, [doc.id]: e.target.checked }))}
                      className="h-4 w-4 mt-0.5 accent-teal shrink-0"
                    />
                    <span>
                      <strong className="text-navy font-medium">{pickText(doc.label, lang)}</strong>{" "}
                      <span className="text-xs text-slate-500">({doc.required ? t(lang, "required") : t(lang, "optional")})</span>
                    </span>
                  </label>
                ))}
              </div>
            </section>
          )}

          <div className="card flex flex-wrap justify-between gap-3">
            <button type="button" onClick={() => void handleSaveDraft()} className="btn-secondary">
              <Save className="h-4 w-4" /> {t(lang, "saveDraft")}
            </button>
            <button type="button" onClick={() => void handleValidate()} className="btn-primary">
              <FileCheck className="h-4 w-4" /> {t(lang, "validateAndReview")}
            </button>
          </div>
        </div>
      )}

      {/* User-Controlled Final Review & Declaration */}
      {template && showReview && (
        <section className="card space-y-5 border-2 border-teal">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-xl font-bold text-navy flex items-center gap-2">
              <CheckCircle2 className="h-5 w-5 text-teal" /> {t(lang, "finalReviewTitle")}
            </h2>
            <button type="button" onClick={() => setShowReview(false)} className="btn-secondary !py-2 !min-h-[38px]">
              {t(lang, "editDetails")}
            </button>
          </div>

          <dl className="grid sm:grid-cols-2 gap-3">
            {template.fields.map((f) => (
              <div key={f.name} className="p-3 rounded-xl bg-surface">
                <dt className="text-xs text-slate-500">{pickText(f.label, lang)}</dt>
                <dd className="font-semibold text-navy text-sm mt-0.5 break-words">
                  {fieldMeta[f.name]?.display ||
                    (values[f.name] !== undefined && String(values[f.name]).trim() !== ""
                      ? f.option_labels?.[String(values[f.name])]
                        ? pickText(f.option_labels[String(values[f.name])], lang)
                        : String(values[f.name])
                      : t(lang, "notProvided"))}
                </dd>
              </div>
            ))}
          </dl>

          <label className="flex items-start gap-3 p-4 rounded-xl bg-teal-50 border border-teal-100 cursor-pointer">
            <input type="checkbox" checked={userApproved} onChange={(e) => setUserApproved(e.target.checked)} className="h-5 w-5 mt-0.5 accent-teal shrink-0" />
            <span className="text-sm text-navy">{t(lang, "declarationCheckLabel")}</span>
          </label>

          <div className="flex flex-wrap gap-3">
            <button type="button" disabled={!userApproved} onClick={() => void handleGeneratePdf()} className="btn-teal">
              <Download className="h-4 w-4" /> {t(lang, "downloadPdfBtn")}
            </button>
            <Link to="/applications" className="btn-secondary">{t(lang, "goToAppsBtn")}</Link>
          </div>
        </section>
      )}
    </div>
  );
};
