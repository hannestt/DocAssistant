"use client";

import { useState, useRef } from "react";
import { UploadCloud, FileText, CheckCircle, AlertCircle, Loader2 } from "lucide-react";
import { ingestFile } from "@/lib/api";

interface Props {
  onIngested: (source: string) => void;
}

export default function FileUpload({ onIngested }: Props) {
  const [status, setStatus] = useState<"idle" | "uploading" | "done" | "error">("idle");
  const [message, setMessage] = useState("");
  const [fileName, setFileName] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  async function handleFile(file: File) {
    setFileName(file.name);
    setStatus("uploading");
    setMessage("");

    try {
      const res = await ingestFile(file);
      setStatus("done");
      setMessage(`${res.chunks} chunks indexed`);
      onIngested(res.source);
    } catch (err) {
      setStatus("error");
      setMessage(err instanceof Error ? err.message : "Upload failed");
    }
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  }

  return (
    <div
      onDrop={handleDrop}
      onDragOver={(e) => e.preventDefault()}
      onClick={() => status === "idle" && inputRef.current?.click()}
      className={`relative border-2 border-dashed rounded-xl p-8 text-center transition-colors cursor-pointer ${
        status === "idle"
          ? "border-slate-700 hover:border-blue-500 hover:bg-blue-500/5"
          : status === "done"
          ? "border-emerald-500/50 bg-emerald-500/5"
          : status === "error"
          ? "border-red-500/50 bg-red-500/5"
          : "border-slate-700"
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,.xlsx,.csv"
        className="hidden"
        onChange={handleChange}
      />

      <div className="flex flex-col items-center gap-3">
        {status === "idle" && (
          <>
            <UploadCloud size={32} className="text-slate-500" />
            <p className="text-sm text-slate-400">
              Drag & drop or click to upload
            </p>
            <p className="text-xs text-slate-600">PDF, Word, Excel, CSV</p>
          </>
        )}
        {status === "uploading" && (
          <>
            <Loader2 size={32} className="text-blue-400 animate-spin" />
            <p className="text-sm text-slate-400">Ingesting {fileName}…</p>
          </>
        )}
        {status === "done" && (
          <>
            <CheckCircle size={32} className="text-emerald-400" />
            <p className="text-sm text-slate-300 font-medium">{fileName}</p>
            <p className="text-xs text-emerald-400">{message}</p>
            <button
              onClick={(e) => {
                e.stopPropagation();
                setStatus("idle");
                setFileName("");
                setMessage("");
                if (inputRef.current) inputRef.current.value = "";
              }}
              className="text-xs text-slate-500 hover:text-slate-300 underline mt-1"
            >
              Upload another
            </button>
          </>
        )}
        {status === "error" && (
          <>
            <AlertCircle size={32} className="text-red-400" />
            <p className="text-sm text-red-400">{message}</p>
            <button
              onClick={(e) => {
                e.stopPropagation();
                setStatus("idle");
              }}
              className="text-xs text-slate-500 hover:text-slate-300 underline"
            >
              Try again
            </button>
          </>
        )}
      </div>

      {status === "done" && (
        <div className="mt-4 flex items-center gap-2 justify-center text-xs text-slate-500">
          <FileText size={12} />
          <span className="truncate max-w-[200px]">{fileName}</span>
        </div>
      )}
    </div>
  );
}
