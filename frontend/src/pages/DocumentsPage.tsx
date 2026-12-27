import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, FileSearch, Lock, MessageSquareText, Save, Trash2, Upload, Volume2 } from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { t } from "../lib/i18n";
import { speakText } from "../lib/speech";
import type { DocumentRecord } from "../types";

export const DocumentsPage: React.FC = () => {
  const { settings } = useAccessibility();
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const lang = settings.language;

  const [selectedDoc, setSelectedDoc] = useState<DocumentRecord | null>(null);
  const [uploading, setUploading] = useState(false);
  const [manualText, setManualText] = useState("");
  const [question, setQuestion] = useState("");
  const [explanation, setExplanation] = useState<{
    summary: string;
    interpretation_label: string;
    disclaimer: string;
    source_text_preview: string;
  } | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const engineQuery = useQuery({
    queryKey: ["ocr-engine-status"],
    queryFn: () => api.get<{ pdf_text_extraction: string; image_ocr_tesseract: boolean; note: string }>("/documents/engine-status"),
  });

  const docsQuery = useQuery({
    queryKey: ["my-documents", user?.id],
    queryFn: () => api.get<{ documents: DocumentRecord[] }>("/documents"),
    enabled: Boolean(user),
  });

  const handleUpload = async (file: File) => {
    setErrorMsg(null);
    setStatusMsg(null);
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      const res = await api.post<{ document: DocumentRecord }>("/documents/upload", formData);
      setSelectedDoc(res.document);
      setManualText(res.document.extracted_text || "");
      setExplanation(null);
      setStatusMsg(res.document.extraction_message);
      await queryClient.invalidateQueries({ queryKey: ["my-documents"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
    } finally {
      setUploading(false);
    }
  };

  const handleSaveTextCorrection = async () => {
    if (!selectedDoc) return;
    setErrorMsg(null);
    try {
      const res = await api.post<{ document: DocumentRecord }>("/documents/ocr", {
        document_id: selectedDoc.id,
        manual_text_override: manualText,
        language: lang,
      });
      setSelectedDoc(res.document);
      setStatusMsg(t(lang, "textSavedMsg"));
      await queryClient.invalidateQueries({ queryKey: ["my-documents"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
    }
  };

  const handleExplain = async (mode: "summary" | "qa" | "rejection_explain" | "visual_guide") => {
    if (!selectedDoc) return;
    setErrorMsg(null);
    try {
      const res = await api.post<{ summary: string; interpretation_label: string; disclaimer: string; source_text_preview: string }>(
        "/documents/explain",
        { document_id: selectedDoc.id, question: mode === "qa" ? question : undefined, language: lang, mode }
      );
      setExplanation(res);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
    }
  };

  const handleDelete = async (docId: string) => {
    await api.delete(`/documents/${docId}`);
    if (selectedDoc?.id === docId) {
      setSelectedDoc(null);
      setExplanation(null);
    }
    await queryClient.invalidateQueries({ queryKey: ["my-documents"] });
  };

  if (!user) {
    return (
      <div className="card max-w-xl mx-auto text-center py-10 space-y-4">
        <div className="h-12 w-12 rounded-2xl bg-teal-50 text-teal flex items-center justify-center mx-auto">
          <Lock className="h-6 w-6" aria-hidden="true" />
        </div>
        <h1 className="text-xl font-bold text-navy">{t(lang, "docsPrivateTitle")}</h1>
        <p className="text-sm text-slate-600">{t(lang, "docsPrivateSub")}</p>
        <div className="flex justify-center gap-3">
          <Link to="/login" className="btn-primary">{t(lang, "signIn")}</Link>
          <Link to="/register" className="btn-secondary">{t(lang, "register")}</Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy">{t(lang, "docsTitle")}</h1>
        <p className="text-sm text-slate-600 mt-1">{t(lang, "docsSub")}</p>
      </div>

      <div className="rounded-xl bg-white border border-navy-100 px-4 py-3 text-xs text-slate-600 flex flex-wrap items-center gap-3">
        <span className="font-semibold text-navy">{t(lang, "pdfEngineLabel")} {engineQuery.data?.pdf_text_extraction || t(lang, "loading")}</span>
        <span>
          {t(lang, "ocrEngineLabel")}{" "}
          <strong>{engineQuery.data?.image_ocr_tesseract ? t(lang, "ocrAvailable") : t(lang, "ocrFallbackNote")}</strong>
        </span>
      </div>

      {statusMsg && <div role="status" className="rounded-xl bg-teal-50 border border-teal-100 p-3 text-sm text-teal-800">{statusMsg}</div>}
      {errorMsg && <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">{errorMsg}</div>}

      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-4 space-y-4">
          <label htmlFor="doc-upload-input" className="card border-2 border-dashed border-teal/50 hover:border-teal bg-teal-50/40 cursor-pointer flex flex-col items-center justify-center text-center py-8 gap-2 transition">
            <Upload className="h-8 w-8 text-teal" aria-hidden="true" />
            <span className="font-semibold text-navy text-sm">{uploading ? t(lang, "uploadBoxUploading") : t(lang, "uploadBoxTitle")}</span>
            <span className="text-xs text-slate-500">{t(lang, "uploadBoxHint")}</span>
            <input id="doc-upload-input" type="file" accept=".pdf,.jpg,.jpeg,.png" className="sr-only" onChange={(e) => { const f = e.target.files?.[0]; if (f) void handleUpload(f); }} />
          </label>

          <div className="card space-y-2.5">
            <h2 className="font-bold text-navy text-sm">{t(lang, "myPrivateDocs")}</h2>
            {(docsQuery.data?.documents || []).length === 0 ? (
              <p className="text-xs text-slate-500 py-2">{t(lang, "noDocsUploaded")}</p>
            ) : (
              docsQuery.data!.documents.map((doc) => (
                <div key={doc.id} className={`flex items-center justify-between gap-2 p-3 rounded-xl border transition ${selectedDoc?.id === doc.id ? "border-teal bg-teal-50" : "border-navy-100 bg-surface"}`}>
                  <button type="button" onClick={() => { setSelectedDoc(doc); setManualText(doc.extracted_text || ""); setExplanation(null); }} className="text-left min-w-0 flex-1">
                    <p className="text-xs font-semibold text-navy truncate">{doc.original_filename}</p>
                    <p className="text-[11px] text-slate-500">{doc.ocr_engine}</p>
                  </button>
                  <button type="button" onClick={() => void handleDelete(doc.id)} aria-label={t(lang, "delete")} className="p-2 rounded-lg text-slate-500 hover:bg-red-50 hover:text-red-700">
                    <Trash2 className="h-4 w-4" aria-hidden="true" />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="lg:col-span-8 space-y-5">
          {!selectedDoc ? (
            <div className="card py-14 text-center space-y-2 text-slate-600">
              <FileSearch className="h-10 w-10 text-teal mx-auto" aria-hidden="true" />
              <p className="font-semibold text-navy">{t(lang, "selectDocPrompt")}</p>
              <p className="text-sm">{t(lang, "selectDocHint")}</p>
            </div>
          ) : (
            <>
              <div className="card space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="font-bold text-navy">{selectedDoc.original_filename}</h2>
                  <span className="badge-sample">{selectedDoc.ocr_engine}</span>
                </div>
                {selectedDoc.uncertain_sections?.length > 0 && (
                  <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-900 flex gap-2">
                    <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
                    <div>{selectedDoc.uncertain_sections.join(" ")}</div>
                  </div>
                )}
                <div className="grid sm:grid-cols-3 gap-3 text-xs">
                  <div className="p-3 rounded-xl bg-surface">
                    <p className="text-slate-500">{t(lang, "detectedScript")}</p>
                    <p className="font-bold text-navy uppercase mt-0.5">{selectedDoc.analysis.detected_language}</p>
                  </div>
                  <div className="p-3 rounded-xl bg-surface">
                    <p className="text-slate-500">{t(lang, "importantDates")}</p>
                    <p className="font-bold text-navy mt-0.5">{selectedDoc.analysis.important_dates.join(", ") || t(lang, "noneDetected")}</p>
                  </div>
                  <div className="p-3 rounded-xl bg-surface">
                    <p className="text-slate-500">{t(lang, "amountsFound")}</p>
                    <p className="font-bold text-navy mt-0.5">{selectedDoc.analysis.amounts.join(", ") || t(lang, "noneDetected")}</p>
                  </div>
                </div>
                <div className="space-y-2">
                  <label htmlFor="ocr-text-editor" className="block text-xs font-semibold text-navy">{t(lang, "editableTextLabel")}</label>
                  <textarea id="ocr-text-editor" rows={5} value={manualText} onChange={(e) => setManualText(e.target.value)} placeholder={t(lang, "editableTextPlaceholder")} className="input-field text-sm font-mono" />
                  <button type="button" onClick={() => void handleSaveTextCorrection()} className="btn-secondary !py-2 !min-h-[38px]">
                    <Save className="h-4 w-4" /> {t(lang, "saveTextBtn")}
                  </button>
                </div>
              </div>

              <div className="card space-y-4">
                <h2 className="font-bold text-navy flex items-center gap-2"><MessageSquareText className="h-5 w-5 text-teal" /> {t(lang, "talkToDocTitle")}</h2>
                <div className="flex flex-wrap gap-2">
                  <button type="button" onClick={() => void handleExplain("summary")} className="btn-primary !py-2 !min-h-[40px]">{t(lang, "summarizeBtn")}</button>
                  <button type="button" onClick={() => void handleExplain("rejection_explain")} className="btn-accent !py-2 !min-h-[40px]">{t(lang, "explainRejectionBtn")}</button>
                </div>
                <form onSubmit={(e) => { e.preventDefault(); void handleExplain("qa"); }} className="flex flex-col sm:flex-row gap-2">
                  <label htmlFor="doc-qa-input" className="sr-only">{t(lang, "docQaPlaceholder")}</label>
                  <input id="doc-qa-input" type="text" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder={t(lang, "docQaPlaceholder")} className="input-field flex-1" />
                  <button type="submit" disabled={!question.trim()} className="btn-teal shrink-0">{t(lang, "askDocBtn")}</button>
                </form>
                {explanation && (
                  <div className="rounded-xl bg-teal-50 border border-teal-100 p-4 space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-teal-800">{explanation.interpretation_label}</span>
                      <button type="button" onClick={() => speakText(explanation.summary, lang, settings.speech_rate)} className="inline-flex items-center gap-1 text-xs font-semibold text-teal hover:underline">
                        <Volume2 className="h-4 w-4" /> {t(lang, "listen")}
                      </button>
                    </div>
                    <p className="text-sm text-navy whitespace-pre-line leading-relaxed">{explanation.summary}</p>
                    <p className="text-[11px] text-slate-600 border-t border-teal-100 pt-2">{explanation.disclaimer}</p>
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
