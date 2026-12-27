import React, { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Bell,
  Bookmark,
  Compass,
  Contrast,
  FileSearch,
  FileSpreadsheet,
  FolderKanban,
  HelpCircle,
  Home,
  Languages,
  LogIn,
  LogOut,
  Menu,
  Mic,
  Settings,
  ShieldCheck,
  UserCircle2,
  WifiOff,
  X,
} from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { useAuth } from "../contexts/AuthContext";
import { SUPPORTED_LANGUAGES, t } from "../lib/i18n";

export const Layout: React.FC = () => {
  const { settings, setLanguage, updateSettings } = useAccessibility();
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isOffline, setIsOffline] = useState(() => !navigator.onLine);
  const lang = settings.language;

  useEffect(() => {
    const onOnline = () => setIsOffline(false);
    const onOffline = () => setIsOffline(true);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, []);

  const navItems = [
    { to: "/dashboard", label: t(lang, "navHome"), icon: Home },
    { to: "/assistant", label: t(lang, "navAssistant"), icon: Mic },
    { to: "/services", label: t(lang, "navServices"), icon: Compass },
    { to: "/eligibility", label: t(lang, "navEligibility"), icon: ShieldCheck },
    { to: "/forms/wizard", label: t(lang, "navForms"), icon: FileSpreadsheet },
    { to: "/documents/upload", label: t(lang, "navDocuments"), icon: FileSearch },
    { to: "/applications", label: t(lang, "navApplications"), icon: FolderKanban },
    { to: "/saved-services", label: t(lang, "navSaved"), icon: Bookmark },
    { to: "/notifications", label: t(lang, "navNotifications"), icon: Bell },
    { to: "/support", label: t(lang, "navSupport"), icon: HelpCircle },
    { to: "/settings/accessibility", label: t(lang, "navSettings"), icon: Settings },
    { to: "/profile", label: t(lang, "navProfile"), icon: UserCircle2 },
  ];

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-surface text-navy flex flex-col">
      <a href="#main-content" className="skip-link">
        {t(lang, "skipToContent")}
      </a>

      {/* Offline status indicator */}
      {isOffline && (
        <div
          role="status"
          aria-live="polite"
          className="bg-accent text-navy px-4 py-2 text-sm font-semibold flex items-center justify-center gap-2"
        >
          <WifiOff className="h-4 w-4 shrink-0" aria-hidden="true" />
          <span>{t(lang, "offlineBanner")}</span>
        </div>
      )}

      <div className="flex flex-1 min-h-0">
        {/* Desktop Sidebar */}
        <aside
          aria-label="Primary sidebar navigation"
          className="hidden lg:flex lg:w-64 lg:flex-col lg:shrink-0 bg-navy text-white border-r border-navy-800"
        >
          <div className="p-5 border-b border-white/10">
            <Link to="/dashboard" className="flex items-center gap-3 focus-visible:outline-accent">
              <img src="/icon.svg" alt="" className="h-10 w-10 rounded-xl shrink-0" />
              <div className="min-w-0">
                <span className="block font-bold tracking-tight text-base leading-tight">ACCESSMATE AI</span>
                <span className="block text-xs text-teal-100 truncate">{t(lang, "tagline")}</span>
              </div>
            </Link>
          </div>

          <nav className="flex-1 overflow-y-auto p-3 space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium min-h-[44px] transition ${
                      isActive
                        ? "bg-teal text-white shadow-card"
                        : "text-slate-200 hover:bg-white/10 hover:text-white"
                    }`
                  }
                >
                  <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                  <span className="truncate">{item.label}</span>
                </NavLink>
              );
            })}
            <NavLink
              to={user?.is_admin ? "/admin" : "/admin/login"}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium min-h-[44px] transition mt-4 border-t border-white/10 pt-3 ${
                  isActive ? "bg-accent text-navy font-semibold" : "text-amber-200 hover:bg-white/10"
                }`
              }
            >
              <ShieldCheck className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{t(lang, "navAdmin")}</span>
            </NavLink>
          </nav>

          <div className="p-4 border-t border-white/10 text-xs text-slate-300 space-y-2">
            {user ? (
              <div className="space-y-2">
                <p className="font-semibold text-white truncate">{user.full_name}</p>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="w-full flex items-center justify-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 px-3 py-2 min-h-[40px] text-white font-medium"
                >
                  <LogOut className="h-4 w-4" aria-hidden="true" />
                  {t(lang, "signOut")}
                </button>
              </div>
            ) : (
              <Link
                to="/login"
                className="w-full flex items-center justify-center gap-2 rounded-xl bg-accent text-navy px-3 py-2.5 min-h-[44px] font-semibold hover:bg-amber-300"
              >
                <LogIn className="h-4 w-4" aria-hidden="true" />
                {t(lang, "signIn")}
              </Link>
            )}
          </div>
        </aside>

        {/* Main column */}
        <div className="flex-1 flex flex-col min-w-0">
          {/* Top Bar */}
          <header className="sticky top-0 z-30 bg-white border-b border-navy-100 px-4 lg:px-6 h-16 flex items-center justify-between gap-3">
            <div className="flex items-center gap-3 min-w-0">
              <button
                type="button"
                onClick={() => setMobileMenuOpen(true)}
                aria-label={t(lang, "openMenu")}
                className="lg:hidden inline-flex items-center justify-center h-11 w-11 rounded-xl border border-navy-100 text-navy hover:bg-surface"
              >
                <Menu className="h-5 w-5" aria-hidden="true" />
              </button>
              <Link to="/dashboard" className="lg:hidden flex items-center gap-2 min-w-0">
                <img src="/icon.svg" alt="" className="h-8 w-8 rounded-lg" />
                <span className="font-bold text-navy truncate">ACCESSMATE AI</span>
              </Link>
              <span className="hidden xl:inline-flex items-center gap-2 text-xs font-medium text-teal-700 bg-teal-50 px-3 py-1.5 rounded-full border border-teal-100 whitespace-nowrap">
                <ShieldCheck className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                {t(lang, "privacyNotice")}
              </span>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              {/* Quick language selector */}
              <div className="flex items-center gap-1 rounded-xl border border-navy-100 bg-surface px-2 min-h-[40px]">
                <Languages className="h-4 w-4 text-teal shrink-0" aria-hidden="true" />
                <label htmlFor="header-lang-select" className="sr-only">
                  {t(lang, "selectLanguage")}
                </label>
                <select
                  id="header-lang-select"
                  value={lang}
                  onChange={(e) => setLanguage(e.target.value as "en" | "ta" | "hi")}
                  className="bg-transparent text-sm font-medium text-navy py-1 focus:outline-none cursor-pointer"
                >
                  {SUPPORTED_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.nativeName}
                    </option>
                  ))}
                </select>
              </div>

              {/* Quick Contrast Toggle */}
              <button
                type="button"
                onClick={() => void updateSettings({ high_contrast: !settings.high_contrast })}
                aria-pressed={settings.high_contrast}
                aria-label={t(lang, "highContrast")}
                title={t(lang, "highContrast")}
                className={`inline-flex items-center justify-center h-10 w-10 rounded-xl border transition ${
                  settings.high_contrast
                    ? "bg-navy text-accent border-accent"
                    : "bg-white text-navy border-navy-100 hover:bg-surface"
                }`}
              >
                <Contrast className="h-4 w-4" aria-hidden="true" />
              </button>

              {/* Quick Text Size Bump */}
              <button
                type="button"
                onClick={() =>
                  void updateSettings({
                    text_scale: settings.text_scale >= 1.3 ? 1.0 : Number((settings.text_scale + 0.15).toFixed(2)),
                  })
                }
                aria-label={`${t(lang, "textSize")}: ${Math.round(settings.text_scale * 100)}%`}
                title={`${t(lang, "textSize")}: ${Math.round(settings.text_scale * 100)}%`}
                className="inline-flex items-center justify-center h-10 px-2.5 rounded-xl border border-navy-100 bg-white text-xs font-bold text-navy hover:bg-surface"
              >
                A+
              </button>
            </div>
          </header>

          {/* Main Content */}
          <main id="main-content" className="flex-1 p-4 sm:p-6 lg:p-8 pb-24 lg:pb-10 max-w-7xl w-full mx-auto">
            <Outlet />
          </main>

          {/* Honest footer */}
          <footer className="hidden lg:block border-t border-navy-100 bg-white px-6 py-4 text-xs text-slate-600">
            <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-2">
              <span>{t(lang, "footerText")}</span>
              <span>{t(lang, "draftNotice")}</span>
            </div>
          </footer>
        </div>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile quick navigation"
        className="lg:hidden fixed bottom-0 inset-x-0 z-30 bg-white border-t border-navy-100 grid grid-cols-5 h-16 shadow-elevated"
      >
        {[
          { to: "/dashboard", label: t(lang, "navHome"), icon: Home },
          { to: "/services", label: t(lang, "navServices"), icon: Compass },
          { to: "/assistant", label: t(lang, "navMobileVoice"), icon: Mic, highlight: true },
          { to: "/documents/upload", label: t(lang, "navMobileDocs"), icon: FileSearch },
          { to: "/applications", label: t(lang, "navMobileApps"), icon: FolderKanban },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex flex-col items-center justify-center gap-0.5 text-[11px] font-medium ${
                  item.highlight
                    ? "text-teal font-bold"
                    : isActive
                      ? "text-navy font-semibold"
                      : "text-slate-500"
                }`
              }
            >
              <span
                className={
                  item.highlight
                    ? "inline-flex items-center justify-center h-9 w-9 rounded-full bg-teal text-white shadow-card -mt-3"
                    : ""
                }
              >
                <Icon className="h-5 w-5" aria-hidden="true" />
              </span>
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Mobile Slide-Over Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex" role="dialog" aria-modal="true" aria-label="Navigation menu">
          <button
            type="button"
            aria-label="Close navigation menu"
            className="fixed inset-0 bg-navy/50"
            onClick={() => setMobileMenuOpen(false)}
          />
          <div className="relative w-72 max-w-[85vw] bg-navy text-white h-full flex flex-col shadow-elevated">
            <div className="flex items-center justify-between p-4 border-b border-white/10">
              <span className="font-bold">ACCESSMATE AI</span>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(false)}
                aria-label="Close menu"
                className="h-10 w-10 rounded-xl inline-flex items-center justify-center hover:bg-white/10"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto p-3 space-y-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    onClick={() => setMobileMenuOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium min-h-[44px] ${
                        isActive ? "bg-teal text-white" : "text-slate-200 hover:bg-white/10"
                      }`
                    }
                  >
                    <Icon className="h-4 w-4" aria-hidden="true" />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
              <NavLink
                to={user?.is_admin ? "/admin" : "/admin/login"}
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium text-amber-200 hover:bg-white/10 min-h-[44px]"
              >
                <ShieldCheck className="h-4 w-4" aria-hidden="true" />
                <span>{t(lang, "navAdmin")}</span>
              </NavLink>
            </div>
            <div className="p-4 border-t border-white/10">
              {user ? (
                <button
                  type="button"
                  onClick={() => {
                    setMobileMenuOpen(false);
                    void handleLogout();
                  }}
                  className="btn-secondary w-full"
                >
                  <LogOut className="h-4 w-4" />
                  {t(lang, "signOut")}
                </button>
              ) : (
                <Link to="/login" onClick={() => setMobileMenuOpen(false)} className="btn-accent w-full">
                  <LogIn className="h-4 w-4" />
                  {t(lang, "signIn")}
                </Link>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
