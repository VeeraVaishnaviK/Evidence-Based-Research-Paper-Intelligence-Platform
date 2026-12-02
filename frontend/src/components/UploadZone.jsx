import React, { useState, useRef } from "react";
import { UploadCloud, FileText, CheckCircle2, AlertCircle, X, Loader2 } from "lucide-react";
import { api } from "../services/api";

export default function UploadZone({ onUploadComplete }) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [errorMsg, setErrorMsg] = useState(null);
  const [successCount, setSuccessCount] = useState(0);
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const validateAndAddFiles = (files) => {
    setErrorMsg(null);
    const validPdfs = [];
    for (let f of files) {
      if (!f.name.toLowerCase().endsWith(".pdf")) {
        setErrorMsg(`"${f.name}" is not a PDF. Only PDF files are supported.`);
        continue;
      }
      if (f.size > 50 * 1024 * 1024) {
        setErrorMsg(`"${f.name}" exceeds the 50MB file size limit.`);
        continue;
      }
      validPdfs.push(f);
    }

    if (validPdfs.length > 0) {
      setSelectedFiles((prev) => [...prev, ...validPdfs]);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      validateAndAddFiles(e.dataTransfer.files);
    }
  };

  const removeFile = (index) => {
    setSelectedFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async () => {
    if (selectedFiles.length === 0) return;
    setUploading(true);
    setProgress(0);
    setErrorMsg(null);
    setSuccessCount(0);

    try {
      const formData = new FormData();
      selectedFiles.forEach((file) => {
        formData.append("files", file);
      });

      const response = await api.uploadPapers(formData, (pct) => setProgress(pct));
      setSuccessCount(response.length);
      setSelectedFiles([]);
      if (onUploadComplete) {
        onUploadComplete(response);
      }
    } catch (err) {
      setErrorMsg(err.message || "Upload failed. Please check backend logs.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="w-full">
      {/* Drag & Drop Area */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
          dragActive
            ? "border-[#2563EB] bg-blue-50/50"
            : "border-[#E2E8F0] bg-white hover:border-slate-300 hover:bg-slate-50/50"
        }`}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,application/pdf"
          className="hidden"
          onChange={(e) => {
            if (e.target.files) validateAndAddFiles(e.target.files);
          }}
        />

        <div className="mx-auto w-12 h-12 rounded-full bg-blue-50 flex items-center justify-center text-[#2563EB] mb-4">
          <UploadCloud className="w-6 h-6" />
        </div>

        <h3 className="text-base font-semibold text-[#1E293B]">
          Drag & drop research paper PDFs here
        </h3>
        <p className="mt-1 text-xs text-[#64748B]">
          Supports multi-file upload (up to 50MB per PDF). Content magic bytes & duplicate hashes are validated.
        </p>

        <button
          type="button"
          className="mt-4 px-4 py-1.5 rounded-lg border border-[#E2E8F0] text-xs font-semibold text-[#1E293B] bg-white hover:bg-slate-50 transition-colors shadow-2xs"
        >
          Browse Files
        </button>
      </div>

      {/* Error banner */}
      {errorMsg && (
        <div className="mt-4 p-3 bg-rose-50 border border-rose-200 rounded-lg flex items-start gap-2.5 text-xs text-rose-800">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Success banner */}
      {successCount > 0 && (
        <div className="mt-4 p-3 bg-emerald-50 border border-emerald-200 rounded-lg flex items-center gap-2.5 text-xs text-emerald-800">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
          <span>Successfully ingested {successCount} document(s). Processing queued in background.</span>
        </div>
      )}

      {/* Selected file queue */}
      {selectedFiles.length > 0 && (
        <div className="mt-6 bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-semibold uppercase tracking-wider text-[#64748B]">
              Selected Files ({selectedFiles.length})
            </span>
            <button
              onClick={() => setSelectedFiles([])}
              className="text-xs text-[#64748B] hover:text-[#1E293B]"
            >
              Clear All
            </button>
          </div>

          <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
            {selectedFiles.map((f, i) => (
              <div
                key={i}
                className="flex items-center justify-between p-2.5 bg-slate-50 rounded-lg border border-[#E2E8F0] text-xs"
              >
                <div className="flex items-center gap-2.5 min-w-0">
                  <FileText className="w-4 h-4 text-[#2563EB] shrink-0" />
                  <span className="font-medium text-[#1E293B] truncate">{f.name}</span>
                  <span className="text-[#64748B] shrink-0">
                    ({(f.size / (1024 * 1024)).toFixed(2)} MB)
                  </span>
                </div>
                {!uploading && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      removeFile(i);
                    }}
                    className="p-1 hover:bg-slate-200 rounded text-[#64748B]"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            ))}
          </div>

          {/* Progress bar */}
          {uploading && (
            <div className="mt-4">
              <div className="flex justify-between text-xs text-[#64748B] mb-1">
                <span>Uploading files...</span>
                <span>{progress}%</span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
                <div
                  className="bg-[#2563EB] h-1.5 transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>
          )}

          {/* Submit button */}
          <div className="mt-4 flex justify-end">
            <button
              onClick={handleSubmit}
              disabled={uploading}
              className="flex items-center gap-2 px-5 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 disabled:opacity-50 text-white text-xs font-semibold shadow-xs transition-colors"
            >
              {uploading ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  <span>Ingesting Papers...</span>
                </>
              ) : (
                <span>Upload & Process ({selectedFiles.length})</span>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
