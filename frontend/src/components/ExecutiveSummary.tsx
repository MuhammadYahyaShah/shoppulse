import React from "react";
import { Download, Sparkles } from "lucide-react";
import type { ExecutiveSummaryResponse } from "../types/shoppulse";

interface Props {
  summary: ExecutiveSummaryResponse | null;
  onDownloadPdf: () => Promise<void>;
  downloadingPdf: boolean;
}

export const ExecutiveSummary: React.FC<Props> = ({
  summary,
  onDownloadPdf,
  downloadingPdf
}) => {
  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-emerald-400" />
          <div>
            <h3 className="text-base font-semibold text-white">Executive Brief & Action Plan</h3>
            <p className="text-xs text-slate-400">
              {summary
                ? `${summary.tenant_name} • ${summary.period_label} • Engine: ${summary.generated_by}`
                : "Grounded summary of what happened and what to do next"}
            </p>
          </div>
        </div>

        <button
          type="button"
          disabled={!summary || downloadingPdf}
          onClick={onDownloadPdf}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-xs font-medium text-slate-100 transition hover:border-emerald-500 hover:text-emerald-400 disabled:opacity-50"
        >
          <Download className="h-4 w-4" />
          {downloadingPdf ? "Generating PDF..." : "Export PDF Report"}
        </button>
      </div>

      {!summary ? (
        <div className="py-8 text-center text-sm text-slate-500">
          Load POS data to generate an executive brief.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
          <div className="rounded-lg border border-slate-800 bg-slate-950/70 p-4">
            <h4 className="mb-2.5 text-xs font-semibold uppercase tracking-wider text-sky-400">
              What Happened
            </h4>
            <ul className="space-y-2 text-xs leading-relaxed text-slate-200">
              {summary.what_happened.map((point, idx) => (
                <li key={idx} className="flex gap-2">
                  <span className="text-sky-400">•</span>
                  <span>{point}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-lg border border-slate-800 bg-slate-950/70 p-4">
            <h4 className="mb-2.5 text-xs font-semibold uppercase tracking-wider text-emerald-400">
              What To Do Next
            </h4>
            <ul className="space-y-2 text-xs leading-relaxed text-slate-200">
              {summary.what_to_do.map((point, idx) => (
                <li key={idx} className="flex gap-2">
                  <span className="text-emerald-400">•</span>
                  <span>{point}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </section>
  );
};