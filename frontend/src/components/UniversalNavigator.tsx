import React from "react";
import { Check } from "lucide-react";
import { useAccessibility } from "../contexts/AccessibilityContext";
import { t } from "../lib/i18n";

const STEPS = [
  { key: "discover", labelKey: "stepDiscover" },
  { key: "understand", labelKey: "stepUnderstand" },
  { key: "prepare", labelKey: "stepPrepare" },
  { key: "fill", labelKey: "stepFill" },
  { key: "review", labelKey: "stepReview" },
  { key: "continue", labelKey: "stepContinue" },
];

export const UniversalNavigator: React.FC<{ activeStep: string }> = ({ activeStep }) => {
  const { settings } = useAccessibility();
  const lang = settings.language;
  const activeIdx = Math.max(0, STEPS.findIndex((s) => s.key === activeStep));

  return (
    <nav aria-label={t(lang, "sectionProgressTitle")} className="w-full overflow-x-auto pb-2">
      <ol className="flex items-center gap-2 min-w-max">
        {STEPS.map((step, idx) => {
          const done = idx < activeIdx;
          const current = idx === activeIdx;
          return (
            <li key={step.key} className="flex items-center gap-2">
              <div
                aria-current={current ? "step" : undefined}
                className={`inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 text-xs font-semibold border ${
                  current
                    ? "bg-navy text-white border-navy"
                    : done
                      ? "bg-teal-50 text-teal-800 border-teal-100"
                      : "bg-white text-slate-500 border-slate-200"
                }`}
              >
                <span
                  className={`inline-flex items-center justify-center h-5 w-5 rounded-full text-[11px] ${
                    current
                      ? "bg-accent text-navy"
                      : done
                        ? "bg-teal text-white"
                        : "bg-slate-200 text-slate-600"
                  }`}
                >
                  {done ? <Check className="h-3 w-3" aria-hidden="true" /> : idx + 1}
                </span>
                <span>{t(lang, step.labelKey)}</span>
              </div>
              {idx < STEPS.length - 1 && <span aria-hidden="true" className="h-0.5 w-4 bg-slate-300" />}
            </li>
          );
        })}
      </ol>
    </nav>
  );
};
