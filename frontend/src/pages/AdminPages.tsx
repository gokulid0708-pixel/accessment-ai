import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { BarChart3, BookOpen, Lock, Plus, ShieldCheck, Trash2 } from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { pickText, t } from "../lib/i18n";
import type { PublicService } from "../types";

export const AdminDashboardPage: React.FC = () => {
  const { user } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const qc = useQueryClient();
  const [tab, setTab] = useState<"overview" | "services" | "sources" | "analytics">("overview");
  const [newSvc, setNewSvc] = useState({ slug: "", category: "certificates", titleEn: "", titleTa: "", descEn: "", officialWebsite: "https://" });
  const [newSrc, setNewSrc] = useState({ title: "", url: "https://", authority: "", category: "certificates" });
  const [feedbackMsg, setFeedbackMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const dashQuery = useQuery({
    queryKey: ["admin-dashboard"],
    queryFn: () =>
      api.get<{
        database_mode: string;
        counts: Record<string, number>;
        recent_audit_logs: Array<{ id: string; action: string; resource: string; created_at: string }>;
      }>("/admin/dashboard"),
    enabled: Boolean(user?.is_admin),
  });

  const servicesQuery = useQuery({
    queryKey: ["admin-services"],
    queryFn: () => api.get<{ services: PublicService[] }>("/admin/services"),
    enabled: Boolean(user?.is_admin),
  });

  const sourcesQuery = useQuery({
    queryKey: ["admin-sources"],
    queryFn: () =>
      api.get<{ sources: Array<{ id: string; title: string; url: string; authority: string; last_verified_date?: string }> }>("/admin/sources"),
    enabled: Boolean(user?.is_admin),
  });

  const analyticsQuery = useQuery({
    queryKey: ["admin-analytics"],
    queryFn: () =>
      api.get<{
        services_by_category: Record<string, number>;
        total_messages: number;
        total_documents_stored: number;
        total_applications_prepared: number;
      }>("/admin/analytics"),
    enabled: Boolean(user?.is_admin),
  });

  if (!user?.is_admin) {
    return (
      <div className="card max-w-lg mx-auto text-center py-10 space-y-3">
        <Lock className="h-8 w-8 text-navy mx-auto" />
        <h1 className="text-xl font-bold text-navy">{t(lang, "adminProtectedTitle")}</h1>
        <p className="text-sm text-slate-600">{t(lang, "adminProtectedSub")}</p>
        <Link to="/admin/login" className="btn-primary inline-flex">{t(lang, "authAdminTitle")}</Link>
      </div>
    );
  }

  const handleAddService = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setFeedbackMsg(null);
    try {
      await api.post("/admin/services", {
        slug: newSvc.slug.trim().toLowerCase().replace(/\s+/g, "_"),
        category: newSvc.category,
        title: { en: newSvc.titleEn, ta: newSvc.titleTa || newSvc.titleEn },
        description: { en: newSvc.descEn },
        official_website: newSvc.officialWebsite,
        verification_status: "sample_demo",
        last_verified_date: new Date().toISOString().slice(0, 10),
      });
      setNewSvc({ slug: "", category: "certificates", titleEn: "", titleTa: "", descEn: "", officialWebsite: "https://" });
      setFeedbackMsg(t(lang, "prefsUpdated"));
      await qc.invalidateQueries({ queryKey: ["admin-services"] });
      await qc.invalidateQueries({ queryKey: ["admin-dashboard"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
    }
  };

  const handleDeleteService = async (id: string) => {
    await api.delete(`/admin/services/${id}`);
    await qc.invalidateQueries({ queryKey: ["admin-services"] });
    await qc.invalidateQueries({ queryKey: ["admin-dashboard"] });
  };

  const handleAddSource = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    try {
      await api.post("/admin/sources", { ...newSrc, last_verified_date: new Date().toISOString().slice(0, 10), verification_status: "verified_reference" });
      setNewSrc({ title: "", url: "https://", authority: "", category: "certificates" });
      setFeedbackMsg(t(lang, "prefsUpdated"));
      await qc.invalidateQueries({ queryKey: ["admin-sources"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t(lang, "servicesLoadError"));
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy flex items-center gap-2"><ShieldCheck className="h-6 w-6 text-teal" /> {t(lang, "adminConsoleTitle")}</h1>
        <p className="text-xs text-slate-600 mt-0.5">{user.email} · {dashQuery.data?.database_mode || "—"} · {t(lang, "adminPrivacyNote")}</p>
      </div>

      <div role="tablist" className="flex flex-wrap gap-2">
        {(
          [
            ["overview", t(lang, "adminTabOverview")],
            ["services", t(lang, "adminTabServices")],
            ["sources", t(lang, "adminTabSources")],
            ["analytics", t(lang, "adminTabAnalytics")],
          ] as const
        ).map(([id, label]) => (
          <button key={id} type="button" role="tab" aria-selected={tab === id} onClick={() => setTab(id)} className={`px-4 py-2 rounded-xl text-sm font-semibold border min-h-[42px] ${tab === id ? "bg-navy text-white border-navy" : "bg-white text-navy border-navy-100"}`}>
            {label}
          </button>
        ))}
      </div>

      {feedbackMsg && <div role="status" className="rounded-xl bg-teal-50 border border-teal-100 p-3 text-sm text-teal-800">{feedbackMsg}</div>}
      {errorMsg && <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">{errorMsg}</div>}

      {tab === "overview" && dashQuery.data && (
        <div className="space-y-5">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {Object.entries(dashQuery.data.counts).map(([k, v]) => (
              <div key={k} className="card">
                <p className="text-xs text-slate-500 capitalize">{k.replace(/_/g, " ")}</p>
                <p className="text-2xl font-bold text-navy mt-1">{v}</p>
              </div>
            ))}
          </div>
          <div className="card space-y-2.5">
            <h2 className="font-bold text-navy text-base">{t(lang, "adminRecentAudits")}</h2>
            {dashQuery.data.recent_audit_logs.map((log) => (
              <div key={log.id} className="flex flex-wrap justify-between gap-2 text-xs p-2.5 rounded-lg bg-surface">
                <span className="font-semibold text-navy">{log.action}</span>
                <span className="text-slate-600">{log.resource}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "services" && (
        <div className="space-y-5">
          <form onSubmit={handleAddService} className="card space-y-3">
            <h2 className="font-bold text-navy flex items-center gap-2"><Plus className="h-4 w-4 text-teal" /> {t(lang, "adminAddService")}</h2>
            <div className="grid sm:grid-cols-3 gap-3">
              <input required placeholder="slug" value={newSvc.slug} onChange={(e) => setNewSvc({ ...newSvc, slug: e.target.value })} className="input-field text-sm" />
              <select value={newSvc.category} onChange={(e) => setNewSvc({ ...newSvc, category: e.target.value })} className="input-field text-sm">
                <option value="identity">identity</option>
                <option value="education">education</option>
                <option value="certificates">certificates</option>
                <option value="employment">employment</option>
                <option value="agriculture">agriculture</option>
                <option value="welfare">welfare</option>
                <option value="healthcare">healthcare</option>
                <option value="banking">banking</option>
              </select>
              <input placeholder="https://" value={newSvc.officialWebsite} onChange={(e) => setNewSvc({ ...newSvc, officialWebsite: e.target.value })} className="input-field text-sm" />
              <input required placeholder="EN" value={newSvc.titleEn} onChange={(e) => setNewSvc({ ...newSvc, titleEn: e.target.value })} className="input-field text-sm" />
              <input placeholder="TA" value={newSvc.titleTa} onChange={(e) => setNewSvc({ ...newSvc, titleTa: e.target.value })} className="input-field text-sm" />
              <input required placeholder="Description" value={newSvc.descEn} onChange={(e) => setNewSvc({ ...newSvc, descEn: e.target.value })} className="input-field text-sm" />
            </div>
            <button type="submit" className="btn-teal !py-2 !min-h-[40px]">{t(lang, "adminAddServiceBtn")}</button>
          </form>
          <div className="card space-y-2">
            {(servicesQuery.data?.services || []).map((svc) => (
              <div key={svc.id} className="flex items-center justify-between gap-3 p-3 rounded-xl bg-surface text-sm">
                <div>
                  <p className="font-semibold text-navy">{pickText(svc.title, lang)}</p>
                  <p className="text-xs text-slate-500">{svc.slug} · {svc.category}</p>
                </div>
                <button type="button" onClick={() => void handleDeleteService(svc.id)} aria-label={t(lang, "delete")} className="p-2 rounded-lg hover:bg-red-50 text-slate-500 hover:text-red-700">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "sources" && (
        <div className="space-y-5">
          <form onSubmit={handleAddSource} className="card space-y-3">
            <h2 className="font-bold text-navy flex items-center gap-2"><BookOpen className="h-4 w-4 text-teal" /> {t(lang, "adminAddSource")}</h2>
            <div className="grid sm:grid-cols-3 gap-3">
              <input required placeholder={t(lang, "labelSubject")} value={newSrc.title} onChange={(e) => setNewSrc({ ...newSrc, title: e.target.value })} className="input-field text-sm" />
              <input required placeholder="https://" value={newSrc.url} onChange={(e) => setNewSrc({ ...newSrc, url: e.target.value })} className="input-field text-sm" />
              <input required placeholder={t(lang, "departmentLabel")} value={newSrc.authority} onChange={(e) => setNewSrc({ ...newSrc, authority: e.target.value })} className="input-field text-sm" />
            </div>
            <button type="submit" className="btn-primary !py-2 !min-h-[40px]">{t(lang, "adminSaveSourceBtn")}</button>
          </form>
          <div className="card space-y-2">
            {(sourcesQuery.data?.sources || []).map((sr) => (
              <div key={sr.id} className="p-3 rounded-xl bg-surface text-xs flex flex-wrap justify-between gap-2">
                <div>
                  <p className="font-bold text-navy">{sr.title}</p>
                  <p className="text-slate-600">{sr.authority} · {sr.last_verified_date}</p>
                </div>
                <a href={sr.url} target="_blank" rel="noreferrer" className="text-teal font-semibold hover:underline">{sr.url}</a>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === "analytics" && analyticsQuery.data && (
        <div className="grid sm:grid-cols-2 gap-5">
          <div className="card space-y-3">
            <h2 className="font-bold text-navy flex items-center gap-2"><BarChart3 className="h-4 w-4 text-teal" /> {t(lang, "adminServicesByCat")}</h2>
            {Object.entries(analyticsQuery.data.services_by_category).map(([cat, cnt]) => (
              <div key={cat} className="space-y-1">
                <div className="flex justify-between text-xs font-medium capitalize"><span>{cat}</span><span>{cnt}</span></div>
                <div className="h-2.5 rounded-full bg-slate-100 overflow-hidden"><div className="h-full bg-teal rounded-full" style={{ width: `${Math.min(100, cnt * 25)}%` }} /></div>
              </div>
            ))}
          </div>
          <div className="card space-y-3">
            <h2 className="font-bold text-navy">{t(lang, "adminAggUsage")}</h2>
            <p className="text-sm text-slate-600">{t(lang, "conversationTitle")}: <strong>{analyticsQuery.data.total_messages}</strong></p>
            <p className="text-sm text-slate-600">{t(lang, "navDocuments")}: <strong>{analyticsQuery.data.total_documents_stored}</strong></p>
            <p className="text-sm text-slate-600">{t(lang, "navApplications")}: <strong>{analyticsQuery.data.total_applications_prepared}</strong></p>
            <p className="text-xs text-slate-500 pt-2 border-t border-slate-100">{t(lang, "adminPrivacyNote")}</p>
          </div>
        </div>
      )}
    </div>
  );
};
