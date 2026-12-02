import React from "react";
import { Link } from "react-router-dom";
import {
  FileText,
  Calendar,
  Users,
  Layers,
  RotateCw,
  Trash2,
  ExternalLink,
  CheckCircle2,
  AlertCircle,
  Clock
} from "lucide-react";

export default function PaperCard({ paper, onReprocess, onDelete }) {
  const isCompleted = paper.processing_status === "completed";
  const isFailed = paper.processing_status === "failed";
  const isProcessing = paper.processing_status === "processing" || paper.processing_status === "queued";

  return (
    <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs hover:shadow-xs hover:border-slate-300 transition-all flex flex-col justify-between">
      <div>
        {/* Status header */}
        <div className="flex items-center justify-between gap-2 mb-3">
          <div className="flex items-center gap-1.5">
            {isCompleted && (
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
                <CheckCircle2 className="w-3 h-3" />
                Indexed ({paper.chunk_count} chunks)
              </span>
            )}
            {isProcessing && (
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-blue-50 text-blue-700 border border-blue-200">
                <Clock className="w-3 h-3 animate-spin" />
                Processing ({paper.progress || 0}%)
              </span>
            )}
            {isFailed && (
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-rose-50 text-rose-700 border border-rose-200">
                <AlertCircle className="w-3 h-3" />
                Processing Failed
              </span>
            )}
          </div>

          {paper.publication_year && (
            <span className="flex items-center gap-1 text-[11px] font-medium text-[#64748B]">
              <Calendar className="w-3 h-3" />
              {paper.publication_year}
            </span>
          )}
        </div>

        {/* Paper title */}
        <Link
          to={`/papers/${paper.paper_id}`}
          className="text-sm font-semibold text-[#1E293B] hover:text-[#2563EB] line-clamp-2 transition-colors leading-snug"
        >
          {paper.title || paper.file_name}
        </Link>

        {/* Authors */}
        {paper.authors && paper.authors.length > 0 && (
          <p className="mt-1.5 text-xs text-[#64748B] flex items-center gap-1.5 line-clamp-1">
            <Users className="w-3 h-3 shrink-0" />
            <span>{paper.authors.join(", ")}</span>
          </p>
        )}

        {/* Abstract snippet */}
        {paper.abstract && (
          <p className="mt-2 text-xs text-[#475569] line-clamp-2 leading-relaxed">
            {paper.abstract}
          </p>
        )}

        {/* Keywords */}
        {paper.keywords && paper.keywords.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {paper.keywords.slice(0, 4).map((kw, i) => (
              <span
                key={i}
                className="text-[10px] font-medium bg-slate-100 text-[#475569] px-2 py-0.5 rounded-md border border-slate-200"
              >
                {kw}
              </span>
            ))}
            {paper.keywords.length > 4 && (
              <span className="text-[10px] text-[#64748B] self-center">
                +{paper.keywords.length - 4} more
              </span>
            )}
          </div>
        )}

        {/* Failure message if failed */}
        {isFailed && paper.processing_error && (
          <p className="mt-2 text-[11px] text-rose-600 bg-rose-50 p-2 rounded border border-rose-200">
            {paper.processing_error}
          </p>
        )}
      </div>

      {/* Action buttons */}
      <div className="mt-5 pt-3 border-t border-[#E2E8F0] flex items-center justify-between">
        <Link
          to={`/papers/${paper.paper_id}`}
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#2563EB] hover:text-blue-800"
        >
          <span>View Deep-Dive</span>
          <ExternalLink className="w-3 h-3" />
        </Link>

        <div className="flex items-center gap-1">
          <button
            onClick={() => onReprocess && onReprocess(paper.paper_id)}
            title="Reprocess Paper"
            className="p-1.5 text-[#64748B] hover:text-[#1E293B] hover:bg-slate-100 rounded-md transition-colors"
          >
            <RotateCw className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => onDelete && onDelete(paper.paper_id)}
            title="Delete Paper"
            className="p-1.5 text-[#64748B] hover:text-rose-600 hover:bg-rose-50 rounded-md transition-colors"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
}
