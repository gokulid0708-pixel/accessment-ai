import React, { useEffect, useRef, useState } from "react";
import { Eraser, PenLine, Type } from "lucide-react";

interface SignaturePadProps {
  value: string;
  onChange: (dataUrl: string) => void;
  labels: {
    title: string;
    drawTab: string;
    typeTab: string;
    clear: string;
    hint: string;
    typePlaceholder: string;
    signedLabel: string;
  };
}

/**
 * Real interactive signature box supporting mouse/touch drawing on canvas
 * or typed cursive signature rendered to a PNG data URL for official-style PDF export.
 */
export const SignaturePad: React.FC<SignaturePadProps> = ({ value, onChange, labels }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const drawingRef = useRef(false);
  const [mode, setMode] = useState<"draw" | "type">("draw");
  const [typedName, setTypedName] = useState("");
  const [hasStroke, setHasStroke] = useState(Boolean(value));

  useEffect(() => {
    setHasStroke(Boolean(value));
  }, [value]);

  const getPoint = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return { x: 0, y: 0 };
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    };
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d");
    if (!canvas || !ctx) return;
    canvas.setPointerCapture(e.pointerId);
    drawingRef.current = true;
    const { x, y } = getPoint(e);
    ctx.strokeStyle = "#122B48";
    ctx.lineWidth = 2.4;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(x, y);
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (!drawingRef.current) return;
    const ctx = canvasRef.current?.getContext("2d");
    if (!ctx) return;
    const { x, y } = getPoint(e);
    ctx.lineTo(x, y);
    ctx.stroke();
    setHasStroke(true);
  };

  const handlePointerUp = () => {
    if (!drawingRef.current) return;
    drawingRef.current = false;
    const canvas = canvasRef.current;
    if (canvas) {
      onChange(canvas.toDataURL("image/png"));
    }
  };

  const renderTypedSignature = (text: string) => {
    setTypedName(text);
    const trimmed = text.trim();
    if (!trimmed) {
      onChange("");
      return;
    }
    const offscreen = document.createElement("canvas");
    offscreen.width = 420;
    offscreen.height = 110;
    const ctx = offscreen.getContext("2d");
    if (!ctx) return;
    ctx.clearRect(0, 0, offscreen.width, offscreen.height);
    ctx.fillStyle = "#122B48";
    ctx.font = 'italic 600 38px "Georgia", "Times New Roman", serif';
    ctx.textBaseline = "middle";
    ctx.fillText(trimmed.slice(0, 28), 18, 58);
    onChange(offscreen.toDataURL("image/png"));
  };

  const clearSignature = () => {
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d");
    if (canvas && ctx) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
    setTypedName("");
    setHasStroke(false);
    onChange("");
  };

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2 print:hidden">
        <span className="text-xs font-bold uppercase tracking-wide text-navy">{labels.title}</span>
        <div className="flex items-center gap-1 rounded-lg bg-slate-100 p-0.5 text-xs">
          <button
            type="button"
            onClick={() => setMode("draw")}
            aria-pressed={mode === "draw"}
            className={`inline-flex items-center gap-1 rounded-md px-2.5 py-1 font-semibold transition ${
              mode === "draw" ? "bg-white text-navy shadow-sm" : "text-slate-600 hover:text-navy"
            }`}
          >
            <PenLine className="h-3.5 w-3.5" aria-hidden="true" />
            {labels.drawTab}
          </button>
          <button
            type="button"
            onClick={() => setMode("type")}
            aria-pressed={mode === "type"}
            className={`inline-flex items-center gap-1 rounded-md px-2.5 py-1 font-semibold transition ${
              mode === "type" ? "bg-white text-navy shadow-sm" : "text-slate-600 hover:text-navy"
            }`}
          >
            <Type className="h-3.5 w-3.5" aria-hidden="true" />
            {labels.typeTab}
          </button>
          <button
            type="button"
            onClick={clearSignature}
            className="inline-flex items-center gap-1 rounded-md px-2.5 py-1 font-semibold text-red-700 hover:bg-red-50 transition"
          >
            <Eraser className="h-3.5 w-3.5" aria-hidden="true" />
            {labels.clear}
          </button>
        </div>
      </div>

      <div className="relative rounded-lg border-2 border-dashed border-slate-400 bg-white overflow-hidden">
        {mode === "draw" ? (
          <canvas
            ref={canvasRef}
            width={420}
            height={110}
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
            onPointerLeave={handlePointerUp}
            aria-label={labels.title}
            className="w-full h-[92px] touch-none cursor-crosshair block print:hidden"
          />
        ) : (
          <div className="p-3 space-y-2 print:hidden">
            <input
              type="text"
              value={typedName}
              onChange={(e) => renderTypedSignature(e.target.value)}
              placeholder={labels.typePlaceholder}
              aria-label={labels.typeTab}
              className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm text-navy focus:border-teal focus:outline-none focus:ring-2 focus:ring-teal/20"
            />
            {typedName.trim() && (
              <p className="font-serif italic text-2xl text-navy px-1 truncate">{typedName}</p>
            )}
          </div>
        )}

        {/* Print preview image */}
        {value && (
          <img
            src={value}
            alt={labels.signedLabel}
            className="hidden print:block mx-auto h-[68px] object-contain"
          />
        )}

        {!hasStroke && mode === "draw" && (
          <span className="pointer-events-none absolute inset-0 flex items-center justify-center text-xs text-slate-400 select-none">
            {labels.hint}
          </span>
        )}
      </div>

      <p className="text-[11px] font-semibold text-center text-slate-600 border-t border-slate-300 pt-1">
        {labels.signedLabel}
      </p>
    </div>
  );
};
