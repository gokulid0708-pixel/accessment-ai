import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  Bell,
  Bookmark,
  Compass,
  FileSearch,
  FileSpreadsheet,
  HelpCircle,
  Mic,
  Search,
  ShieldCheck,
  SlidersHorizontal,
} from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { pickText, t } from "../lib/i18n";
import { ServiceCard } from "../components/ServiceCard";
import { UniversalNavigator } from "../components/UniversalNavigator";
import type { FormDraft, NotificationItem, PublicService } from "../types";

export const DashboardPage: React.FC = () => {
  const { settings } = useAccessibility();
  const { user, refreshUser } = useAuth();
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState("");
  const lang = settings.language;

  const servicesQuery = useQuery({
    queryKey: ["services", "all"],
    queryFn: () => api.get<{ items: PublicService[] }>("/services"),
  });

  const draftsQuery = useQuery({
    queryKey: ["drafts", user?.id],
    queryFn: () => api.get<{ drafts: FormDraft[] }>("/forms/drafts"),
    enabled: Boolean(user),
  });

  const notifQuery = useQuery({
    queryKey: ["notifications", user?.id],
    queryFn: () => api.get<{ notifications: NotificationItem[]; unread_count: number }>("/notifications"),
    enabled: Boolean(user),
  });

  const allServices = servicesQuery.data?.items || [];
  const popular = allServices.filter((s) => s.is_popular).slice(0, 4);
  const recentIds = user?.recently_viewed || [];
  const recentServices = recentIds
    .map((id) => allServices.find((s) => s.id === id))
    .filter((s): s is PublicService => Boolean(s))
    .slice(0, 3);
  const savedIds = user?.saved_services || [];

  const handleToggleSave = async (serviceId: string) => {
    if (!user) {
      navigate("/login");
      return;
    }
    const next = savedIds.includes(serviceId)
      ? savedIds.filter((id) => id !== serviceId)
      : [...savedIds, serviceId];
    await api.patch("/user/profile", { saved_services: next });
    await refreshUser();
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    navigate(`/services?q=${encodeURIComponent(searchQuery.trim())}`);
  };

  return (
    <div className="space-y-8">
      <section className="card bg-navy text-white border-navy-800 p-6 sm:p-8 shadow-elevated">
        <div className="grid lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-8 space-y-4">
            <p className="text-xs font-semibold uppercase tracking-wider text-accent">
              {t(lang, "brand")} · {t(lang, "tagline")}
            </p>
            <h1 className="text-2xl sm:text-3xl font-bold leading-tight">
              {user ? t(lang, "welcomeUser", { name: user.full_name }) : t(lang, "welcomeToApp")}
            </h1>
            <p className="text-slate-200 text-sm sm:text-base max-w-2xl">{t(lang, "heroSubtitle")}</p>

            <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-2 max-w-xl pt-1">
              <div className="relative flex-1">
                <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" aria-hidden="true" />
                <label htmlFor="dashboard-search" className="sr-only">{t(lang, "search")}</label>
                <input
                  id="dashboard-search"
                  type="search"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder={t(lang, "searchPlaceholder")}
                  className="w-full rounded-xl bg-white text-navy pl-10 pr-4 py-3 min-h-[46px] text-sm placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-accent"
                />
              </div>
              <button type="submit" className="btn-accent shrink-0">{t(lang, "search")}</button>
            </form>
          </div>

          <div className="lg:col-span-4 flex flex-col items-center lg:items-end gap-3">
            <Link
              to="/assistant"
              className="w-full lg:w-auto flex items-center justify-center gap-3 rounded-2xl bg-teal hover:bg-teal-700 text-white px-6 py-5 font-semibold shadow-elevated transition min-h-[68px]"
            >
              <span className="h-11 w-11 rounded-full bg-white/15 flex items-center justify-center">
                <Mic className="h-6 w-6" aria-hidden="true" />
              </span>
              <div className="text-left">
                <span className="block text-base">{t(lang, "startVoice")}</span>
                <span className="block text-xs text-teal-100">{t(lang, "voiceHintSub")}</span>
              </div>
            </Link>
            <Link to="/forms/wizard?practice=1" className="text-xs text-amber-200 hover:underline font-medium">
              {t(lang, "tryPracticeLink")}
            </Link>
          </div>
        </div>
      </section>

      <UniversalNavigator activeStep="discover" />

        <section aria-label={t(lang, "quickSettingsTitle")} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-stretch">
        {[
          { to: "/services", icon: Compass, title: t(lang, "navServices"), sub: t(lang, "quickServicesSub") },
          { to: "/eligibility", icon: ShieldCheck, title: t(lang, "quickEligibilityTitle"), sub: t(lang, "quickEligibilitySub") },
          { to: "/forms/wizard", icon: FileSpreadsheet, title: t(lang, "quickFormsTitle"), sub: t(lang, "quickFormsSub") },
          { to: "/documents/upload", icon: FileSearch, title: t(lang, "quickDocsTitle"), sub: t(lang, "quickDocsSub") },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <Link key={item.to} to={item.to} className="card h-full hover:shadow-elevated transition flex items-start gap-3">
              <span className="h-10 w-10 rounded-xl bg-teal-50 text-teal flex items-center justify-center shrink-0">
                <Icon className="h-5 w-5" aria-hidden="true" />
              </span>
              <div className="min-w-0">
                <span className="block font-semibold text-navy text-sm">{item.title}</span>
                <span className="block text-xs text-slate-500 mt-0.5">{item.sub}</span>
              </div>
            </Link>
          );
        })}
      </section>

      {user && (
        <section className="grid lg:grid-cols-3 gap-5">
          <div className="lg:col-span-2 card space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-navy">{t(lang, "continueDraft")}</h2>
              <Link to="/applications" className="text-xs font-semibold text-teal hover:underline">{t(lang, "viewAll")} →</Link>
            </div>
            {(draftsQuery.data?.drafts || []).length === 0 ? (
              <p className="text-sm text-slate-600 py-3">{t(lang, "noDraftsYet")}</p>
            ) : (
              <div className="space-y-2.5">
                {draftsQuery.data!.drafts.slice(0, 3).map((d) => (
                  <Link
                    key={d.id}
                    to={`/forms/wizard?draft=${d.id}&service=${d.service_id}`}
                    className="flex items-center justify-between gap-3 p-3.5 rounded-xl bg-surface hover:bg-navy-50 transition"
                  >
                    <div>
                      <span className="font-semibold text-sm text-navy block">
                        {t(lang, "navForms")} ({d.template_id.replace("tpl-", "")})
                        {d.is_practice_mode && <span className="ml-2 badge-sample">{t(lang, "practiceBadge")}</span>}
                      </span>
                      <span className="text-xs text-slate-600">
                        {t(lang, "draftProgress", { pct: d.completion_percentage, status: d.status })}
                      </span>
                    </div>
                    <ArrowRight className="h-4 w-4 text-teal shrink-0" aria-hidden="true" />
                  </Link>
                ))}
              </div>
            )}
          </div>

          <div className="card space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-navy flex items-center gap-2">
                <Bell className="h-4 w-4 text-teal" aria-hidden="true" />
                {t(lang, "updatesTitle")}
              </h2>
              <Link to="/notifications" className="text-xs font-semibold text-teal hover:underline">
                {t(lang, "unreadCount", { count: notifQuery.data?.unread_count || 0 })}
              </Link>
            </div>
            {(notifQuery.data?.notifications || []).slice(0, 3).map((n) => (
              <div key={n.id} className="p-3 rounded-xl bg-surface text-sm">
                <p className="font-semibold text-navy text-xs">{n.title}</p>
                <p className="text-xs text-slate-600 mt-0.5">{n.message}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="space-y-4">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-xl font-bold text-navy">{t(lang, "popularServices")}</h2>
          <Link to="/services" className="text-sm font-semibold text-teal hover:underline">
            {t(lang, "browseAllServices", { count: allServices.length })}
          </Link>
        </div>
        {servicesQuery.isLoading ? (
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[1, 2, 3, 4].map((i) => <div key={i} className="card h-48 animate-pulse bg-slate-100" />)}
          </div>
        ) : servicesQuery.isError ? (
          <div role="alert" className="card border-red-200 bg-red-50 text-red-800 text-sm">{t(lang, "servicesLoadError")}</div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {popular.map((svc) => (
              <ServiceCard
                key={svc.id}
                service={svc}
                language={lang}
                isSaved={savedIds.includes(svc.id)}
                onToggleSave={handleToggleSave}
              />
            ))}
          </div>
        )}
      </section>

      <section className="grid lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 card space-y-3">
          <h2 className="text-lg font-bold text-navy">{t(lang, "recentlyViewed")}</h2>
          {recentServices.length === 0 ? (
            <p className="text-sm text-slate-600">
              {t(lang, "recentlyViewedEmpty")}{" "}
              <Link to="/services" className="text-teal font-semibold underline">{t(lang, "navServices")}</Link>
            </p>
          ) : (
            <div className="grid sm:grid-cols-3 gap-3">
              {recentServices.map((s) => (
                <Link key={s.id} to={`/services/${s.id}`} className="p-3 rounded-xl border border-navy-100 hover:border-teal transition text-sm font-medium text-navy">
                  {pickText(s.title, lang)}
                </Link>
              ))}
            </div>
          )}
        </div>

        <div className="card space-y-3">
          <h2 className="text-lg font-bold text-navy">{t(lang, "quickSettingsTitle")}</h2>
          <div className="space-y-2">
            <Link to="/saved-services" className="flex items-center justify-between p-3 rounded-xl bg-surface hover:bg-navy-50 text-sm font-medium">
              <span className="flex items-center gap-2"><Bookmark className="h-4 w-4 text-teal" /> {t(lang, "navSaved")}</span>
              <span className="text-xs text-slate-500">{savedIds.length}</span>
            </Link>
            <Link to="/settings/accessibility" className="flex items-center justify-between p-3 rounded-xl bg-surface hover:bg-navy-50 text-sm font-medium">
              <span className="flex items-center gap-2"><SlidersHorizontal className="h-4 w-4 text-teal" /> {t(lang, "accessibilityControls")}</span>
              <ArrowRight className="h-4 w-4 text-slate-400" />
            </Link>
            <Link to="/support" className="flex items-center justify-between p-3 rounded-xl bg-surface hover:bg-navy-50 text-sm font-medium">
              <span className="flex items-center gap-2"><HelpCircle className="h-4 w-4 text-teal" /> {t(lang, "humanAssistance")}</span>
              <ArrowRight className="h-4 w-4 text-slate-400" />
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};
