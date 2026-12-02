import React from "react";
import { Link } from "react-router-dom";
import { BookOpen, ExternalLink } from "lucide-react";
import { api } from "../services/api";

export default function EvidenceCard({ citation, index }) {
  const { paper_id, paper_title, page_number, section, supporting_passage, relevance_score } = citation;
  const pageNum = page_number || 1;
  const pdfUrl = `${api.getPaperFileUrl(paper_id)}#page=${pageNum}`;
  const inspectUrl = `/papers/${paper_id}?tab=pdf&page=${pageNum}&quote=${encodeURIComponent(supporting_passage || "")}`;

  return (
    <div className="bg-slate-50 border border-[#E2E8F0] rounded-xl p-4 shadow-2xs hover:border-slate-300 transition-all">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-2 min-w-0">
          <span className="w-5 h-5 rounded-full bg-[#172554] text-white flex items-center justify-center text-[10px] font-bold shrink-0">
            {index !== undefined ? index + 1 : "E"}
          </span>
          <div className="min-w-0">
            <Link
              to={`/papers/${paper_id}`}
              className="text-xs font-semibold text-[#1E293B] hover:text-[#2563EB] line-clamp-1 transition-colors"
            >
              {paper_title}
            </Link>
            <div className="flex items-center gap-2 text-[11px] text-[#64748B] mt-0.5">
              <span>Page {pageNum}</span>
              <span>•</span>
              <span className="font-medium text-[#0D9488]">{section || "General"}</span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {relevance_score !== undefined && (
            <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
              {(relevance_score * 100).toFixed(0)}% Match
            </span>
          )}
          <Link
            to={inspectUrl}
            title="Inspect evidence in PDF viewer"
            className="flex items-center gap-1 text-[11px] font-semibold text-[#172554] hover:text-[#2563EB] bg-white px-2.5 py-1 rounded-md border border-[#E2E8F0] shadow-2xs hover:bg-slate-100 transition-colors"
          >
            <BookOpen className="w-3 h-3" />
            <span>Trace p.{pageNum}</span>
          </Link>
          <a
            href={pdfUrl}
            target="_blank"
            rel="noopener noreferrer"
            title="Open original PDF at page in new tab"
            className="flex items-center gap-1 text-[11px] font-semibold text-[#2563EB] hover:text-blue-800 bg-white px-2.5 py-1 rounded-md border border-[#E2E8F0] shadow-2xs hover:bg-slate-100 transition-colors"
          >
            <span>PDF</span>
            <ExternalLink className="w-3 h-3" />
          </a>
        </div>
      </div>

      {/* Supporting passage quotation */}
      <blockquote className="mt-3 text-xs text-[#334155] bg-white border-l-2 border-[#2563EB] pl-3 py-1.5 italic rounded-r-md leading-relaxed">
        "{supporting_passage}"
      </blockquote>
    </div>
  );
}
