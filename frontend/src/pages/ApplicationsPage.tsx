import React from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, Bell, Bookmark, Check, ExternalLink, FolderKanban, Lock, Trash2 } from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { api } from "../lib/api";
import { t } from "../lib/i18n";
import { ServiceCard } from "../components/ServiceCard";
import type { ApplicationRecord, NotificationItem, PublicService } from "../types";

const RequireAuthCard: React.FC<{ title: string }> = ({ title }) => {
  const { settings } = useAccessibility();
  const lang = settings.language;
  return (
    <div className="card max-w-lg mx-auto text-center py-10 space-y-3">
      <Lock className="h-8 w-8 text-teal mx-auto" />
      <h1 className="text-xl font-bold text-navy">{title}</h1>
      <p className="text-sm text-slate-600">{t(lang, "signInRequired")}</p>
      <div className="flex justify-center gap-3">
        <Link to="/login" className="btn-primary">{t(lang, "signIn")}</Link>
        <Link to="/register" className="btn-secondary">{t(lang, "register")}</Link>
      </div>
    </div>
  );
};

export const ApplicationsPage: React.FC = () => {
  const { user } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["my-applications", user?.id],
    queryFn: () => api.get<{ applications: ApplicationRecord[] }>("/applications"),
    enabled: Boolean(user),
  });

  if (!user) return <RequireAuthCard title={t(lang, "appsTitle")} />;

  const apps = data?.applications || [];
  const handleDelete = async (id: string) => {
    await api.delete(`/applications/${id}`);
    await qc.invalidateQueries({ queryKey: ["my-applications"] });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy">{t(lang, "appsTitle")}</h1>
          <p className="text-sm text-slate-600">{t(lang, "appsSub")}</p>
        </div>
        <Link to="/forms/wizard" className="btn-teal">{t(lang, "prepareNewForm")}</Link>
      </div>

      {isLoading ? (
        <div className="card h-40 animate-pulse bg-slate-100" />
      ) : apps.length === 0 ? (
        <div className="card text-center py-12 space-y-3">
          <FolderKanban className="h-10 w-10 text-teal mx-auto" />
          <p className="font-semibold text-navy">{t(lang, "noAppsYet")}</p>
          <p className="text-sm text-slate-600">{t(lang, "noAppsHint")}</p>
          <Link to="/forms/wizard?practice=1" className="btn-primary inline-flex">{t(lang, "tryPracticeBtn")}</Link>
        </div>
      ) : (
        <div className="space-y-3">
          {apps.map((app) => (
            <div key={app.id} className="card flex flex-wrap items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <Link to={`/applications/${app.id}`} className="font-bold text-navy hover:text-teal">{app.title}</Link>
                  <span className="badge-sample">{app.is_practice_mode ? t(lang, "practiceDraftBadge") : t(lang, "preparedNotSubmitted")}</span>
                </div>
                <p className="text-xs text-slate-500">{t(lang, "officialRefNone")}</p>
              </div>
              <div className="flex items-center gap-2">
                <Link to={`/applications/${app.id}`} className="btn-secondary !py-2 !min-h-[38px]">{t(lang, "details")}</Link>
                <button type="button" onClick={() => void handleDelete(app.id)} aria-label={t(lang, "delete")} className="p-2.5 rounded-xl border border-navy-100 text-slate-500 hover:bg-red-50 hover:text-red-700">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export const ApplicationDetailPage: React.FC = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const { data, isLoading } = useQuery({
    queryKey: ["application-detail", id],
    queryFn: () => api.get<{ application: ApplicationRecord }>(`/applications/${id}`),
    enabled: Boolean(user && id),
  });

  if (!user) return <RequireAuthCard title={t(lang, "appDetailsTitle")} />;
  if (isLoading) return <div className="card h-48 animate-pulse bg-slate-100" />;
  const app = data?.application;
  if (!app) return <div className="card">{t(lang, "appNotFound")}</div>;

  return (
    <div className="space-y-5">
      <Link to="/applications" className="inline-flex items-center gap-1.5 text-sm font-semibold text-teal hover:underline">
        <ArrowLeft className="h-4 w-4" /> {t(lang, "backToApps")}
      </Link>
      <div className="card space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1 className="text-2xl font-bold text-navy">{app.title}</h1>
          <span className="badge-sample">{app.is_practice_mode ? t(lang, "practiceDraftBadge") : t(lang, "preparedNotSubmitted")}</span>
        </div>
        <div className="rounded-xl bg-accent-50 border border-accent-100 p-3 text-xs text-accent-700">
          {t(lang, "draftNotice")}
        </div>
        {app.official_website && (
          <a href={app.official_website} target="_blank" rel="noreferrer" className="btn-teal inline-flex">
            {t(lang, "officialPortal")} <ExternalLink className="h-4 w-4" />
          </a>
        )}
        <div className="grid sm:grid-cols-2 gap-3 pt-2">
          {Object.entries(app.form_values || {}).map(([k, v]) => (
            <div key={k} className="p-3 rounded-xl bg-surface">
              <p className="text-xs text-slate-500 capitalize">{k.replace(/_/g, " ")}</p>
              <p className="text-sm font-semibold text-navy break-words">{String(v)}</p>
            </div>
          ))}
        </div>
        <div className="pt-3 border-t border-slate-100 space-y-2">
          <h2 className="font-bold text-sm text-navy">{t(lang, "timelineTitle")}</h2>
          {app.timeline.map((tItem, idx) => (
            <div key={idx} className="text-xs p-3 rounded-xl bg-surface">
              <p className="font-semibold text-navy">{tItem.event}</p>
              <p className="text-slate-600">{tItem.detail}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export const SavedServicesPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const { data } = useQuery({
    queryKey: ["services-saved"],
    queryFn: () => api.get<{ items: PublicService[] }>("/services"),
  });

  if (!user) return <RequireAuthCard title={t(lang, "savedServicesTitle")} />;
  const saved = (data?.items || []).filter((s) => user.saved_services?.includes(s.id));

  const toggleSave = async (serviceId: string) => {
    const next = user.saved_services.filter((id) => id !== serviceId);
    await api.patch("/user/profile", { saved_services: next });
    await refreshUser();
  };

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-navy flex items-center gap-2">
        <Bookmark className="h-6 w-6 text-teal" /> {t(lang, "savedServicesTitle")}
      </h1>
      {saved.length === 0 ? (
        <div className="card text-center py-10 space-y-2">
          <p className="font-semibold text-navy">{t(lang, "noSavedServices")}</p>
          <Link to="/services" className="btn-teal inline-flex">{t(lang, "browseExplorer")}</Link>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {saved.map((svc) => (
            <ServiceCard key={svc.id} service={svc} language={lang} isSaved onToggleSave={toggleSave} />
          ))}
        </div>
      )}
    </div>
  );
};

export const NotificationsPage: React.FC = () => {
  const { user } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const qc = useQueryClient();
  const { data } = useQuery({
    queryKey: ["notifications-page", user?.id],
    queryFn: () => api.get<{ notifications: NotificationItem[] }>("/notifications"),
    enabled: Boolean(user),
  });

  if (!user) return <RequireAuthCard title={t(lang, "notificationsTitle")} />;
  const items = data?.notifications || [];

  const markRead = async (id: string) => {
    await api.patch(`/notifications/${id}`, { is_read: true });
    await qc.invalidateQueries({ queryKey: ["notifications-page"] });
  };

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-bold text-navy flex items-center gap-2">
        <Bell className="h-6 w-6 text-teal" /> {t(lang, "notificationsTitle")}
      </h1>
      {items.length === 0 ? (
        <div className="card text-sm text-slate-600">{t(lang, "noNotifications")}</div>
      ) : (
        <div className="space-y-3">
          {items.map((n) => (
            <div key={n.id} className={`card flex items-start justify-between gap-4 ${n.is_read ? "opacity-75" : "border-l-4 border-l-teal"}`}>
              <div>
                <h2 className="font-semibold text-navy text-sm">{n.title}</h2>
                <p className="text-sm text-slate-600 mt-0.5">{n.message}</p>
              </div>
              {!n.is_read && (
                <button type="button" onClick={() => void markRead(n.id)} className="btn-secondary !py-1.5 !px-3 !min-h-[36px] shrink-0">
                  <Check className="h-4 w-4" /> {t(lang, "markRead")}
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
