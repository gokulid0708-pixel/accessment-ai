import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { AlertCircle, CheckCircle2, Lock, ShieldCheck } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { api } from "../lib/api";
import { SUPPORTED_LANGUAGES, t } from "../lib/i18n";

const AuthCardShell: React.FC<{
  title: string;
  subtitle: string;
  badge?: string;
  children: React.ReactNode;
}> = ({ title, subtitle, badge, children }) => {
  const { settings, setLanguage } = useAccessibility();
  const lang = settings.language;

  return (
    <div className="min-h-screen bg-surface text-navy flex flex-col">
      <header className="w-full max-w-6xl mx-auto px-4 sm:px-6 pt-5 flex flex-wrap items-center justify-between gap-3">
        <Link to="/welcome" className="flex items-center gap-2.5 min-w-0">
          <img src="/icon.svg" alt="" className="h-9 w-9 rounded-xl shrink-0" />
          <div className="min-w-0">
            <span className="block font-bold text-navy text-sm leading-tight truncate">{t(lang, "brand")}</span>
            <span className="block text-xs text-teal leading-tight truncate">{t(lang, "tagline")}</span>
          </div>
        </Link>
        <div role="group" aria-label={t(lang, "selectLanguage")} className="flex items-center gap-1 bg-white p-1 rounded-xl border border-navy-100 shadow-card">
          {SUPPORTED_LANGUAGES.map((l) => (
            <button
              key={l.code}
              type="button"
              onClick={() => setLanguage(l.code)}
              aria-pressed={lang === l.code}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition min-h-[34px] ${
                lang === l.code ? "bg-navy text-white" : "text-navy hover:bg-surface"
              }`}
            >
              {l.nativeName}
            </button>
          ))}
        </div>
      </header>

      <main className="flex-1 flex items-center justify-center p-4 sm:p-6">
        <div className="w-full max-w-md card p-6 sm:p-8 shadow-elevated space-y-5">
          <div className="text-center space-y-1.5">
            <h1 className="text-2xl font-bold text-navy tracking-tight">{title}</h1>
            <p className="text-sm text-slate-600 leading-relaxed">{subtitle}</p>
          </div>
          {badge && (
            <div className="rounded-xl bg-accent-50 border border-accent-100 px-3.5 py-2.5 text-xs font-semibold text-accent-700 flex items-start gap-2">
              <ShieldCheck className="h-4 w-4 shrink-0 mt-0.5" aria-hidden="true" />
              <span>{badge}</span>
            </div>
          )}
          {children}
        </div>
      </main>

      <footer className="py-4 px-4 text-center text-xs text-slate-500">
        {t(lang, "privacyNotice")}
      </footer>
    </div>
  );
};

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);

  const loginSchema = z.object({
    email: z.string().email(t(lang, "errValidEmail")),
    password: z.string().min(1, t(lang, "errEnterPassword")),
  });

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<z.infer<typeof loginSchema>>({ resolver: zodResolver(loginSchema) });

  const onSubmit = async (values: z.infer<typeof loginSchema>) => {
    setServerError(null);
    try {
      await login(values.email, values.password);
      navigate("/dashboard");
    } catch (err) {
      setServerError(err instanceof Error ? err.message : t(lang, "errEnterPassword"));
    }
  };

  return (
    <AuthCardShell title={t(lang, "authSignInTitle")} subtitle={t(lang, "authSignInSub")}>
      {serverError && (
        <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700 flex gap-2">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" aria-hidden="true" />
          <span>{serverError}</span>
        </div>
      )}
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        <div>
          <label htmlFor="login-email" className="block text-sm font-semibold mb-1">{t(lang, "labelEmail")}</label>
          <input id="login-email" type="email" autoComplete="email" className="input-field" {...register("email")} />
          {errors.email && <p role="alert" className="text-xs text-red-600 mt-1">{errors.email.message}</p>}
        </div>
        <div>
          <label htmlFor="login-password" className="block text-sm font-semibold mb-1">{t(lang, "labelPassword")}</label>
          <input id="login-password" type="password" autoComplete="current-password" className="input-field" {...register("password")} />
          {errors.password && <p role="alert" className="text-xs text-red-600 mt-1">{errors.password.message}</p>}
        </div>
        <button type="submit" disabled={isSubmitting} className="btn-primary w-full">
          <Lock className="h-4 w-4" aria-hidden="true" />
          {isSubmitting ? t(lang, "signingIn") : t(lang, "signIn")}
        </button>
      </form>
      <div className="flex items-center justify-between text-xs pt-2">
        <Link to="/forgot-password" className="text-teal font-medium hover:underline">{t(lang, "forgotPasswordLink")}</Link>
        <Link to="/register" className="text-navy font-semibold hover:underline">{t(lang, "register")}</Link>
      </div>
      <div className="text-center border-t border-slate-100 pt-3">
        <Link to="/dashboard" className="text-xs text-slate-500 hover:text-navy underline">{t(lang, "continueAsGuest")}</Link>
      </div>
    </AuthCardShell>
  );
};

export const RegisterPage: React.FC = () => {
  const { register: registerAccount } = useAuth();
  const { settings, setLanguage } = useAccessibility();
  const lang = settings.language;
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);

  const registerSchema = z.object({
    full_name: z.string().min(2, t(lang, "errEnterName")),
    email: z.string().email(t(lang, "errValidEmail")),
    phone: z.string().optional(),
    password: z.string().min(8, t(lang, "errPasswordLen")),
    preferred_language: z.enum(["en", "ta", "hi"]),
  });

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<z.infer<typeof registerSchema>>({
    resolver: zodResolver(registerSchema),
    defaultValues: { preferred_language: settings.language },
  });

  const onSubmit = async (values: z.infer<typeof registerSchema>) => {
    setServerError(null);
    try {
      await registerAccount(values);
      setLanguage(values.preferred_language);
      navigate("/onboarding");
    } catch (err) {
      setServerError(err instanceof Error ? err.message : t(lang, "errValidEmail"));
    }
  };

  return (
    <AuthCardShell title={t(lang, "authRegisterTitle")} subtitle={t(lang, "authRegisterSub")}>
      {serverError && (
        <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700 flex gap-2">
          <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" aria-hidden="true" />
          <span>{serverError}</span>
        </div>
      )}
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
        <div>
          <label htmlFor="reg-name" className="block text-sm font-semibold mb-1">{t(lang, "labelFullName")}</label>
          <input id="reg-name" type="text" autoComplete="name" className="input-field" {...register("full_name")} />
          {errors.full_name && <p role="alert" className="text-xs text-red-600 mt-1">{errors.full_name.message}</p>}
        </div>
        <div>
          <label htmlFor="reg-email" className="block text-sm font-semibold mb-1">{t(lang, "labelEmail")}</label>
          <input id="reg-email" type="email" autoComplete="email" className="input-field" {...register("email")} />
          {errors.email && <p role="alert" className="text-xs text-red-600 mt-1">{errors.email.message}</p>}
        </div>
        <div>
          <label htmlFor="reg-lang" className="block text-sm font-semibold mb-1">{t(lang, "labelPreferredLang")}</label>
          <select id="reg-lang" className="input-field" {...register("preferred_language")}>
            {SUPPORTED_LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>{l.nativeName}</option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="reg-password" className="block text-sm font-semibold mb-1">{t(lang, "labelPasswordMin")}</label>
          <input id="reg-password" type="password" autoComplete="new-password" className="input-field" {...register("password")} />
          {errors.password && <p role="alert" className="text-xs text-red-600 mt-1">{errors.password.message}</p>}
        </div>
        <button type="submit" disabled={isSubmitting} className="btn-teal w-full">
          {isSubmitting ? t(lang, "creatingAccount") : t(lang, "register")}
        </button>
      </form>
      <p className="text-xs text-center text-slate-600">
        {t(lang, "alreadyHaveAccount")}{" "}
        <Link to="/login" className="text-teal font-semibold hover:underline">{t(lang, "signIn")}</Link>
      </p>
    </AuthCardShell>
  );
};

export const ForgotPasswordPage: React.FC = () => {
  const { settings } = useAccessibility();
  const lang = settings.language;
  const [email, setEmail] = useState("");
  const [responseMsg, setResponseMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setResponseMsg(null);
    try {
      const res = await api.post<{ message: string }>("/auth/forgot-password", { email });
      setResponseMsg(res.message);
    } catch (err) {
      setError(err instanceof Error ? err.message : t(lang, "errValidEmail"));
    }
  };

  return (
    <AuthCardShell title={t(lang, "authForgotTitle")} subtitle={t(lang, "authForgotSub")}>
      {responseMsg && (
        <div role="status" className="rounded-xl bg-teal-50 border border-teal-100 p-3 text-sm text-teal-800 flex gap-2">
          <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" aria-hidden="true" />
          <span>{responseMsg}</span>
        </div>
      )}
      {error && <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">{error}</div>}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="fp-email" className="block text-sm font-semibold mb-1">{t(lang, "labelEmail")}</label>
          <input id="fp-email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="input-field" />
        </div>
        <button type="submit" className="btn-primary w-full">{t(lang, "requestRecovery")}</button>
      </form>
      <Link to="/login" className="block text-center text-xs text-teal font-semibold hover:underline">{t(lang, "backToSignIn")}</Link>
    </AuthCardShell>
  );
};

export const AdminLoginPage: React.FC = () => {
  const { adminLogin } = useAuth();
  const { settings } = useAccessibility();
  const lang = settings.language;
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await adminLogin(email, password);
      navigate("/admin");
    } catch (err) {
      setError(err instanceof Error ? err.message : t(lang, "errEnterPassword"));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthCardShell title={t(lang, "authAdminTitle")} subtitle={t(lang, "authAdminSub")} badge={t(lang, "authAdminBadge")}>
      {error && <div role="alert" className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">{error}</div>}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="admin-email" className="block text-sm font-semibold mb-1">{t(lang, "labelEmail")}</label>
          <input id="admin-email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="input-field" />
        </div>
        <div>
          <label htmlFor="admin-password" className="block text-sm font-semibold mb-1">{t(lang, "labelPassword")}</label>
          <input id="admin-password" type="password" required value={password} onChange={(e) => setPassword(e.target.value)} className="input-field" />
        </div>
        <button type="submit" disabled={submitting} className="btn-primary w-full">
          {submitting ? t(lang, "verifying") : t(lang, "signIn")}
        </button>
      </form>
      <Link to="/dashboard" className="block text-center text-xs text-slate-500 hover:underline">{t(lang, "returnDashboard")}</Link>
    </AuthCardShell>
  );
};
