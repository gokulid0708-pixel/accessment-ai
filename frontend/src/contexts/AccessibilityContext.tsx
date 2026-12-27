import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, getStoredToken } from "../lib/api";
import type { AccessibilitySettings, LanguageCode } from "../types";

const STORAGE_KEY = "accessmate_a11y_settings";

const DEFAULT_SETTINGS: AccessibilitySettings = {
  language: "en",
  interaction_mode: "both",
  text_scale: 1.0,
  high_contrast: false,
  reduced_motion: false,
  voice_enabled: true,
  speech_rate: 1.0,
  simplified_ui: false,
  guidance_mode: "simple",
  captions_enabled: true,
  screen_reader_hints: true,
};

interface AccessibilityContextValue {
  settings: AccessibilitySettings;
  updateSettings: (patch: Partial<AccessibilitySettings>) => Promise<void>;
  setLanguage: (lang: LanguageCode) => void;
  resetSettings: () => void;
}

const AccessibilityContext = createContext<AccessibilityContextValue | null>(null);

export const AccessibilityProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [settings, setSettings] = useState<AccessibilitySettings>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) return { ...DEFAULT_SETTINGS, ...JSON.parse(saved) };
    } catch {
      // ignore
    }
    return DEFAULT_SETTINGS;
  });

  // Apply adaptive CSS variables and accessibility classes to <html>
  useEffect(() => {
    const root = document.documentElement;
    root.lang = settings.language;
    root.style.setProperty("--am-text-scale", String(settings.text_scale));
    root.classList.toggle("high-contrast", settings.high_contrast);
    root.classList.toggle("reduced-motion", settings.reduced_motion);
    root.classList.toggle("simplified-ui", settings.simplified_ui);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
    } catch {
      // ignore
    }
  }, [settings]);

  const updateSettings = useCallback(async (patch: Partial<AccessibilitySettings>) => {
    setSettings((prev) => ({ ...prev, ...patch }));
    if (getStoredToken()) {
      try {
        await api.patch("/user/accessibility", patch);
      } catch {
        // Keep local preference active even if offline
      }
    }
  }, []);

  const setLanguage = useCallback(
    (language: LanguageCode) => {
      void updateSettings({ language });
    },
    [updateSettings]
  );

  const resetSettings = useCallback(() => {
    setSettings(DEFAULT_SETTINGS);
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // ignore
    }
  }, []);

  return (
    <AccessibilityContext.Provider value={{ settings, updateSettings, setLanguage, resetSettings }}>
      {children}
    </AccessibilityContext.Provider>
  );
};

export function useAccessibility(): AccessibilityContextValue {
  const ctx = useContext(AccessibilityContext);
  if (!ctx) throw new Error("useAccessibility must be used inside AccessibilityProvider");
  return ctx;
}
