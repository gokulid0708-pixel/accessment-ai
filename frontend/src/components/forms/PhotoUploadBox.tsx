import React, { useRef } from "react";
import { Camera, X } from "lucide-react";

interface PhotoUploadBoxProps {
  value: string | null;
  onChange: (dataUrl: string | null) => void;
  labels: {
    boxTitle: string;
    sizeHint: string;
    localOnly: string;
    uploadAria: string;
    removeAria: string;
  };
}

/**
 * Authentic 35×45 mm passport photograph placeholder/preview box for official-style forms.
 * Images stay strictly inside browser memory (local preview only, never uploaded to servers).
 */
export const PhotoUploadBox: React.FC<PhotoUploadBoxProps> = ({ value, onChange, labels }) => {
  const inputRef = useRef<HTMLInputElement | null>(null);

  const handleFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !file.type.startsWith("image/") || file.size > 3 * 1024 * 1024) return;
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === "string") onChange(reader.result);
    };
    reader.readAsDataURL(file);
  };

  return (
    <div className="relative w-[108px] h-[132px] shrink-0 rounded-md border-2 border-slate-700 bg-slate-50 flex flex-col items-center justify-center overflow-hidden text-center p-1.5">
      <input
        ref={inputRef}
        type="file"
        accept="image/png,image/jpeg,image/webp"
        onChange={handleFile}
        aria-label={labels.uploadAria}
        className="sr-only"
      />
      {value ? (
        <>
          <img src={value} alt={labels.boxTitle} className="w-full h-full object-cover rounded-sm" />
          <button
            type="button"
            onClick={() => {
              onChange(null);
              if (inputRef.current) inputRef.current.value = "";
            }}
            aria-label={labels.removeAria}
            className="absolute top-1 right-1 rounded-full bg-navy/85 text-white p-1 hover:bg-red-700 transition print:hidden"
          >
            <X className="h-3 w-3" />
          </button>
        </>
      ) : (
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          className="flex flex-col items-center justify-center gap-1 w-full h-full text-slate-600 hover:text-navy transition cursor-pointer"
        >
          <Camera className="h-5 w-5 text-slate-500 print:hidden" aria-hidden="true" />
          <span className="text-[10px] font-bold leading-tight text-navy">{labels.boxTitle}</span>
          <span className="text-[9px] text-slate-500">{labels.sizeHint}</span>
          <span className="text-[8px] font-medium text-teal leading-tight print:hidden">{labels.localOnly}</span>
        </button>
      )}
    </div>
  );
};
