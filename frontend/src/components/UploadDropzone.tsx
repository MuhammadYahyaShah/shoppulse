import React, { useRef, useState } from "react";
import { Database, FileSpreadsheet, UploadCloud } from "lucide-react";
import type { UploadResponse } from "../types/shoppulse";

interface Props {
  loading: boolean;
  lastUpload: UploadResponse | null;
  onUploadFile: (file: File) => Promise<void>;
  onLoadDemo: () => Promise<void>;
}

export const UploadDropzone: React.FC<Props> = ({
  loading,
  lastUpload,
  onUploadFile,
  onLoadDemo
}) => {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragActive, setDragActive] = useState(false);

  const handleFiles = async (files: FileList | null) => {
    if (!files || files.length === 0) return;
    await onUploadFile(files[0]);
  };

  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <h2 className="text-base font-semibold text-white">POS Data Ingestion</h2>
          <p className="text-xs text-slate-400">
            Upload a store CSV or Excel export, or load the sample retail POS dataset to populate analytics and forecasts.
          </p>
        </div>
        <button
          type="button"
          disabled={loading}
          onClick={onLoadDemo}
          className="inline-flex items-center gap-2 rounded-lg bg-emerald-500 px-4 py-2 text-sm font-medium text-slate-950 transition hover:bg-emerald-400 disabled:opacity-50"
        >
          <Database className="h-4 w-4" />
          Load Demo POS Data
        </button>
      </div>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={async (e) => {
          e.preventDefault();
          setDragActive(false);
          await handleFiles(e.dataTransfer.files);
        }}
        onClick={() => inputRef.current?.click()}
        className={`mt-4 flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-7 text-center transition ${
          dragActive
            ? "border-emerald-400 bg-emerald-500/10"
            : "border-slate-700 bg-slate-950/60 hover:border-slate-500"
        }`}
      >
        <UploadCloud className="mb-2 h-7 w-7 text-emerald-400" />
        <p className="text-sm font-medium text-slate-200">
          Drop your POS <span className="text-emerald-400">.csv</span> or{" "}
          <span className="text-emerald-400">.xlsx</span> file here, or click to browse
        </p>
        <p className="mt-1 text-xs text-slate-400">
          Automatically normalizes column names, cleans currency strings, and flags invalid or refund rows.
        </p>
        <input
          ref={inputRef}
          type="file"
          accept=".csv,.xlsx,.xls"
          className="hidden"
          onChange={async (e) => {
            await handleFiles(e.target.files);
            e.target.value = "";
          }}
        />
      </div>

      {lastUpload && (
        <div className="mt-4 rounded-lg border border-slate-800 bg-slate-950/80 p-3.5 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-medium text-slate-200">
              <FileSpreadsheet className="h-4 w-4 text-sky-400" />
              <span>{lastUpload.filename}</span>
            </div>
            <div className="flex items-center gap-3 text-slate-300">
              <span>Total: {lastUpload.rows_total}</span>
              <span className="text-emerald-400">Valid: {lastUpload.rows_valid}</span>
              <span className="text-amber-400">Skipped: {lastUpload.rows_skipped}</span>
            </div>
          </div>
          {lastUpload.warnings.length > 0 && (
            <div className="mt-2 border-t border-slate-800 pt-2 text-amber-300/90">
              {lastUpload.warnings.slice(0, 3).map((w, i) => (
                <div key={i}>
                  Row {w.row_number}: {w.reason}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  );
};