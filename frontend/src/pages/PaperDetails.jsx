import React, { useState, useEffect } from "react";
import { useParams, Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  ArrowLeft,
  Calendar,
  Users,
  Layers,
  FileText,
  RotateCw,
  Trash2,
  ExternalLink,
  Tag,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Sparkles,
  Bookmark,
  Quote
} from "lucide-react";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";
import { useToast } from "../hooks/useToast";

const SUMMARY_FIELDS = [
  { key: "research_problem", label: "Research Problem & Challenges", color: "border-amber-400" },
  { key: "objective", label: "Proposed Objective & Contribution", color: "border-blue-500" },
  { key: "methodology", label: "Methodology & Architecture", color: "border-teal-500" },
  { key: "algorithms", label: "Algorithms & Models Employed", color: "border-indigo-500" },
  { key: "dataset", label: "Datasets & Benchmarks", color: "border-purple-500" },
  { key: "main_findings", label: "Key Results & Findings", color: "border-emerald-500" },
  { key: "limitations", label: "Stated Limitations & Drawbacks", color: "border-rose-400" },
  { key: "future_scope", label: "Future Scope & Directions", color: "border-cyan-500" },
];

export default function PaperDetails() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const toast = useToast();
  const [paper, setPaper] = useState(null);
  const [loading, setLoading] = useState(true);
  const initialTab = searchParams.get("tab") || "summary";
  const initialPage = parseInt(searchParams.get("page") || "1", 10) || 1;
  const highlightedQuote = searchParams.get("quote") || "";
  const [activeTab, setActiveTab] = useState(initialTab); // summary, sections, chunks, pdf
  const [pdfPage, setPdfPage] = useState(initialPage);
  const [activeQuote, setActiveQuote] = useState(highlightedQuote);

  const fetchPaper = async () => {
    try {
      const data = await api.getPaper(id);
      setPaper(data);
    } catch (err) {
      toast.error(`Error loading paper: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPaper();
  }, [id]);

  useEffect(() => {
    const t = searchParams.get("tab");
    const p = parseInt(searchParams.get("page") || "1", 10);
    const q = searchParams.get("quote") || "";
    if (t) setActiveTab(t);
    if (!Number.isNaN(p) && p > 0) setPdfPage(p);
    if (q) setActiveQuote(q);
  }, [searchParams]);

  const handleReprocess = async () => {
    try {
      await api.reprocessPaper(id);
      toast.info("Reprocessing queued in background.");
      fetchPaper();
    } catch (err) {
      toast.error(`Reprocess failed: ${err.message}`);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Are you sure you want to delete this paper?")) return;
    try {
      await api.deletePaper(id);
      toast.success("Paper deleted and vectors removed.");
      navigate("/library");
    } catch (err) {
      toast.error(`Delete failed: ${err.message}`);
    }
  };

  if (loading) return <LoadingState fullPage message="Loading paper details..." />;
  if (!paper) return <div className="text-center py-12 text-sm text-[#64748B]">Paper not found.</div>;

  const pdfUrl = api.getPaperFileUrl(paper.paper_id);

  return (
    <div className="space-y-6">
      {/* Top back navigation and actions */}
      <div className="flex items-center justify-between">
        <Link
          to="/library"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#64748B] hover:text-[#172554] transition-colors"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Library</span>
        </Link>

        <div className="flex items-center gap-2">
          <button
            onClick={handleReprocess}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] text-xs font-semibold text-[#1E293B] hover:bg-slate-50 transition-colors shadow-2xs"
          >
            <RotateCw className="w-3.5 h-3.5 text-[#64748B]" />
            <span>Reprocess</span>
          </button>
          <button
            onClick={handleDelete}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-rose-200 text-xs font-semibold text-rose-700 hover:bg-rose-50 transition-colors shadow-2xs"
          >
            <Trash2 className="w-3.5 h-3.5 text-rose-600" />
            <span>Delete</span>
          </button>
        </div>
      </div>

      {/* Paper Header Card */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl p-6 shadow-2xs">
        <div className="flex items-start justify-between gap-4">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full ${
                  paper.processing_status === "completed"
                    ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                    : paper.processing_status === "failed"
                    ? "bg-rose-50 text-rose-700 border border-rose-200"
                    : "bg-blue-50 text-blue-700 border border-blue-200"
                }`}
              >
                {paper.processing_status.toUpperCase()}
              </span>
              {paper.publication_year && (
                <span className="flex items-center gap-1 text-xs font-medium text-[#64748B] bg-slate-100 px-2.5 py-0.5 rounded-full">
                  <Calendar className="w-3 h-3" />
                  {paper.publication_year}
                </span>
              )}
              {paper.chunk_count > 0 && (
                <span className="flex items-center gap-1 text-xs font-medium text-[#0D9488] bg-teal-50 border border-teal-200 px-2.5 py-0.5 rounded-full">
                  <Layers className="w-3 h-3" />
                  {paper.chunk_count} Chunks Indexed
                </span>
              )}
            </div>

            <h1 className="text-xl font-bold text-[#1E293B] leading-tight">
              {paper.title || paper.file_name}
            </h1>

            {paper.authors && paper.authors.length > 0 && (
              <p className="text-xs text-[#64748B] flex items-center gap-1.5">
                <Users className="w-3.5 h-3.5 shrink-0" />
                <span>{paper.authors.join(", ")}</span>
              </p>
            )}

            {paper.doi && (
              <p className="text-xs text-[#64748B]">
                <strong className="text-[#1E293B]">DOI:</strong> {paper.doi}
              </p>
            )}
          </div>

          <a
            href={pdfUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 text-white text-xs font-semibold shadow-xs transition-colors shrink-0"
          >
            <FileText className="w-3.5 h-3.5" />
            <span>Open PDF</span>
            <ExternalLink className="w-3 h-3" />
          </a>
        </div>

        {/* Abstract snippet */}
        {paper.abstract && (
          <div className="mt-5 pt-4 border-t border-[#E2E8F0]">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-1.5">
              Abstract
            </h4>
            <p className="text-xs text-[#334155] leading-relaxed">
              {paper.abstract}
            </p>
          </div>
        )}

        {/* Keywords */}
        {paper.keywords && paper.keywords.length > 0 && (
          <div className="mt-4 flex flex-wrap gap-1.5">
            {paper.keywords.map((kw, i) => (
              <span
                key={i}
                className="text-[11px] font-medium bg-slate-100 text-[#475569] px-2.5 py-1 rounded-md border border-slate-200"
              >
                {kw}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Tabs navigation */}
      <div className="border-b border-[#E2E8F0] flex gap-6">
        {[
          { key: "summary", label: "Structured Summary" },
          { key: "sections", label: `Detected Sections (${paper.sections?.length || 0})` },
          { key: "chunks", label: `Vector Chunks (${paper.chunks?.length || 0})` },
          { key: "pdf", label: "Original PDF Document" },
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`pb-3 text-xs font-semibold border-b-2 transition-all ${
              activeTab === tab.key
                ? "border-[#2563EB] text-[#2563EB]"
                : "border-transparent text-[#64748B] hover:text-[#1E293B]"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab 1: Structured Extractive Summary */}
      {activeTab === "summary" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {SUMMARY_FIELDS.map((field) => {
            const summaryVal = paper.summary ? paper.summary[field.key] : "Not found";
            const isNotFound = !summaryVal || summaryVal === "Not found";

            return (
              <div
                key={field.key}
                className={`bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs border-l-4 ${field.color}`}
              >
                <h4 className="text-xs font-semibold text-[#172554] mb-2 uppercase tracking-wide">
                  {field.label}
                </h4>
                <p className={`text-xs leading-relaxed ${isNotFound ? "text-[#94A3B8] italic" : "text-[#334155]"}`}>
                  {summaryVal || "Not found in text"}
                </p>
              </div>
            );
          })}
        </div>
      )}

      {/* Tab 2: Detected Sections Accordion */}
      {activeTab === "sections" && (
        <div className="space-y-3">
          {paper.sections && paper.sections.length > 0 ? (
            paper.sections.map((sec, i) => (
              <details
                key={i}
                className="bg-white border border-[#E2E8F0] rounded-xl p-4 shadow-2xs group"
              >
                <summary className="font-semibold text-xs text-[#1E293B] cursor-pointer flex items-center justify-between select-none">
                  <div className="flex items-center gap-2">
                    <span className="w-5 h-5 rounded-md bg-blue-50 text-[#2563EB] flex items-center justify-center text-[10px] font-bold">
                      {i + 1}
                    </span>
                    <span>{sec.heading || sec.name}</span>
                  </div>
                  <span className="text-[11px] font-normal text-[#64748B]">
                    Pages {sec.start_page}–{sec.end_page}
                  </span>
                </summary>
                <div className="mt-3 pt-3 border-t border-[#E2E8F0] text-xs text-[#334155] leading-relaxed whitespace-pre-wrap max-h-96 overflow-y-auto">
                  {sec.text}
                </div>
              </details>
            ))
          ) : (
            <p className="text-xs text-[#94A3B8] text-center py-8">No sections detected.</p>
          )}
        </div>
      )}

      {/* Tab 3: Vector Chunks Table */}
      {activeTab === "chunks" && (
        <div className="bg-white border border-[#E2E8F0] rounded-xl shadow-2xs overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-[#E2E8F0] text-[#64748B]">
                <tr>
                  <th className="p-3.5 font-semibold w-16">#</th>
                  <th className="p-3.5 font-semibold w-24">Page</th>
                  <th className="p-3.5 font-semibold w-32">Section</th>
                  <th className="p-3.5 font-semibold">Passage Text</th>
                  <th className="p-3.5 font-semibold w-20">Words</th>
                  <th className="p-3.5 font-semibold w-20">Link</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0]">
                {paper.chunks && paper.chunks.length > 0 ? (
                  paper.chunks.map((c, i) => (
                    <tr key={c.chunk_id} className="hover:bg-slate-50/50">
                      <td className="p-3.5 font-mono text-[#64748B]">{i}</td>
                      <td className="p-3.5 font-medium text-[#1E293B]">p. {c.page_number}</td>
                      <td className="p-3.5 font-medium text-[#0D9488]">{c.section}</td>
                      <td className="p-3.5 text-[#334155] leading-relaxed line-clamp-3">
                        {c.text}
                      </td>
                      <td className="p-3.5 text-[#64748B]">{c.text.split(" ").length}</td>
                      <td className="p-3.5">
                        <button
                          onClick={() => {
                            setPdfPage(c.page_number || 1);
                            setActiveQuote(c.text.slice(0, 260));
                            setActiveTab("pdf");
                          }}
                          className="text-[#2563EB] hover:underline font-medium"
                        >
                          Trace p.{c.page_number}
                        </button>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={6} className="p-6 text-center text-[#94A3B8]">
                      No chunks created yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 4: Original PDF Document Viewer */}
      {activeTab === "pdf" && (
        <div className="space-y-3">
          {activeQuote && (
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex items-start justify-between gap-4">
              <div className="flex items-start gap-2.5 text-xs text-amber-900">
                <Quote className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                <div>
                  <span className="font-semibold block mb-0.5">
                    Highlighted Supporting Evidence (Page {pdfPage}):
                  </span>
                  <p className="italic leading-relaxed">"{activeQuote}"</p>
                </div>
              </div>
              <button
                onClick={() => setActiveQuote("")}
                className="text-[11px] font-semibold text-amber-700 hover:underline shrink-0"
              >
                Clear
              </button>
            </div>
          )}
          <div className="bg-white border border-[#E2E8F0] rounded-xl p-3 shadow-2xs h-[750px]">
            <iframe
              key={`${pdfUrl}#page=${pdfPage}`}
              src={`${pdfUrl}#page=${pdfPage}`}
              title={paper.title || "PDF Document"}
              className="w-full h-full rounded-lg border border-[#E2E8F0]"
            />
          </div>
        </div>
      )}
    </div>
  );
}
