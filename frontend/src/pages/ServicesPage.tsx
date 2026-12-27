import React, { useEffect, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowLeft,
  Bookmark,
  BookmarkCheck,
  CheckCircle2,
  ExternalLink,
  FileCheck2,
  FileSpreadsheet,
  Info,
  Mic,
  Search,
  ShieldCheck,
} from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { pickList, pickText, t } from "../lib/i18n";
import { startListening } from "../lib/speech";
import { ServiceCard } from "../components/ServiceCard";
import { UniversalNavigator } from "../components/UniversalNavigator";
import type { FormTemplate, PublicService, ServiceCategory } from "../types";

export const ServicesPage: React.FC = () => {
  const { settings } = useAccessibility();
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [selectedCategory, setSelectedCategory] = useState(searchParams.get("category") || "all");
  const [listening, setListening] = useState(false);
  const lang = settings.language;

  const { data, isLoading, isError } = useQuery({
    queryKey: ["services-directory"],
    queryFn: () => api.get<{ items: PublicService[]; categories: ServiceCategory[] }>("/services"),
  });

  const savedIds = user?.saved_services || [];
  const categories = data?.categories || [];
  const filtered = (data?.items || []).filter((svc) => {
    if (selectedCategory !== "all" && svc.category !== selectedCategory) return false;
    if (!query.trim()) return true;
    const q = query.trim().toLowerCase();
    const hay = `${svc.slug} ${svc.category} ${Object.values(svc.title).join(" ")} ${Object.values(svc.description).join(" ")}`.toLowerCase();
    return hay.includes(q);
  });

  const handleToggleSave = async (serviceId: string) => {
    if (!user) {
      navigate("/login");
      return;
    }
    const next = savedIds.includes(serviceId) ? savedIds.filter((id) => id !== serviceId) : [...savedIds, serviceId];
    await api.patch("/user/profile", { saved_services: next });
    await refreshUser();
  };

  const handleVoiceSearch = () => {
    setListening(true);
    startListening(lang, {
      onResult: (transcript) => {
        setQuery(transcript);
        setSearchParams({ q: transcript, category: selectedCategory });
      },
      onError: () => setListening(false),
      onEnd: () => setListening(false),
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-navy">{t(lang, "servicesTitle")}</h1>
          <p className="text-sm text-slate-600 mt-1">{t(lang, "servicesSub")}</p>
        </div>
        <UniversalNavigator activeStep="discover" />
      </div>

      <div className="card flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" aria-hidden="true" />
          <label htmlFor="service-search-input" className="sr-only">{t(lang, "search")}</label>
          <input id="service-search-input" type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t(lang, "searchPlaceholder")} className="input-field pl-10" />
        </div>
        <button type="button" onClick={handleVoiceSearch} className={`btn-secondary shrink-0 ${listening ? "!bg-red-600 !text-white !border-red-600" : ""}`}>
          <Mic className="h-4 w-4" aria-hidden="true" />
          {listening ? t(lang, "listeningShort") : t(lang, "voiceSearch")}
        </button>
      </div>

      <div role="tablist" aria-label={t(lang, "navServices")} className="flex flex-wrap gap-2">
        <button type="button" role="tab" aria-selected={selectedCategory === "all"} onClick={() => setSelectedCategory("all")} className={`px-4 py-2 rounded-full text-xs font-semibold border min-h-[38px] transition ${selectedCategory === "all" ? "bg-navy text-white border-navy" : "bg-white text-navy border-navy-100 hover:bg-navy-50"}`}>
          {t(lang, "allServices")}
        </button>
        {categories.map((cat) => (
          <button key={cat.id} type="button" role="tab" aria-selected={selectedCategory === cat.id} onClick={() => setSelectedCategory(cat.id)} className={`px-4 py-2 rounded-full text-xs font-semibold border min-h-[38px] transition ${selectedCategory === cat.id ? "bg-teal text-white border-teal" : "bg-white text-navy border-navy-100 hover:bg-teal-50"}`}>
            {pickText(cat.label, lang)}
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3, 4, 5, 6].map((i) => <div key={i} className="card h-48 animate-pulse bg-slate-100" />)}
        </div>
      ) : isError ? (
        <div role="alert" className="card bg-red-50 border-red-200 text-red-700 text-sm">{t(lang, "servicesLoadError")}</div>
      ) : filtered.length === 0 ? (
        <div className="card text-center py-10 space-y-2">
          <p className="font-semibold text-navy">{t(lang, "noResults")}</p>
          <p className="text-sm text-slate-600">{t(lang, "noServicesMatch")}</p>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((svc) => (
            <ServiceCard key={svc.id} service={svc} language={lang} isSaved={savedIds.includes(svc.id)} onToggleSave={handleToggleSave} />
          ))}
        </div>
      )}
    </div>
  );
};

export const ServiceDetailPage: React.FC = () => {
  const { id } = useParams();
  const { settings } = useAccessibility();
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();
  const lang = settings.language;

  const { data, isLoading, isError } = useQuery({
    queryKey: ["service-detail", id],
    queryFn: () => api.get<{ service: PublicService; form_templates: FormTemplate[] }>(`/services/${id}`),
    enabled: Boolean(id),
  });

  useEffect(() => {
    if (user && id && !user.recently_viewed?.includes(id)) {
      const updated = [id, ...(user.recently_viewed || [])].slice(0, 6);
      void api.patch("/user/profile", { recently_viewed: updated }).then(() => refreshUser());
    }
  }, [user, id, refreshUser]);

  if (isLoading) return <div className="card h-64 animate-pulse bg-slate-100" />;
  if (isError || !data?.service) {
    return (
      <div className="card space-y-3">
        <p className="font-semibold text-red-700">{t(lang, "serviceNotFound")}</p>
        <Link to="/services" className="btn-secondary inline-flex"><ArrowLeft className="h-4 w-4" /> {t(lang, "backToServices")}</Link>
      </div>
    );
  }

  const svc = data.service;
  const isSaved = Boolean(user?.saved_services?.includes(svc.id));
  const isVerified = svc.verification_status === "verified_reference";

  const toggleSave = async () => {
    if (!user) {
      navigate("/login");
      return;
    }
    const next = isSaved ? user.saved_services.filter((s) => s !== svc.id) : [...(user.saved_services || []), svc.id];
    await api.patch("/user/profile", { saved_services: next });
    await refreshUser();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link to="/services" className="inline-flex items-center gap-1.5 text-sm font-semibold text-teal hover:underline">
          <ArrowLeft className="h-4 w-4" /> {t(lang, "backToServices")}
        </Link>
        <button type="button" onClick={toggleSave} className="btn-secondary !py-2 !min-h-[40px]">
          {isSaved ? <BookmarkCheck className="h-4 w-4 text-teal" /> : <Bookmark className="h-4 w-4" />}
          {isSaved ? t(lang, "saved") : t(lang, "saveService")}
        </button>
      </div>

      <UniversalNavigator activeStep="understand" />

      <div className="card p-6 sm:p-8 space-y-4">
        <div className="flex flex-wrap items-center gap-2">
          <span className={isVerified ? "badge-verified" : "badge-sample"}>
            {isVerified ? <CheckCircle2 className="h-3.5 w-3.5" /> : <Info className="h-3.5 w-3.5" />}
            {isVerified ? t(lang, "verifiedRef") : t(lang, "sampleDemo")}
          </span>
          {svc.last_verified_date && <span className="text-xs text-slate-500">{t(lang, "refChecked", { date: svc.last_verified_date })}</span>}
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold text-navy">{pickText(svc.title, lang)}</h1>
        <p className="text-slate-700 leading-relaxed">{pickText(svc.description, lang)}</p>
        <div className="flex flex-wrap gap-3 pt-2">
          <Link to={`/eligibility?service=${svc.id}`} className="btn-teal"><ShieldCheck className="h-4 w-4" /> {t(lang, "quickEligibilityTitle")}</Link>
          <Link to={`/forms/wizard?service=${svc.id}`} className="btn-primary"><FileSpreadsheet className="h-4 w-4" /> {t(lang, "openSmartForm")}</Link>
          {svc.official_website && (
            <a href={svc.official_website} target="_blank" rel="noreferrer" className="btn-secondary">{t(lang, "officialPortal")} <ExternalLink className="h-4 w-4" /></a>
          )}
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-5">
        <section className="card space-y-3">
          <h2 className="text-lg font-bold text-navy">{t(lang, "whoCanApply")}</h2>
          <ul className="list-disc pl-5 space-y-1.5 text-sm text-slate-700">
            {pickList(svc.who_can_apply, lang).map((item, idx) => <li key={idx}>{item}</li>)}
          </ul>
        </section>
        <section className="card space-y-3">
          <h2 className="text-lg font-bold text-navy flex items-center gap-2"><FileCheck2 className="h-5 w-5 text-teal" /> {t(lang, "requiredDocuments")}</h2>
          <ul className="space-y-2">
            {svc.required_documents.map((doc) => (
              <li key={doc.id} className="flex items-start justify-between gap-3 p-3 rounded-xl bg-surface text-sm">
                <span className="text-navy font-medium">{pickText(doc.name, lang)}</span>
                <span className={doc.required ? "text-xs font-semibold text-teal shrink-0" : "text-xs text-slate-500 shrink-0"}>
                  {doc.required ? t(lang, "required") : t(lang, "optional")}
                </span>
              </li>
            ))}
          </ul>
        </section>
      </div>

      <section className="card space-y-4">
        <h2 className="text-lg font-bold text-navy">{t(lang, "stepByStepTitle")}</h2>
        <ol className="space-y-3">
          {svc.application_steps.map((s) => (
            <li key={s.step} className="flex items-start gap-3 p-4 rounded-xl bg-surface">
              <span className="h-7 w-7 rounded-full bg-navy text-white text-xs font-bold flex items-center justify-center shrink-0">{s.step}</span>
              <div>
                <h3 className="font-semibold text-navy text-sm">{pickText(s.title, lang)}</h3>
                <p className="text-sm text-slate-600 mt-0.5">{pickText(s.detail, lang)}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      <section className="card grid sm:grid-cols-2 gap-4 text-sm">
        <div>
          <h3 className="font-bold text-navy mb-1">{t(lang, "feesNoteTitle")}</h3>
          <p className="text-slate-600">{lang === "en" ? svc.fees_verified || t(lang, "feesUnverified") : t(lang, "feesUnverified")}</p>
        </div>
        <div>
          <h3 className="font-bold text-navy mb-1">{t(lang, "processingNoteTitle")}</h3>
          <p className="text-slate-600">{lang === "en" ? svc.processing_time_verified || t(lang, "processingUnverified") : t(lang, "processingUnverified")}</p>
        </div>
      </section>

      {svc.source_references?.length > 0 && (
        <section className="card space-y-2">
          <h2 className="text-base font-bold text-navy">{t(lang, "officialSourcesTitle")}</h2>
          {svc.source_references.map((sr, i) => (
            <div key={i} className="flex flex-wrap items-center justify-between gap-2 p-3 rounded-xl bg-teal-50 border border-teal-100 text-sm">
              <div>
                <p className="font-semibold text-teal-800">{sr.title}</p>
                <p className="text-xs text-slate-600">{t(lang, "lastVerifiedLabel")} {sr.last_verified_date || "—"}</p>
              </div>
              {sr.url && (
                <a href={sr.url} target="_blank" rel="noreferrer" className="text-xs font-semibold text-teal hover:underline inline-flex items-center gap-1">
                  {t(lang, "officialPortal")} <ExternalLink className="h-3.5 w-3.5" />
                </a>
              )}
            </div>
          ))}
        </section>
      )}
    </div>
  );
};
