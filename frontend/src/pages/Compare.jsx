import React, { useState, useEffect } from "react";
import { GitCompare, CheckSquare, Square, AlertCircle, Sparkles } from "lucide-react";
import ComparisonTable from "../components/ComparisonTable";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";

export default function Compare() {
  const [papers, setPapers] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [comparisonData, setComparisonData] = useState(null);
  const [loadingPapers, setLoadingPapers] = useState(true);
  const [comparing, setComparing] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  useEffect(() => {
    api.getPapers({ status: "completed" })
      .then((data) => {
        setPapers(data);
        // Pre-select first 2 papers if available
        if (data.length >= 2) {
          setSelectedIds([data[0].paper_id, data[1].paper_id]);
        }
      })
      .catch((err) => setErrorMsg(err.message))
      .finally(() => setLoadingPapers(false));
  }, []);

  const toggleSelect = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const handleRunComparison = async () => {
    if (selectedIds.length < 2) {
      setErrorMsg("Please select at least 2 papers to compare.");
      return;
    }
    setErrorMsg(null);
    setComparing(true);
    try {
      const result = await api.comparePapers(selectedIds);
      setComparisonData(result);
    } catch (err) {
      setErrorMsg(err.message || "Comparison failed");
    } finally {
      setComparing(false);
    }
  };

  if (loadingPapers) return <LoadingState fullPage message="Loading papers for comparison..." />;

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Page Header */}
      <div>
        <h2 className="text-xl font-bold text-[#172554] tracking-tight">
          Comparative Paper Analysis
        </h2>
        <p className="text-xs text-[#64748B] mt-1 leading-relaxed">
          Select two or more papers to synthesize side-by-side methodologies, architectures, datasets,
          evaluation metrics, pairwise similarity, and key architectural differences.
        </p>
      </div>

      {/* Paper Selection Card */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
        <div className="flex items-center justify-between mb-3">
          <span className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
            Select Papers to Compare ({selectedIds.length} selected)
          </span>
          <div className="flex gap-2">
            <button
              onClick={() => setSelectedIds(papers.map((p) => p.paper_id))}
              className="text-xs text-[#2563EB] hover:underline"
            >
              Select All
            </button>
            <span className="text-slate-300">|</span>
            <button
              onClick={() => setSelectedIds([])}
              className="text-xs text-[#64748B] hover:text-[#1E293B]"
            >
              Deselect All
            </button>
          </div>
        </div>

        {papers.length < 2 ? (
          <div className="py-6 text-center text-xs text-[#94A3B8]">
            You need at least 2 indexed papers in your library to run a comparison. Please upload more papers.
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 max-h-52 overflow-y-auto pr-1">
            {papers.map((p) => {
              const isSelected = selectedIds.includes(p.paper_id);
              return (
                <div
                  key={p.paper_id}
                  onClick={() => toggleSelect(p.paper_id)}
                  className={`p-3 rounded-lg border text-xs cursor-pointer flex items-start gap-2.5 transition-all ${
                    isSelected
                      ? "border-[#2563EB] bg-blue-50/40 text-[#172554]"
                      : "border-[#E2E8F0] hover:bg-slate-50 text-[#64748B]"
                  }`}
                >
                  {isSelected ? (
                    <CheckSquare className="w-4 h-4 text-[#2563EB] shrink-0 mt-0.5" />
                  ) : (
                    <Square className="w-4 h-4 text-[#94A3B8] shrink-0 mt-0.5" />
                  )}
                  <div className="min-w-0">
                    <p className="font-semibold text-[#1E293B] truncate">{p.title || p.file_name}</p>
                    <p className="text-[11px] text-[#64748B] mt-0.5">
                      {p.publication_year || "Year unknown"} • {p.authors?.slice(0, 2).join(", ") || "No authors"}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* Action Button */}
        <div className="mt-4 pt-3 border-t border-[#E2E8F0] flex items-center justify-between">
          <span className="text-xs text-[#64748B]">
            Minimum 2 papers required for side-by-side synthesis.
          </span>
          <button
            onClick={handleRunComparison}
            disabled={selectedIds.length < 2 || comparing}
            className="flex items-center gap-2 px-5 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 disabled:opacity-40 text-white text-xs font-semibold shadow-xs transition-colors"
          >
            <GitCompare className="w-3.5 h-3.5" />
            <span>{comparing ? "Synthesizing Papers..." : "Compare Selected Papers"}</span>
          </button>
        </div>
      </div>

      {/* Error alert */}
      {errorMsg && (
        <div className="p-3 bg-rose-50 border border-rose-200 rounded-lg flex items-center gap-2.5 text-xs text-rose-800">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Comparison Results */}
      {comparing && (
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-12 text-center shadow-2xs">
          <LoadingState message="Computing pairwise embedding similarities and structuring methodology comparison..." />
        </div>
      )}

      {!comparing && comparisonData && (
        <ComparisonTable data={comparisonData} />
      )}
    </div>
  );
}
