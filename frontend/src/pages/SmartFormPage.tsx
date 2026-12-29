import React, { useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Building2,
  Check,
  CheckCircle2,
  Clock,
  Download,
  ExternalLink,
  FileCheck,
  FileText,
  HelpCircle,
  Landmark,
  Layers,
  Mic,
  Printer,
  RotateCcw,
  Save,
  ShieldAlert,
  Sparkles,
  Square,
  Undo2,
  Volume2,
} from "lucide-react";
import { UniversalNavigator } from "../components/UniversalNavigator";
import { DigitBoxInput } from "../components/forms/DigitBoxInput";
import { PhotoUploadBox } from "../components/forms/PhotoUploadBox";
import { SignaturePad } from "../components/forms/SignaturePad";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { pickText, SUPPORTED_LANGUAGES, t } from "../lib/i18n";
import { speakText, startListening } from "../lib/speech";
import type { FormDraft, FormField, FormTemplate } from "../types";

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

const LOCAL_AUTOSAVE_PREFIX = "accessmate_form_autosave_";

function formatTodayDmy(): string {
  const now = new Date();
  const dd = String(now.getDate()).padStart(2, "0");
  const mm = String(now.getMonth() + 1).padStart(2, "0");
  const yyyy = now.getFullYear();
  return `${dd}/${mm}/${yyyy}`;
}

function formatInr(val: string | number | undefined): string | null {
  if (val === undefined || val === null || String(val).trim() === "") return null;
  const num = Number(String(val).replace(/,/g, ""));
  if (!Number.isFinite(num) || num < 0) return null;
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(num);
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
  const [viewMode, setViewMode] = useState<"sheet" | "guided">("sheet");
  const [guidedSectionIdx, setGuidedSectionIdx] = useState(0);
  const [helpOpenField, setHelpOpenField] = useState<string | null>(null);
  const [isPracticeMode, setIsPracticeMode] = useState(params.get("practice") === "1");
  const [draftId, setDraftId] = useState<string | null>(params.get("draft"));
  const [photoDataUrl, setPhotoDataUrl] = useState<string | null>(null);
  const [signatureDataUrl, setSignatureDataUrl] = useState<string>("");
  const [place, setPlace] = useState<string>("");
  const [declarationDate, setDeclarationDate] = useState<string>(formatTodayDmy);
  const [autoSavedAt, setAutoSavedAt] = useState<string | null>(null);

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
  const hydratedRef = useRef<string | null>(null);

  useEffect(() => () => listenerRef.current?.abort(), []);

  useEffect(() => {
    if (!selectedTemplateId && templates.length > 0) {
      const requestedService = params.get("service");
      const match = templates.find((tpl) => tpl.service_id === requestedService || tpl.service_slug === requestedService);
      setSelectedTemplateId((match || templates[0]).id);
    }
  }, [templates, selectedTemplateId, params]);

  const template = templates.find((tpl) => tpl.id === selectedTemplateId);

  // Load saved cloud draft if requested via ?draft=
  useEffect(() => {
    const requestedDraft = params.get("draft");
    if (requestedDraft && draftsData?.drafts) {
      const found = draftsData.drafts.find((d) => d.id === requestedDraft);
      if (found) {
        setSelectedTemplateId(found.template_id);
        setValues(found.values || {});
        setIsPracticeMode(found.is_practice_mode);
        setDraftId(found.id);
        hydratedRef.current = found.template_id;
      }
    }
  }, [params, draftsData]);

  // Restore local auto-saved form entries per template (unless loading a cloud draft)
  useEffect(() => {
    if (!selectedTemplateId || params.get("draft") || hydratedRef.current === selectedTemplateId) return;
    hydratedRef.current = selectedTemplateId;
    try {
      const raw = localStorage.getItem(`${LOCAL_AUTOSAVE_PREFIX}${selectedTemplateId}`);
      if (raw) {
        const parsed = JSON.parse(raw) as {
          values?: Record<string, string | number>;
          checkedDocs?: Record<string, boolean>;
          place?: string;
        };
        if (parsed.values && Object.keys(parsed.values).length > 0) {
          setValues(parsed.values);
        }
        if (parsed.checkedDocs) setCheckedDocs(parsed.checkedDocs);
        if (parsed.place) setPlace(parsed.place);
      }
    } catch {
      // Ignore storage read errors
    }
  }, [selectedTemplateId, params]);

  // Auto-save form changes locally so users never lose progress
  useEffect(() => {
    if (!selectedTemplateId || hydratedRef.current !== selectedTemplateId) return;
    const hasData = Object.keys(values).some((k) => String(values[k] ?? "").trim() !== "") || Boolean(place);
    if (!hasData) return;
    const timer = window.setTimeout(() => {
      try {
        localStorage.setItem(
          `${LOCAL_AUTOSAVE_PREFIX}${selectedTemplateId}`,
          JSON.stringify({ values, checkedDocs, place })
        );
        setAutoSavedAt(new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }));
      } catch {
        // Ignore storage quota errors
      }
    }, 500);
    return () => window.clearTimeout(timer);
  }, [selectedTemplateId, values, checkedDocs, place]);

  const sections = useMemo(() => {
    if (!template) return [];
    if (template.sections && template.sections.length > 0) return template.sections;
    return [{ id: 0, title: { en: pickText(template.title, lang), ta: pickText(template.title, lang), hi: pickText(template.title, lang) } }];
  }, [template, lang]);

  // Sequential numbering across the full official form sheet
  const fieldNumbers = useMemo(() => {
    const map: Record<string, number> = {};
    let idx = 1;
    for (const sec of sections) {
      const secFields = (template?.fields || []).filter((f) => (template?.sections?.length ? f.step === sec.id : true));
      for (const f of secFields) {
        map[f.name] = idx++;
      }
    }
    return map;
  }, [sections, template]);

  const setFieldValue = (name: string, nextVal: string | number) => {
    setValues((prev) => ({ ...prev, [name]: nextVal }));
    if (validation?.errors?.[name]) {
      setValidation((prev) => {
        if (!prev) return null;
        const copy = { ...prev.errors };
        delete copy[name];
        return { ...prev, errors: copy, is_valid: Object.keys(copy).length === 0 };
      });
    }
  };

  const loadPracticeSample = () => {
    if (!template?.practice_sample_values) return;
    setIsPracticeMode(true);
    setValues({ ...template.practice_sample_values });
    setPlace(String(template.practice_sample_values.district || "Coimbatore"));
    setConfirmQueue([]);
    setFieldMeta({});
    setValidation(null);
    setStatusMsg(t(lang, "practiceLoadedMsg"));
    setErrorMsg(null);
  };

  const handleResetForm = () => {
    if (!template) return;
    if (!window.confirm(t(lang, "clearFormConfirm"))) return;
    setValues({});
    setCheckedDocs({});
    setFieldMeta({});
    setConfirmQueue([]);
    setValidation(null);
    setSignatureDataUrl("");
    setPhotoDataUrl(null);
    setPlace("");
    setShowReview(false);
    setUserApproved(false);
    setIsPracticeMode(false);
    setDraftId(null);
    setAutoSavedAt(null);
    try {
      localStorage.removeItem(`${LOCAL_AUTOSAVE_PREFIX}${template.id}`);
    } catch {
      // ignore
    }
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
      if (res.merged_values.district && !place) {
        setPlace(String(res.merged_values.district));
      }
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
      window.setTimeout(() => setHighlightedFields([]), 3200);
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
        window.scrollTo({ top: 0, behavior: "smooth" });
      } else {
        setViewMode("sheet");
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
        place: place || String(values.district || ""),
        declaration_date: declarationDate,
        signature_data_url: signatureDataUrl || null,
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

  const sectionStats = sections.map((sec) => {
    const secFields = (template?.fields || []).filter((f) => (template?.sections?.length ? f.step === sec.id : true) && f.required);
    const done = secFields.filter((f) => values[f.name] !== undefined && String(values[f.name]).trim() !== "").length;
    return { ...sec, done, total: secFields.length, complete: secFields.length === 0 || done === secFields.length };
  });

  const requiredFields = (template?.fields || []).filter((f) => f.required);
  const completedRequired = requiredFields.filter(
    (f) => values[f.name] !== undefined && String(values[f.name]).trim() !== ""
  ).length;
  const liveCompletion = requiredFields.length ? Math.round((completedRequired / requiredFields.length) * 100) : 100;

  const visibleSections =
    viewMode === "sheet" ? sections : sections[guidedSectionIdx] ? [sections[guidedSectionIdx]] : sections;

  const unmappedExtras = Object.entries(fieldMeta).filter(([, m]) => !m.mapped);
  const examples = [t(lang, "formEx1"), t(lang, "formEx2"), t(lang, "formEx3")];
  const formCode = template?.form_code || "APP-PREP-01";
  const applicantDisplayName = String(values.applicant_name || "").trim() || "______________________";

  const renderFieldControl = (field: FormField, err?: string) => {
    const rawVal = values[field.name] ?? "";
    const label = pickText(field.label, lang);

    // Authentic 10-digit boxed Mobile input
    if (field.type === "phone") {
      return (
        <DigitBoxInput
          id={`fld-${field.name}`}
          length={10}
          value={String(rawVal)}
          onChange={(next) => setFieldValue(field.name, next)}
          invalid={Boolean(err)}
          label={label}
        />
      );
    }

    // Authentic 6-digit boxed PIN Code input
    if (field.name === "pin_code") {
      return (
        <DigitBoxInput
          id={`fld-${field.name}`}
          length={6}
          value={String(rawVal)}
          onChange={(next) => setFieldValue(field.name, next)}
          invalid={Boolean(err)}
          label={label}
        />
      );
    }

    // Paper-form radio circles for short select options (like Gender)
    if (field.type === "select" && (field.options || []).length > 0 && (field.options || []).length <= 3) {
      return (
        <div role="radiogroup" aria-label={label} className="flex flex-wrap items-center gap-3 pt-1">
          {(field.options || []).map((opt) => {
            const checked = String(rawVal) === opt;
            const optLabel = field.option_labels?.[opt] ? pickText(field.option_labels[opt], lang) : opt;
            return (
              <label
                key={opt}
                className={`inline-flex items-center gap-2 rounded-lg border px-3.5 py-2 text-sm font-semibold cursor-pointer transition min-h-[42px] ${
                  checked
                    ? "border-teal bg-teal-50 text-navy ring-1 ring-teal"
                    : "border-slate-300 bg-white text-slate-700 hover:border-navy"
                }`}
              >
                <input
                  type="radio"
                  name={field.name}
                  value={opt}
                  checked={checked}
                  onChange={() => setFieldValue(field.name, opt)}
                  className="h-4 w-4 accent-teal"
                />
                <span>{optLabel}</span>
              </label>
            );
          })}
        </div>
      );
    }

    if (field.type === "textarea") {
      return (
        <textarea
          id={`fld-${field.name}`}
          rows={3}
          value={rawVal}
          onChange={(e) => setFieldValue(field.name, e.target.value)}
          aria-invalid={Boolean(err)}
          placeholder={field.example}
          className={`w-full rounded-md border bg-white px-3.5 py-2.5 text-sm font-medium text-navy placeholder:text-slate-400 focus:outline-none focus:ring-2 ${
            err ? "border-red-500 focus:ring-red-200" : "border-slate-400 focus:border-teal focus:ring-teal/20"
          }`}
        />
      );
    }

    if (field.type === "select") {
      return (
        <select
          id={`fld-${field.name}`}
          value={rawVal}
          onChange={(e) => setFieldValue(field.name, e.target.value)}
          aria-invalid={Boolean(err)}
          className={`w-full rounded-md border bg-white px-3.5 py-2.5 min-h-[44px] text-sm font-medium text-navy focus:outline-none focus:ring-2 ${
            err ? "border-red-500 focus:ring-red-200" : "border-slate-400 focus:border-teal focus:ring-teal/20"
          }`}
        >
          <option value="">{t(lang, "selectOption")}</option>
          {(field.options || []).map((opt) => (
            <option key={opt} value={opt}>
              {field.option_labels?.[opt] ? pickText(field.option_labels[opt], lang) : opt}
            </option>
          ))}
        </select>
      );
    }

    const inrPreview = field.type === "number" && field.name.includes("income") ? formatInr(rawVal) : null;

    return (
      <div className="space-y-1">
        <input
          id={`fld-${field.name}`}
          type={field.type}
          value={rawVal}
          onChange={(e) => setFieldValue(field.name, e.target.value)}
          aria-invalid={Boolean(err)}
          placeholder={field.example}
          className={`w-full rounded-md border bg-white px-3.5 py-2.5 min-h-[44px] text-sm font-medium text-navy placeholder:text-slate-400 focus:outline-none focus:ring-2 ${
            err ? "border-red-500 focus:ring-red-200" : "border-slate-400 focus:border-teal focus:ring-teal/20"
          }`}
        />
        {inrPreview && (
          <p className="text-xs font-semibold text-teal">
            {t(lang, "rupeePreviewPrefix")} <span className="font-mono">{inrPreview}</span>
          </p>
        )}
      </div>
    );
  };

  return (
    <div className="space-y-5">
      {/* Page Title & Action Toolbar */}
      <div className="flex flex-wrap items-start justify-between gap-4 print-hide">
        <div>
          <h1 className="text-2xl font-bold text-navy">{t(lang, "formsTitle")}</h1>
          <p className="text-sm text-slate-600 mt-1">{t(lang, "formsSub")}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button type="button" onClick={loadPracticeSample} className="btn-accent !py-2 !min-h-[40px]">
            <Sparkles className="h-4 w-4" /> {t(lang, "practiceMode")}
          </button>
          <button type="button" onClick={() => window.print()} className="btn-secondary !py-2 !min-h-[40px]">
            <Printer className="h-4 w-4" /> {t(lang, "printFormBtn")}
          </button>
          <button type="button" onClick={() => void handleSaveDraft()} className="btn-secondary !py-2 !min-h-[40px]">
            <Save className="h-4 w-4" /> {t(lang, "saveDraft")}
          </button>
          <button type="button" onClick={handleResetForm} className="btn-secondary !py-2 !min-h-[40px] !text-red-700 hover:!bg-red-50">
            <RotateCcw className="h-4 w-4" /> {t(lang, "clearFormBtn")}
          </button>
        </div>
      </div>

      <div className="print-hide">
        <UniversalNavigator activeStep={showReview ? "review" : "fill"} />
      </div>

      {/* Honest practice notice */}
      <div className="rounded-xl bg-accent-50 border border-accent-100 p-3.5 text-xs text-accent-700 flex items-start gap-2.5 print-hide">
        <ShieldAlert className="h-4 w-4 shrink-0 mt-0.5" aria-hidden="true" />
        <span>
          <strong>{t(lang, "prepOnlyBanner")}</strong> {t(lang, "prepOnlyDesc")}
          {isPracticeMode && <strong> {t(lang, "practiceActiveTag")}</strong>}
        </span>
      </div>

      {/* Template Selector + View Mode Switcher */}
      <div className="card space-y-4 print-hide">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div className="flex-1">
            <label htmlFor="tpl-select" className="block text-sm font-semibold text-navy mb-1">
              {t(lang, "chooseFormTemplate")}
            </label>
            <select
              id="tpl-select"
              value={selectedTemplateId}
              onChange={(e) => {
                const nextId = e.target.value;
                hydratedRef.current = null;
                setSelectedTemplateId(nextId);
                setValues({});
                setCheckedDocs({});
                setGuidedSectionIdx(0);
                setFieldMeta({});
                setConfirmQueue([]);
                setValidation(null);
                setShowReview(false);
                setUserApproved(false);
                setDraftId(null);
                setAutoSavedAt(null);
                setPlace("");
                setSignatureDataUrl("");
                setPhotoDataUrl(null);
              }}
              className="input-field"
            >
              {templates.map((tpl) => (
                <option key={tpl.id} value={tpl.id}>
                  {tpl.form_code ? `[${tpl.form_code}] ` : ""}
                  {pickText(tpl.title, lang)}
                </option>
              ))}
            </select>
          </div>

          <div role="group" aria-label="Form view mode" className="inline-flex rounded-xl bg-slate-100 p-1 shrink-0">
            <button
              type="button"
              onClick={() => setViewMode("sheet")}
              aria-pressed={viewMode === "sheet"}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
                viewMode === "sheet" ? "bg-navy text-white shadow-sm" : "text-navy hover:bg-white/70"
              }`}
            >
              <FileText className="h-3.5 w-3.5" aria-hidden="true" />
              {t(lang, "viewSheetMode")}
            </button>
            <button
              type="button"
              onClick={() => setViewMode("guided")}
              aria-pressed={viewMode === "guided"}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
                viewMode === "guided" ? "bg-navy text-white shadow-sm" : "text-navy hover:bg-white/70"
              }`}
            >
              <Layers className="h-3.5 w-3.5" aria-hidden="true" />
              {t(lang, "viewGuidedMode")}
            </button>
          </div>
        </div>

        {/* Completion Progress Bar */}
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <span className="font-semibold text-navy">
              {t(lang, "completionLabel")}: <span className="text-teal font-bold">{liveCompletion}%</span>{" "}
              <span className="text-slate-500">({completedRequired}/{requiredFields.length})</span>
            </span>
            {autoSavedAt && (
              <span className="inline-flex items-center gap-1 text-teal font-medium">
                <Check className="h-3.5 w-3.5" aria-hidden="true" /> {t(lang, "autoSavedTag")} · {autoSavedAt}
              </span>
            )}
          </div>
          <div className="h-2 rounded-full bg-slate-200 overflow-hidden">
            <div className="h-full bg-teal transition-all duration-300" style={{ width: `${liveCompletion}%` }} />
          </div>
        </div>
      </div>

      {/* Voice-to-Field Autofill Bar */}
      <section className="card bg-navy text-white border-navy-800 space-y-4 print-hide">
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
        <section role="region" aria-label={t(lang, "confirmTitle")} className="card border-2 border-accent bg-accent-50 space-y-3 print-hide">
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
        <div className="rounded-xl bg-teal-50 border border-teal-100 px-4 py-2.5 text-xs text-teal-900 flex flex-wrap gap-2 items-center print-hide">
          <span className="font-bold">{t(lang, "alsoUnderstood")}</span>
          {unmappedExtras.map(([key, meta]) => (
            <span key={key} className="rounded-full bg-white border border-teal-200 px-2.5 py-0.5">
              {key.replace(/_/g, " ")}: <strong>{meta.display}</strong>
            </span>
          ))}
        </div>
      )}

      {statusMsg && <div role="status" className="rounded-xl bg-teal-50 border border-teal-100 p-3 text-sm text-teal-800 print-hide">{statusMsg}</div>}
      {errorMsg && <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700 print-hide">{errorMsg}</div>}

      {validation?.warnings && validation.warnings.length > 0 && (
        <div role="alert" className="rounded-xl bg-amber-50 border border-amber-200 p-4 space-y-1 print-hide">
          <p className="font-bold text-amber-900 text-sm flex items-center gap-2"><AlertTriangle className="h-4 w-4" /> {t(lang, "warningsTitle")}</p>
          {validation.warnings.map((w, i) => <p key={i} className="text-xs text-amber-800">• {w}</p>)}
        </div>
      )}

      {/* AUTHENTIC OFFICIAL-STYLE PAPER APPLICATION SHEET */}
      {template && !showReview && (
        <article className="official-form-sheet bg-white rounded-xl border-2 border-navy shadow-lg p-3 sm:p-5">
          <div className="border border-slate-500 rounded-md overflow-hidden">
            {/* Top Metadata Strip */}
            <div className="grid grid-cols-1 sm:grid-cols-3 bg-slate-100 border-b border-slate-500 text-[11px] font-semibold text-navy divide-y sm:divide-y-0 sm:divide-x divide-slate-400">
              <div className="px-3 py-2 flex items-center justify-between sm:justify-start gap-2">
                <span className="uppercase tracking-wider text-slate-600">{t(lang, "formCodeLabel")}:</span>
                <span className="font-mono font-bold text-navy">{formCode}</span>
              </div>
              <div className="px-3 py-2 text-center font-bold text-amber-900 bg-amber-50/90">
                {t(lang, "practiceCopyStamp")}
              </div>
              <div className="px-3 py-2 flex items-center justify-between sm:justify-end gap-2">
                <span className="uppercase tracking-wider text-slate-600">{t(lang, "formDateLabel")}:</span>
                <span className="font-mono font-bold text-navy">{declarationDate}</span>
              </div>
            </div>

            {/* Official Department Masthead + Passport Photo Box */}
            <div className="p-4 sm:p-6 border-b-2 border-navy flex flex-col sm:flex-row items-center sm:items-start justify-between gap-4 bg-white">
              <div className="flex flex-col sm:flex-row items-center sm:items-start gap-4 text-center sm:text-left">
                <div className="h-14 w-14 shrink-0 rounded-full border-2 border-navy bg-slate-50 flex items-center justify-center" aria-hidden="true">
                  <Landmark className="h-7 w-7 text-navy" />
                </div>
                <div className="space-y-1">
                  {template.department && (
                    <p className="text-xs font-bold uppercase tracking-wider text-teal flex items-center justify-center sm:justify-start gap-1.5">
                      <Building2 className="h-3.5 w-3.5" aria-hidden="true" />
                      {pickText(template.department, lang)}
                    </p>
                  )}
                  <h2 className="text-lg sm:text-xl font-extrabold text-navy leading-snug">
                    {pickText(template.title, lang)}
                  </h2>
                  {template.disclaimer && (
                    <p className="text-xs text-slate-600 max-w-2xl">{pickText(template.disclaimer, lang)}</p>
                  )}
                  {template.official_portal_url && (
                    <a
                      href={template.official_portal_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-xs font-semibold text-teal hover:underline pt-0.5 print-hide"
                    >
                      {t(lang, "officialPortal")} <ExternalLink className="h-3 w-3" />
                    </a>
                  )}
                </div>
              </div>

              <PhotoUploadBox
                value={photoDataUrl}
                onChange={setPhotoDataUrl}
                labels={{
                  boxTitle: t(lang, "photoBoxTitle"),
                  sizeHint: t(lang, "photoBoxSize"),
                  localOnly: t(lang, "photoLocalOnly"),
                  uploadAria: t(lang, "photoUploadAria"),
                  removeAria: t(lang, "photoRemoveAria"),
                }}
              />
            </div>

            {/* Guided Section Tabs */}
            {viewMode === "guided" && sections.length > 1 && (
              <div className="bg-slate-50 border-b border-slate-400 px-4 py-3 flex flex-wrap items-center justify-between gap-2 print-hide">
                <span className="text-xs font-bold text-navy">
                  {t(lang, "stepOfLabel", { current: guidedSectionIdx + 1, total: sections.length })}
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {sectionStats.map((sec, idx) => (
                    <button
                      key={sec.id}
                      type="button"
                      onClick={() => setGuidedSectionIdx(idx)}
                      className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold border transition ${
                        idx === guidedSectionIdx
                          ? "bg-navy text-white border-navy"
                          : sec.complete
                            ? "bg-teal-50 text-teal-800 border-teal-300"
                            : "bg-white text-slate-700 border-slate-300"
                      }`}
                    >
                      {sec.complete && <Check className="h-3 w-3" aria-hidden="true" />}
                      <span>{idx + 1}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Official Numbered Sections & Field Rows */}
            <div className="divide-y divide-slate-400">
              {visibleSections.map((sec) => {
                const secFields = template.fields.filter((f) => (template.sections?.length ? f.step === sec.id : true));
                const stat = sectionStats.find((s) => s.id === sec.id);
                return (
                  <section key={sec.id} className="bg-white">
                    <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-100 border-b border-slate-400 border-l-4 border-l-navy px-4 py-2.5">
                      <h3 className="text-sm sm:text-base font-bold text-navy">
                        {pickText(sec.title, lang)}
                      </h3>
                      {stat && stat.total > 0 && (
                        <span
                          className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-bold border ${
                            stat.complete
                              ? "bg-teal-50 text-teal-800 border-teal-300"
                              : "bg-white text-slate-700 border-slate-300"
                          }`}
                        >
                          {stat.complete && <Check className="h-3 w-3" aria-hidden="true" />}
                          {stat.done}/{stat.total}
                        </span>
                      )}
                    </div>

                    <div className="divide-y divide-slate-200">
                      {secFields.map((field) => {
                        const err = validation?.errors?.[field.name];
                        const label = pickText(field.label, lang);
                        const help = pickText(field.help, lang);
                        const meta = fieldMeta[field.name];
                        const isHighlighted = highlightedFields.includes(field.name);
                        const isFilled = values[field.name] !== undefined && String(values[field.name]).trim() !== "";
                        const num = fieldNumbers[field.name];

                        return (
                          <div
                            key={field.name}
                            className={`grid grid-cols-1 md:grid-cols-12 gap-2 md:gap-4 px-4 py-3.5 transition ${
                              isHighlighted
                                ? "bg-teal-50 ring-2 ring-inset ring-teal/50"
                                : err
                                  ? "bg-red-50/40"
                                  : "hover:bg-slate-50/60"
                            }`}
                          >
                            {/* Left official label column with row number */}
                            <div className="md:col-span-5 flex items-start gap-2.5">
                              <span className="inline-flex h-6 w-6 shrink-0 items-center justify-center rounded border border-slate-400 bg-slate-100 font-mono text-xs font-bold text-navy mt-0.5">
                                {num}
                              </span>
                              <div className="flex-1 min-w-0">
                                <label
                                  htmlFor={`fld-${field.name}`}
                                  className="text-sm font-bold text-navy leading-snug block"
                                >
                                  {label} {field.required && <span className="text-red-600" aria-hidden="true">*</span>}
                                </label>
                                <div className="flex flex-wrap items-center gap-1.5 mt-1">
                                  {meta?.mapped && (
                                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-800 border border-teal-200">
                                      {meta.display} · {Math.round(meta.confidence * 100)}%
                                    </span>
                                  )}
                                  {isFilled && !err && !meta?.mapped && (
                                    <span className="inline-flex items-center gap-0.5 text-[10px] font-semibold text-teal">
                                      <Check className="h-3 w-3" aria-hidden="true" />
                                    </span>
                                  )}
                                  <button
                                    type="button"
                                    onClick={() => setHelpOpenField(helpOpenField === field.name ? null : field.name)}
                                    aria-label={t(lang, "contextualHelp")}
                                    className="text-slate-500 hover:text-navy p-0.5 rounded print-hide"
                                  >
                                    <HelpCircle className="h-3.5 w-3.5" aria-hidden="true" />
                                  </button>
                                  <button
                                    type="button"
                                    onClick={() => speakText(`${label}. ${help}`, lang, settings.speech_rate)}
                                    aria-label={`${t(lang, "listen")}: ${label}`}
                                    className="text-teal hover:text-teal-800 p-0.5 rounded print-hide"
                                  >
                                    <Volume2 className="h-3.5 w-3.5" aria-hidden="true" />
                                  </button>
                                </div>
                                {helpOpenField === field.name && (
                                  <p className="mt-1.5 rounded-md bg-teal-50 border border-teal-200 px-2.5 py-1.5 text-xs text-teal-900">
                                    {help}
                                  </p>
                                )}
                              </div>
                            </div>

                            {/* Right boxed form-input column */}
                            <div className="md:col-span-7 space-y-1">
                              {renderFieldControl(field, err)}
                              <p className="text-[11px] text-slate-500 print-hide">{help}</p>
                              {err && <p role="alert" className="text-xs text-red-700 font-semibold">{err}</p>}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </section>
                );
              })}

              {/* Guided Section Navigation Buttons */}
              {viewMode === "guided" && sections.length > 1 && (
                <div className="px-4 py-3 bg-slate-50 flex items-center justify-between gap-3 print-hide">
                  <button
                    type="button"
                    disabled={guidedSectionIdx === 0}
                    onClick={() => setGuidedSectionIdx((i) => Math.max(0, i - 1))}
                    className="btn-secondary !py-2 !min-h-[40px]"
                  >
                    <ArrowLeft className="h-4 w-4" /> {t(lang, "previousSection")}
                  </button>
                  <button
                    type="button"
                    disabled={guidedSectionIdx >= sections.length - 1}
                    onClick={() => setGuidedSectionIdx((i) => Math.min(sections.length - 1, i + 1))}
                    className="btn-primary !py-2 !min-h-[40px]"
                  >
                    {t(lang, "nextSection")} <ArrowRight className="h-4 w-4" />
                  </button>
                </div>
              )}

              {/* Official Enclosures / Document Checklist Table */}
              {template.document_checklist && template.document_checklist.length > 0 && (
                <section className="bg-white">
                  <div className="bg-slate-100 border-b border-slate-400 border-l-4 border-l-teal px-4 py-2.5">
                    <h3 className="text-sm sm:text-base font-bold text-navy">{t(lang, "documentChecklist")}</h3>
                    <p className="text-xs text-slate-600">{t(lang, "docChecklistSub")}</p>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm border-collapse">
                      <thead>
                        <tr className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-600 border-b border-slate-300">
                          <th className="py-2 px-3 w-14">{t(lang, "enclosureColNo")}</th>
                          <th className="py-2 px-3">{t(lang, "enclosureColDoc")}</th>
                          <th className="py-2 px-3 w-28">{t(lang, "enclosureColType")}</th>
                          <th className="py-2 px-3 w-24 text-center">{t(lang, "enclosureColReady")}</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-200">
                        {template.document_checklist.map((doc, idx) => (
                          <tr key={doc.id} className="hover:bg-slate-50/70">
                            <td className="py-2.5 px-3 font-mono text-xs font-bold text-navy">{idx + 1}</td>
                            <td className="py-2.5 px-3 font-medium text-navy">{pickText(doc.label, lang)}</td>
                            <td className="py-2.5 px-3 text-xs font-semibold text-slate-600">
                              {doc.required ? t(lang, "required") : t(lang, "optional")}
                            </td>
                            <td className="py-2.5 px-3 text-center">
                              <input
                                type="checkbox"
                                aria-label={pickText(doc.label, lang)}
                                checked={Boolean(checkedDocs[doc.id])}
                                onChange={(e) => setCheckedDocs((p) => ({ ...p, [doc.id]: e.target.checked }))}
                                className="h-4 w-4 accent-teal cursor-pointer"
                              />
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </section>
              )}

              {/* Official Declaration & Live Signature Block */}
              <section className="bg-white">
                <div className="bg-slate-100 border-b border-slate-400 border-l-4 border-l-navy px-4 py-2.5">
                  <h3 className="text-sm sm:text-base font-bold text-navy">{t(lang, "declarationTitle")}</h3>
                </div>
                <div className="p-4 sm:p-5 space-y-4">
                  <p className="text-sm leading-relaxed text-navy bg-slate-50 border border-slate-300 rounded-md p-3.5">
                    {t(lang, "declarationFormBody", { name: applicantDisplayName })}
                  </p>

                  <div className="grid grid-cols-1 md:grid-cols-12 gap-5 items-end">
                    <div className="md:col-span-6 grid grid-cols-1 sm:grid-cols-2 gap-3">
                      <div>
                        <label htmlFor="decl-place" className="block text-xs font-bold uppercase tracking-wide text-navy mb-1">
                          {t(lang, "placeLabel")}
                        </label>
                        <input
                          id="decl-place"
                          type="text"
                          value={place}
                          onChange={(e) => setPlace(e.target.value)}
                          placeholder={t(lang, "placePlaceholder")}
                          className="w-full rounded-md border border-slate-400 bg-white px-3 py-2 min-h-[42px] text-sm font-medium text-navy focus:border-teal focus:outline-none focus:ring-2 focus:ring-teal/20"
                        />
                      </div>
                      <div>
                        <label htmlFor="decl-date" className="block text-xs font-bold uppercase tracking-wide text-navy mb-1">
                          {t(lang, "formDateLabel")}
                        </label>
                        <input
                          id="decl-date"
                          type="text"
                          value={declarationDate}
                          onChange={(e) => setDeclarationDate(e.target.value)}
                          className="w-full rounded-md border border-slate-400 bg-white px-3 py-2 min-h-[42px] text-sm font-mono font-medium text-navy focus:border-teal focus:outline-none focus:ring-2 focus:ring-teal/20"
                        />
                      </div>
                    </div>

                    <div className="md:col-span-6">
                      <SignaturePad
                        value={signatureDataUrl}
                        onChange={setSignatureDataUrl}
                        labels={{
                          title: t(lang, "signatureTitle"),
                          drawTab: t(lang, "signatureDrawTab"),
                          typeTab: t(lang, "signatureTypeTab"),
                          clear: t(lang, "signatureClear"),
                          hint: t(lang, "signatureHint"),
                          typePlaceholder: t(lang, "signatureTypePlaceholder"),
                          signedLabel: t(lang, "signatureSignedLabel"),
                        }}
                      />
                    </div>
                  </div>
                </div>
              </section>
            </div>
          </div>

          {/* Form Footer Actions */}
          <div className="mt-4 pt-4 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3 print-hide">
            <div className="flex flex-wrap gap-2">
              <button type="button" onClick={() => void handleSaveDraft()} className="btn-secondary">
                <Save className="h-4 w-4" /> {t(lang, "saveDraft")}
              </button>
              <button type="button" onClick={() => window.print()} className="btn-secondary">
                <Printer className="h-4 w-4" /> {t(lang, "printFormBtn")}
              </button>
            </div>
            <button type="button" onClick={() => void handleValidate()} className="btn-primary">
              <FileCheck className="h-4 w-4" /> {t(lang, "validateAndReview")}
            </button>
          </div>
        </article>
      )}

      {/* User-Controlled Final Review & PDF Generation Gate */}
      {template && showReview && (
        <section className="card space-y-5 border-2 border-teal">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <p className="text-xs font-mono font-bold text-teal">{formCode}</p>
              <h2 className="text-xl font-bold text-navy flex items-center gap-2">
                <CheckCircle2 className="h-5 w-5 text-teal" /> {t(lang, "finalReviewTitle")}
              </h2>
            </div>
            <button type="button" onClick={() => setShowReview(false)} className="btn-secondary !py-2 !min-h-[38px]">
              {t(lang, "editDetails")}
            </button>
          </div>

          <dl className="grid sm:grid-cols-2 gap-3">
            {template.fields.map((f) => (
              <div key={f.name} className="p-3 rounded-xl bg-surface border border-slate-200">
                <dt className="text-xs text-slate-500">
                  {fieldNumbers[f.name]}. {pickText(f.label, lang)}
                </dt>
                <dd className="font-semibold text-navy text-sm mt-0.5 break-words">
                  {fieldMeta[f.name]?.display ||
                    (values[f.name] !== undefined && String(values[f.name]).trim() !== ""
                      ? f.option_labels?.[String(values[f.name])]
                        ? pickText(f.option_labels[String(values[f.name])], lang)
                        : f.type === "number" && f.name.includes("income")
                          ? formatInr(values[f.name]) || String(values[f.name])
                          : String(values[f.name])
                      : t(lang, "notProvided"))}
                </dd>
              </div>
            ))}
          </dl>

          {signatureDataUrl && (
            <div className="flex flex-wrap items-center gap-4 p-3 rounded-xl bg-surface border border-slate-200">
              <div className="text-xs text-slate-600">
                <p><strong>{t(lang, "placeLabel")}:</strong> {place || String(values.district || "—")}</p>
                <p><strong>{t(lang, "formDateLabel")}:</strong> {declarationDate}</p>
              </div>
              <img src={signatureDataUrl} alt={t(lang, "signatureSignedLabel")} className="h-12 bg-white border border-slate-300 rounded px-2" />
            </div>
          )}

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
