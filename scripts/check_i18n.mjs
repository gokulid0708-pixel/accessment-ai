/**
 * Language Consistency Checker for ACCESSMATE AI.
 * Checks EN / TA / HI translation dictionaries for:
 *  - 100% key parity (missing or extra keys)
 *  - Empty translations
 *  - Placeholder parity ({name}, {count}, {pct}, etc.)
 *  - Accidental untranslated English values in Tamil or Hindi
 *
 * Run: npm run check:i18n
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const LOCALES_DIR = path.resolve(__dirname, "../frontend/src/lib/locales");

function parseLocaleFile(filePath, exportName) {
  const raw = fs.readFileSync(filePath, "utf8");
  const start = raw.indexOf(`export const ${exportName}`);
  if (start === -1) throw new Error(`Missing export ${exportName} in ${filePath}`);
  const braceStart = raw.indexOf("{", start);
  const body = raw.slice(braceStart).replace(/;\s*$/, "");
  // Safely evaluate plain object literal containing only string keys/values
  return new Function(`return (${body});`)();
}

function getPlaceholders(str) {
  return Array.from(new Set((String(str).match(/\{[a-zA-Z0-9_]+\}/g) || []).sort()));
}

const ALLOWED_IDENTICAL_KEYS = new Set(["brand"]);

const en = parseLocaleFile(path.join(LOCALES_DIR, "en.ts"), "en");
const ta = parseLocaleFile(path.join(LOCALES_DIR, "ta.ts"), "ta");
const hi = parseLocaleFile(path.join(LOCALES_DIR, "hi.ts"), "hi");

const enKeys = Object.keys(en);
const errors = [];

for (const [lang, dict] of [
  ["ta", ta],
  ["hi", hi],
]) {
  const langKeys = new Set(Object.keys(dict));
  for (const key of enKeys) {
    if (!langKeys.has(key)) {
      errors.push(`[${lang}] Missing key: ${key}`);
      continue;
    }
    const val = String(dict[key] || "").trim();
    if (!val) {
      errors.push(`[${lang}] Empty value for key: ${key}`);
      continue;
    }
    if (!ALLOWED_IDENTICAL_KEYS.has(key) && val === String(en[key]).trim()) {
      errors.push(`[${lang}] Untranslated (identical to EN): ${key} = "${val}"`);
    }
    const expectedVars = getPlaceholders(en[key]);
    const actualVars = getPlaceholders(val);
    if (expectedVars.join(",") !== actualVars.join(",")) {
      errors.push(`[${lang}] Placeholder mismatch on ${key}: expected [${expectedVars}] got [${actualVars}]`);
    }
  }
  for (const key of langKeys) {
    if (!(key in en)) {
      errors.push(`[${lang}] Extra key not in EN: ${key}`);
    }
  }
}

console.log(`Checked ${enKeys.length} translation keys across EN, TA, and HI.`);
if (errors.length > 0) {
  console.error(`\nFound ${errors.length} language consistency issue(s):`);
  for (const e of errors) console.error("  -", e);
  process.exit(1);
}
console.log("PASS: 100% key parity, placeholder parity, and zero untranslated values across EN, TA, and HI!");
