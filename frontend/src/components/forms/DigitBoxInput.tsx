import React, { useRef } from "react";

interface DigitBoxInputProps {
  id: string;
  length: number;
  value: string;
  onChange: (next: string) => void;
  invalid?: boolean;
  label: string;
  placeholder?: string;
}

/**
 * Authentic character-by-character digit box input (e.g. 10-box Mobile Number
 * or 6-box PIN Code) matching real official Indian government forms.
 * Supports auto-advance, backspace navigation, paste, and screen readers.
 */
export const DigitBoxInput: React.FC<DigitBoxInputProps> = ({
  id,
  length,
  value,
  onChange,
  invalid = false,
  label,
}) => {
  const refs = useRef<Array<HTMLInputElement | null>>([]);
  const digits = String(value || "").replace(/\D/g, "").slice(0, length);

  const setDigitAt = (index: number, raw: string) => {
    const clean = raw.replace(/\D/g, "");
    const chars = digits.padEnd(length, " ").split("");

    if (!clean) {
      chars[index] = " ";
      onChange(chars.join("").replace(/\s+$/g, ""));
      return;
    }

    if (clean.length > 1) {
      // Multi-digit paste or fast typing
      const next = (digits.slice(0, index) + clean).slice(0, length);
      onChange(next);
      const focusIdx = Math.min(index + clean.length, length - 1);
      refs.current[focusIdx]?.focus();
      return;
    }

    chars[index] = clean;
    const result = chars.join("").replace(/\s+$/g, "").trimEnd();
    onChange(result.replace(/\s/g, ""));
    if (index < length - 1) {
      refs.current[index + 1]?.focus();
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Backspace" && !digits[index] && index > 0) {
      e.preventDefault();
      refs.current[index - 1]?.focus();
    } else if (e.key === "ArrowLeft" && index > 0) {
      e.preventDefault();
      refs.current[index - 1]?.focus();
    } else if (e.key === "ArrowRight" && index < length - 1) {
      e.preventDefault();
      refs.current[index + 1]?.focus();
    }
  };

  return (
    <div
      role="group"
      aria-label={label}
      className="flex flex-wrap items-center gap-1.5"
    >
      {Array.from({ length }).map((_, idx) => (
        <input
          key={idx}
          id={idx === 0 ? id : `${id}-${idx}`}
          ref={(el) => {
            refs.current[idx] = el;
          }}
          type="text"
          inputMode="numeric"
          maxLength={length}
          value={digits[idx] || ""}
          onChange={(e) => setDigitAt(idx, e.target.value)}
          onKeyDown={(e) => handleKeyDown(idx, e)}
          onPaste={(e) => {
            e.preventDefault();
            const pasted = e.clipboardData.getData("text").replace(/\D/g, "");
            if (pasted) {
              const next = (digits.slice(0, idx) + pasted).slice(0, length);
              onChange(next);
              refs.current[Math.min(idx + pasted.length, length - 1)]?.focus();
            }
          }}
          aria-label={`${label} digit ${idx + 1} of ${length}`}
          aria-invalid={invalid}
          className={`h-10 w-8 sm:h-11 sm:w-9 rounded-md border text-center font-mono text-base font-bold transition focus:outline-none focus:ring-2 ${
            invalid
              ? "border-red-500 bg-red-50/40 text-red-900 focus:ring-red-300"
              : digits[idx]
                ? "border-teal bg-white text-navy focus:ring-teal/30"
                : "border-slate-400 bg-white text-navy focus:border-teal focus:ring-teal/30"
          }`}
        />
      ))}
      <span className="ml-1 text-[11px] font-mono text-slate-500 print:hidden">
        {digits.length}/{length}
      </span>
    </div>
  );
};
