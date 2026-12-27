import React from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Bookmark, BookmarkCheck, CheckCircle2, Info } from "lucide-react";
import type { LanguageCode, PublicService } from "../types";
import { pickText, t } from "../lib/i18n";

interface ServiceCardProps {
  service: PublicService;
  language: LanguageCode;
  isSaved?: boolean;
  onToggleSave?: (serviceId: string) => void;
}

export const ServiceCard: React.FC<ServiceCardProps> = ({
  service,
  language,
  isSaved = false,
  onToggleSave,
}) => {
  const title = pickText(service.title, language);
  const desc = pickText(service.description, language);
  const isVerified = service.verification_status === "verified_reference";

  return (
    <article className="card flex flex-col justify-between gap-4 hover:shadow-elevated transition">
      <div className="space-y-2.5">
        <div className="flex items-start justify-between gap-2">
          <span className={isVerified ? "badge-verified" : "badge-sample"}>
            {isVerified ? (
              <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" />
            ) : (
              <Info className="h-3.5 w-3.5" aria-hidden="true" />
            )}
            {isVerified ? t(language, "verifiedRef") : t(language, "sampleDemo")}
          </span>
          {onToggleSave && (
            <button
              type="button"
              onClick={() => onToggleSave(service.id)}
              aria-label={isSaved ? `${t(language, "saved")}: ${title}` : `${t(language, "saveService")}: ${title}`}
              aria-pressed={isSaved}
              className="inline-flex items-center justify-center h-9 w-9 rounded-lg border border-navy-100 text-navy hover:bg-surface"
            >
              {isSaved ? (
                <BookmarkCheck className="h-4 w-4 text-teal" aria-hidden="true" />
              ) : (
                <Bookmark className="h-4 w-4" aria-hidden="true" />
              )}
            </button>
          )}
        </div>

        <h3 className="text-lg font-semibold text-navy leading-snug">{title}</h3>
        <p className="text-sm text-slate-600 line-clamp-3">{desc}</p>
      </div>

      <div className="flex items-center justify-between gap-3 pt-3 border-t border-slate-100">
        <span className="text-xs text-slate-500">
          {service.last_verified_date ? t(language, "refChecked", { date: service.last_verified_date }) : service.category}
        </span>
        <Link
          to={`/services/${service.id}`}
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-teal hover:text-teal-800 min-h-[36px]"
        >
          <span>{t(language, "viewGuide")}</span>
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
        </Link>
      </div>
    </article>
  );
};
