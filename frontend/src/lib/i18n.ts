import type { LanguageCode } from "../types";
import { en } from "./locales/en";
import { ta } from "./locales/ta";
import { hi } from "./locales/hi";

export const SUPPORTED_LANGUAGES: Array<{
  code: LanguageCode;
  name: string;
  nativeName: string;
  bcp47: string;
}> = [
  { code: "ta", name: "Tamil", nativeName: "தமிழ்", bcp47: "ta-IN" },
  { code: "en", name: "English", nativeName: "English", bcp47: "en-IN" },
  { code: "hi", name: "Hindi", nativeName: "हिन्दी", bcp47: "hi-IN" },
];

export const MESSAGES: Record<LanguageCode, Record<string, string>> = {
  en,
  ta,
  hi,
};

export function pickText(
  map: Record<string, string> | string | undefined | null,
  lang: LanguageCode
): string {
  if (!map) return "";
  if (typeof map === "string") return map;
  return map[lang] || map.en || Object.values(map)[0] || "";
}

export function pickList(
  map: Record<string, string[]> | undefined | null,
  lang: LanguageCode
): string[] {
  if (!map) return [];
  return map[lang] || map.en || [];
}

/**
 * Translate a key into the selected language with optional `{var}` interpolation.
 * Always resolves strictly from the active language dictionary first.
 */
export function t(
  lang: LanguageCode,
  key: string,
  vars?: Record<string, string | number>
): string {
  let template = MESSAGES[lang]?.[key] ?? MESSAGES.en[key] ?? key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      template = template.replace(new RegExp(`\\{${k}\\}`, "g"), String(v));
    }
  }
  return template;
}

export function getBcp47(lang: LanguageCode): string {
  return SUPPORTED_LANGUAGES.find((l) => l.code === lang)?.bcp47 || "en-IN";
}
