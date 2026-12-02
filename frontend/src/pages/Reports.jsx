import React, { useState, useEffect } from "react";
import {
  FileText,
  Download,
  PlusCircle,
  Calendar,
  Layers,
  Sparkles,
  CheckCircle2,
  AlertCircle,
  Loader2
} from "lucide-react";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";

export default function Reports() {
  const [reports, setReports] = useState([]);
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const [showModal, setShowModal] = useState(false);

  // Form states
  const [reportTitle, setReportTitle] = useState("Literature Review Synthesis Report");
  const [selectedPaperIds, setSelectedPaperIds] = useState([]);
  const [includeComparisons, setIncludeComparisons] = useState(true);
  const [includeGaps, setIncludeGaps] = useState(true);

  const fetchReports = async () => {
    try {
      const data = await api.getReports();
      setReports(data || []);
    } catch (err) {
      console.error("Error fetching reports:", err);
    }
  };

  useEffect(() => {
    Promise.all([api.getReports(), api.getPapers({ status: "completed" })])
      .then(([repData, paperData]) => {
        setReports(repData || []);
        setPapers(paperData || []);
      })
      .catch((err) => setErrorMsg(err.message))
      .finally(() => setLoading(false));
  }, []);

  const handleGenerate = async (e) => {
    e.preventDefault();
    setGenerating(true);
    setErrorMsg(null);

    try {
      const payload = {
        title: reportTitle.trim() || "Literature Review Report",
        paper_ids: selectedPaperIds.length > 0 ? selectedPaperIds : null,
        include_comparisons: includeComparisons,
        include_gaps: includeGaps,
      };

      await api.generateReport(payload);
      setShowModal(false);
      fetchReports();
    } catch (err) {
      setErrorMsg(err.message || "Failed to generate report");
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return <LoadingState fullPage message="Loading generated reports..." />;

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-[#172554] tracking-tight">
            Literature Review Reports
          </h2>
          <p className="text-xs text-[#64748B] mt-1">
            Generate and export publication-ready structured PDF reports synthesizing methodologies,
            empirical results, comparative tables, and collective research gaps.
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 text-white text-xs font-semibold shadow-xs transition-colors self-start sm:self-auto"
        >
          <PlusCircle className="w-3.5 h-3.5" />
          <span>Generate New Report</span>
        </button>
      </div>

      {errorMsg && (
        <div className="p-3 bg-rose-50 border border-rose-200 rounded-lg flex items-center gap-2.5 text-xs text-rose-800">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Reports List */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl shadow-2xs overflow-hidden">
        <div className="p-5 border-b border-[#E2E8F0] flex items-center justify-between">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
            Compiled Synthesis Reports ({reports.length})
          </h3>
        </div>

        {reports.length === 0 ? (
          <div className="p-12 text-center">
            <FileText className="w-10 h-10 text-slate-300 mx-auto mb-3" />
            <h4 className="text-sm font-semibold text-[#1E293B]">No reports generated yet</h4>
            <p className="mt-1 text-xs text-[#64748B] max-w-sm mx-auto">
              Create your first structured literature review PDF using the button above.
            </p>
          </div>
        ) : (
          <div className="divide-y divide-[#E2E8F0]">
            {reports.map((rep) => (
              <div
                key={rep.report_id}
                className="p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 hover:bg-slate-50/50 transition-colors"
              >
                <div className="space-y-1">
                  <h4 className="text-sm font-bold text-[#1E293B]">{rep.title}</h4>
                  <div className="flex flex-wrap items-center gap-3 text-xs text-[#64748B]">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5" />
                      {new Date(rep.created_at).toLocaleDateString()}
                    </span>
                    <span>•</span>
                    <span className="flex items-center gap-1 font-medium text-[#172554]">
                      <Layers className="w-3.5 h-3.5" />
                      {rep.paper_count} Paper(s) Synthesized
                    </span>
                    <span>•</span>
                    <span>{(rep.file_size / 1024).toFixed(1)} KB</span>
                  </div>
                </div>

                <a
                  href={api.getReportPdfUrl(rep.report_id)}
                  download={`${rep.report_id}.pdf`}
                  className="flex items-center gap-2 px-4 py-2 rounded-lg border border-[#E2E8F0] text-xs font-semibold text-[#1E293B] bg-white hover:bg-slate-50 transition-colors shadow-2xs shrink-0 self-start sm:self-auto"
                >
                  <Download className="w-3.5 h-3.5 text-[#2563EB]" />
                  <span>Download PDF</span>
                </a>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Generate Report Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-navy-900/40 backdrop-blur-xs flex items-center justify-center p-4 z-50">
          <div className="bg-white border border-[#E2E8F0] rounded-2xl max-w-lg w-full p-6 shadow-xl space-y-5 animate-in fade-in duration-150">
            <div className="flex items-center justify-between pb-3 border-b border-[#E2E8F0]">
              <h3 className="text-base font-bold text-[#172554] flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-teal-600" />
                Configure Literature Review Report
              </h3>
              <button
                onClick={() => setShowModal(false)}
                className="text-xs text-[#64748B] hover:text-[#1E293B]"
              >
                Cancel
              </button>
            </div>

            <form onSubmit={handleGenerate} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#1E293B] mb-1">
                  Report Title
                </label>
                <input
                  type="text"
                  value={reportTitle}
                  onChange={(e) => setReportTitle(e.target.value)}
                  required
                  className="w-full px-3.5 py-2 rounded-lg border border-[#E2E8F0] text-xs focus:outline-none focus:border-[#2563EB]"
                />
              </div>

              {/* Target Papers */}
              <div>
                <label className="block text-xs font-semibold text-[#1E293B] mb-1">
                  Target Corpus Scope
                </label>
                <select
                  onChange={(e) => {
                    if (e.target.value === "all") setSelectedPaperIds([]);
                  }}
                  className="w-full px-3.5 py-2 rounded-lg border border-[#E2E8F0] text-xs focus:outline-none focus:border-[#2563EB] bg-white"
                >
                  <option value="all">All Fully Indexed Papers ({papers.length})</option>
                </select>
              </div>

              {/* Section Toggles */}
              <div className="space-y-2 pt-2">
                <label className="flex items-center gap-2 text-xs text-[#1E293B] cursor-pointer">
                  <input
                    type="checkbox"
                    checked={includeComparisons}
                    onChange={(e) => setIncludeComparisons(e.target.checked)}
                    className="rounded text-[#2563EB] focus:ring-0"
                  />
                  <span>Include Methodology & Dataset Comparison Matrix</span>
                </label>

                <label className="flex items-center gap-2 text-xs text-[#1E293B] cursor-pointer">
                  <input
                    type="checkbox"
                    checked={includeGaps}
                    onChange={(e) => setIncludeGaps(e.target.checked)}
                    className="rounded text-[#2563EB] focus:ring-0"
                  />
                  <span>Include Synthesized Research Gaps & Unexplored Combinations</span>
                </label>
              </div>

              <div className="pt-4 border-t border-[#E2E8F0] flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 rounded-lg border border-[#E2E8F0] text-xs font-semibold text-[#64748B] hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={generating}
                  className="flex items-center gap-2 px-5 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 disabled:opacity-50 text-white text-xs font-semibold shadow-xs"
                >
                  {generating ? (
                    <>
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      <span>Compiling PDF with ReportLab...</span>
                    </>
                  ) : (
                    <span>Generate PDF Report</span>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
