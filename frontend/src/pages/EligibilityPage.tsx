import React, { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, CheckCircle2, ExternalLink, FileSpreadsheet, HelpCircle, ShieldCheck } from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { pickText, t } from "../lib/i18n";
import { UniversalNavigator } from "../components/UniversalNavigator";
import type { PublicService } from "../types";

interface EligibilityResponse {
  service_id: string;
  service_title: string;
  outcome: "criteria_satisfied" | "additional_info_required" | "criteria_unmet";
  outcome_label: string;
  disclaimer: string;
  rule_results: Array<{ rule_id: string; label: string; status: "met" | "unmet" | "missing"; explanation: string }>;
  document_checklist: Array<{ id: string; name: string; required: boolean }>;
  source_references: Array<{ title: string; url?: string; last_verified_date?: string }>;
  saved_record_id?: string | null;
}

export const EligibilityPage: React.FC = () => {
  const { settings } = useAccessibility();
  const { user } = useAuth();
  const [params] = useSearchParams();
  const lang = settings.language;

  const { data: servicesData } = useQuery({
    queryKey: ["services-eligibility"],
    queryFn: () => api.get<{ items: PublicService[] }>("/services"),
  });

  const services = servicesData?.items || [];
  const [selectedServiceId, setSelectedServiceId] = useState(params.get("service") || "");
  const [answers, setAnswers] = useState<Record<string, unknown>>({});
  const [result, setResult] = useState<EligibilityResponse | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!selectedServiceId && services.length > 0) {
      setSelectedServiceId(params.get("service") || services[0].id);
    }
  }, [services, selectedServiceId, params]);

  const service = services.find((s) => s.id === selectedServiceId);

  const handleCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!service) return;
    setLoading(true);
    try {
      const res = await api.post<EligibilityResponse>("/eligibility/check", {
        service_id: service.id,
        answers,
        language: lang,
        save_result: Boolean(user),
      });
      setResult(res);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy">{t(lang, "eligibilityTitle")}</h1>
        <p className="text-sm text-slate-600 mt-1">{t(lang, "eligibilitySub")}</p>
      </div>

      <UniversalNavigator activeStep="prepare" />

      <div className="grid lg:grid-cols-12 gap-5">
        <form onSubmit={handleCheck} className="lg:col-span-7 card space-y-5">
          <div>
            <label htmlFor="elig-service" className="block text-sm font-semibold text-navy mb-1.5">{t(lang, "selectService")}</label>
            <select
              id="elig-service"
              value={selectedServiceId}
              onChange={(e) => {
                setSelectedServiceId(e.target.value);
                setAnswers({});
                setResult(null);
              }}
              className="input-field"
            >
              {services.map((s) => <option key={s.id} value={s.id}>{pickText(s.title, lang)}</option>)}
            </select>
          </div>

          {service?.eligibility_criteria.map((rule) => (
            <fieldset key={rule.id} className="p-4 rounded-xl bg-surface border border-navy-100 space-y-2">
              <legend className="text-sm font-semibold text-navy">{pickText(rule.label, lang)}</legend>
              <p className="text-xs text-slate-600">{pickText(rule.explanation, lang)}</p>

              {rule.type === "boolean" ? (
                <div className="flex gap-3 pt-1">
                  {[{ val: true, label: t(lang, "yes") }, { val: false, label: t(lang, "no") }].map((opt) => (
                    <button
                      key={String(opt.val)}
                      type="button"
                      onClick={() => setAnswers((prev) => ({ ...prev, [rule.id]: opt.val }))}
                      aria-pressed={answers[rule.id] === opt.val}
                      className={`px-5 py-2 rounded-xl border text-sm font-semibold min-h-[42px] transition ${answers[rule.id] === opt.val ? "bg-teal text-white border-teal" : "bg-white text-navy border-navy-100 hover:border-teal"}`}
                    >
                      {opt.label}
                    </button>
                  ))}
                </div>
              ) : (
                <input
                  type="number"
                  value={answers[rule.id] !== undefined ? String(answers[rule.id]) : ""}
                  onChange={(e) => setAnswers((prev) => ({ ...prev, [rule.id]: e.target.value }))}
                  placeholder={t(lang, "enterNumber")}
                  className="input-field max-w-xs"
                />
              )}
            </fieldset>
          ))}

          <button type="submit" disabled={!service || loading} className="btn-primary w-full">
            <ShieldCheck className="h-4 w-4" />
            {loading ? t(lang, "evaluatingBtn") : t(lang, "evaluateBtn")}
          </button>
        </form>

        <aside className="lg:col-span-5 space-y-4">
          {!result ? (
            <div className="card text-sm text-slate-600 space-y-2">
              <h2 className="font-bold text-navy text-base">{t(lang, "possibleOutcomesTitle")}</h2>
              <p className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-teal" /> {t(lang, "outcomeSatisfied")}</p>
              <p className="flex items-center gap-2"><HelpCircle className="h-4 w-4 text-accent-600" /> {t(lang, "outcomeMoreInfo")}</p>
              <p className="flex items-center gap-2"><AlertTriangle className="h-4 w-4 text-red-600" /> {t(lang, "outcomeUnmet")}</p>
            </div>
          ) : (
            <div className="card space-y-4">
              <div
                role="status"
                className={`rounded-xl p-4 border ${
                  result.outcome === "criteria_satisfied"
                    ? "bg-teal-50 border-teal-200 text-teal-900"
                    : result.outcome === "criteria_unmet"
                      ? "bg-red-50 border-red-200 text-red-900"
                      : "bg-accent-50 border-accent-100 text-accent-700"
                }`}
              >
                <p className="font-bold text-base">{result.outcome_label}</p>
                <p className="text-xs mt-1">{result.disclaimer}</p>
                {result.saved_record_id && <p className="text-xs font-semibold mt-2">{t(lang, "savedToAccount")}</p>}
              </div>

              <div className="space-y-2">
                <h3 className="font-semibold text-sm text-navy">{t(lang, "criteriaBreakdown")}</h3>
                {result.rule_results.map((r) => (
                  <div key={r.rule_id} className="p-3 rounded-xl bg-surface text-xs space-y-0.5">
                    <p className="font-semibold text-navy flex items-center justify-between">
                      <span>{r.label}</span>
                      <span className="uppercase font-bold text-teal">{r.status}</span>
                    </p>
                    <p className="text-slate-600">{r.explanation}</p>
                  </div>
                ))}
              </div>

              <div className="space-y-2">
                <h3 className="font-semibold text-sm text-navy">{t(lang, "documentChecklist")}</h3>
                <ul className="space-y-1 text-xs text-slate-700">
                  {result.document_checklist.map((d) => (
                    <li key={d.id}>☐ {d.name} ({d.required ? t(lang, "required") : t(lang, "optional")})</li>
                  ))}
                </ul>
              </div>

              {result.source_references?.map((sr, i) => (
                <a key={i} href={sr.url} target="_blank" rel="noreferrer" className="text-xs text-teal font-semibold inline-flex items-center gap-1 hover:underline">
                  {t(lang, "sourceLabel")} {sr.title} <ExternalLink className="h-3.5 w-3.5" />
                </a>
              ))}

              <Link to={`/forms/wizard?service=${result.service_id}`} className="btn-teal w-full">
                <FileSpreadsheet className="h-4 w-4" /> {t(lang, "continueToForm")}
              </Link>
            </div>
          )}
        </aside>
      </div>
    </div>
  );
};
