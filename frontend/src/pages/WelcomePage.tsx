import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  Compass,
  FileSearch,
  FileSpreadsheet,
  Mic,
  ShieldCheck,
  Sparkles,
  Volume2,
} from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { SUPPORTED_LANGUAGES, t } from "../lib/i18n";

export const WelcomePage: React.FC = () => {
  const { settings, setLanguage } = useAccessibility();
  const lang = settings.language;
  const [showSplash, setShowSplash] = useState(true);

  useEffect(() => {
    const timer = window.setTimeout(() => setShowSplash(false), settings.reduced_motion ? 0 : 650);
    return () => window.clearTimeout(timer);
  }, [settings.reduced_motion]);

  if (showSplash && !settings.reduced_motion) {
    return (
      <div className="min-h-screen bg-navy text-white flex flex-col items-center justify-center p-6 text-center">
        <motion.img
          src="/icon.svg"
          alt="ACCESSMATE AI"
          className="h-20 w-20 rounded-2xl mb-5 shadow-elevated"
          initial={{ scale: 0.85, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ duration: 0.3 }}
        />
        <h1 className="text-3xl font-bold tracking-tight">{t(lang, "brand")}</h1>
        <p className="text-teal-100 mt-2 text-base">{t(lang, "tagline")}</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-surface text-navy flex flex-col">
      <a href="#welcome-main" className="skip-link">
        {t(lang, "skipToContent")}
      </a>

      <header className="bg-white border-b border-navy-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <img src="/icon.svg" alt="" className="h-9 w-9 rounded-xl" />
            <div>
              <span className="font-bold text-navy text-base block leading-tight">{t(lang, "brand")}</span>
              <span className="text-xs text-teal block">{t(lang, "tagline")}</span>
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3">
            <div role="group" aria-label={t(lang, "selectLanguage")} className="hidden sm:flex items-center gap-1 bg-surface p-1 rounded-xl border border-navy-100">
              {SUPPORTED_LANGUAGES.map((l) => (
                <button
                  key={l.code}
                  type="button"
                  onClick={() => setLanguage(l.code)}
                  aria-pressed={lang === l.code}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition min-h-[32px] ${
                    lang === l.code ? "bg-navy text-white" : "text-navy hover:bg-white"
                  }`}
                >
                  {l.nativeName}
                </button>
              ))}
            </div>
            <Link to="/login" className="btn-secondary !py-2 !px-4 !min-h-[40px]">
              {t(lang, "signIn")}
            </Link>
            <Link to="/onboarding" className="btn-primary !py-2 !px-4 !min-h-[40px]">
              {t(lang, "getStarted")}
            </Link>
          </div>
        </div>
      </header>

      <main id="welcome-main" className="flex-1">
        <section className="max-w-7xl mx-auto px-4 sm:px-6 py-12 lg:py-20 grid lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center gap-2 rounded-full bg-teal-50 border border-teal-100 px-3.5 py-1.5 text-xs font-semibold text-teal-800">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              {t(lang, "hackathonBadge")}
            </div>

            <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-navy leading-tight">
              {t(lang, "welcomeHeroTitleStart")}{" "}
              <span className="text-teal">{t(lang, "welcomeHeroTitleAccent")}</span>{" "}
              {t(lang, "welcomeHeroTitleEnd")}
            </h1>

            <p className="text-base sm:text-lg text-slate-600 max-w-2xl leading-relaxed">
              {t(lang, "heroSubtitle")}
            </p>

            <div className="flex sm:hidden flex-wrap gap-2">
              {SUPPORTED_LANGUAGES.map((l) => (
                <button
                  key={l.code}
                  type="button"
                  onClick={() => setLanguage(l.code)}
                  aria-pressed={lang === l.code}
                  className={`px-4 py-2 rounded-xl text-sm font-semibold border min-h-[44px] ${
                    lang === l.code ? "bg-navy text-white border-navy" : "bg-white text-navy border-navy-100"
                  }`}
                >
                  {l.nativeName}
                </button>
              ))}
            </div>

            <div className="flex flex-wrap gap-3 pt-2">
              <Link to="/assistant" className="btn-teal text-base px-6 py-3.5">
                <Mic className="h-5 w-5" aria-hidden="true" />
                {t(lang, "startVoice")}
              </Link>
              <Link to="/dashboard" className="btn-primary text-base px-6 py-3.5">
                {t(lang, "navHome")}
                <ArrowRight className="h-5 w-5" aria-hidden="true" />
              </Link>
              <Link to="/onboarding" className="btn-secondary text-base px-6 py-3.5">
                {t(lang, "accessibilitySetup")}
              </Link>
            </div>

            <p className="text-xs text-slate-500 flex items-center gap-2 pt-1">
              <ShieldCheck className="h-4 w-4 text-teal shrink-0" aria-hidden="true" />
              {t(lang, "privacyNotice")} {t(lang, "draftNotice")}
            </p>
          </div>

          <div className="lg:col-span-5">
            <div className="card p-6 space-y-5 border-navy-100 shadow-elevated">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold uppercase tracking-wider text-teal">
                  {t(lang, "exampleVoiceLabel")}
                </span>
                <span className="badge-verified">{t(lang, "exampleVoiceLangs")}</span>
              </div>
              <div className="rounded-xl bg-surface p-4 border border-navy-100">
                <p className="text-xs text-slate-500 mb-1 flex items-center gap-1.5">
                  <Mic className="h-3.5 w-3.5 text-teal" /> {t(lang, "exampleUserCue")}
                </p>
                <p className="font-semibold text-navy">{t(lang, "exampleUserPhrase")}</p>
              </div>
              <div className="rounded-xl bg-navy text-white p-4 space-y-2">
                <p className="text-xs text-accent font-semibold flex items-center gap-1.5">
                  <Volume2 className="h-3.5 w-3.5" /> {t(lang, "exampleReplyCue")}
                </p>
                <p className="text-sm leading-relaxed text-slate-100">{t(lang, "exampleReplyText")}</p>
              </div>
              <div className="grid grid-cols-3 gap-2 text-center text-xs font-medium">
                <Link to="/services" className="rounded-xl bg-teal-50 text-teal-800 p-2.5 hover:bg-teal-100 transition">
                  {t(lang, "chipVerified")}
                </Link>
                <Link to="/eligibility" className="rounded-xl bg-surface text-navy p-2.5 hover:bg-navy-50 transition">
                  {t(lang, "chipEligibility")}
                </Link>
                <Link to="/forms/wizard" className="rounded-xl bg-accent-50 text-accent-700 p-2.5 hover:bg-accent-100 transition">
                  {t(lang, "chipSmartForm")}
                </Link>
              </div>
            </div>
          </div>
        </section>

        <section className="max-w-7xl mx-auto px-4 sm:px-6 pb-16">
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {[
              { icon: Mic, title: t(lang, "modVoiceTitle"), desc: t(lang, "modVoiceDesc"), to: "/assistant" },
              { icon: Compass, title: t(lang, "modServicesTitle"), desc: t(lang, "modServicesDesc"), to: "/services" },
              { icon: FileSpreadsheet, title: t(lang, "modFormsTitle"), desc: t(lang, "modFormsDesc"), to: "/forms/wizard" },
              { icon: FileSearch, title: t(lang, "modDocsTitle"), desc: t(lang, "modDocsDesc"), to: "/documents/upload" },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <Link key={item.to} to={item.to} className="card hover:shadow-elevated transition group">
                  <div className="h-11 w-11 rounded-xl bg-teal-50 text-teal flex items-center justify-center mb-4">
                    <Icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <h2 className="font-semibold text-navy text-base mb-1.5 group-hover:text-teal transition">
                    {item.title}
                  </h2>
                  <p className="text-sm text-slate-600">{item.desc}</p>
                </Link>
              );
            })}
          </div>
        </section>
      </main>

      <footer className="bg-white border-t border-navy-100 py-5 px-4 sm:px-6 text-xs text-slate-600">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-2">
          <span>{t(lang, "footerText")}</span>
          <span>{t(lang, "footerPromises")}</span>
        </div>
      </footer>
    </div>
  );
};
