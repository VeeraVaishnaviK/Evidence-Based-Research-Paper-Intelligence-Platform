import React from "react";
import { CheckCircle2, AlertTriangle, GitCompare, Info } from "lucide-react";

const COMPARISON_DIMENSIONS = [
  { key: "problem", label: "Research Problem" },
  { key: "objective", label: "Proposed Objective" },
  { key: "methodology", label: "Methodology & Architecture" },
  { key: "algorithms", label: "Core Algorithms / Models" },
  { key: "datasets", label: "Datasets & Benchmarks" },
  { key: "metrics", label: "Evaluation Metrics" },
  { key: "results", label: "Key Results" },
  { key: "strengths", label: "Strengths" },
  { key: "limitations", label: "Limitations" },
  { key: "future_directions", label: "Future Directions" },
];

export default function ComparisonTable({ data }) {
  if (!data || !data.papers || data.papers.length === 0) {
    return null;
  }

  const {
    papers,
    similarity_matrix,
    common_methodologies,
    differing_methodologies,
    common_datasets,
    differing_datasets,
    key_differences_summary,
    metrics_comparable,
    metrics_comparison_notes,
  } = data;

  return (
    <div className="space-y-8">
      {/* High-Level Synthesis Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Methodologies synthesis */}
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-3 flex items-center gap-2">
            <GitCompare className="w-3.5 h-3.5 text-blue-600" />
            Methodological Alignment
          </h4>
          <div className="space-y-2 text-xs">
            <div>
              <span className="font-semibold text-[#1E293B]">Shared Approaches: </span>
              <span className="text-[#64748B]">
                {common_methodologies && common_methodologies.length > 0
                  ? common_methodologies.join(", ")
                  : "No identical methodology components identified."}
              </span>
            </div>
            <div>
              <span className="font-semibold text-[#1E293B]">Distinct Approaches: </span>
              <span className="text-[#64748B]">
                {differing_methodologies && differing_methodologies.length > 0
                  ? differing_methodologies.join(", ")
                  : "Standard approaches."}
              </span>
            </div>
          </div>
        </div>

        {/* Datasets synthesis */}
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-3 flex items-center gap-2">
            <Info className="w-3.5 h-3.5 text-teal-600" />
            Dataset & Benchmark Overlap
          </h4>
          <div className="space-y-2 text-xs">
            <div>
              <span className="font-semibold text-[#1E293B]">Shared Datasets: </span>
              <span className="text-[#64748B]">
                {common_datasets && common_datasets.length > 0
                  ? common_datasets.join(", ")
                  : "Papers were evaluated on distinct data corpora."}
              </span>
            </div>
            <div>
              <span className="font-semibold text-[#1E293B]">Distinct Datasets: </span>
              <span className="text-[#64748B]">
                {differing_datasets && differing_datasets.length > 0
                  ? differing_datasets.join(", ")
                  : "None"}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Metrics Comparability Notice */}
      <div
        className={`p-4 rounded-xl border flex items-start gap-3 text-xs ${
          metrics_comparable
            ? "bg-emerald-50 border-emerald-200 text-emerald-800"
            : "bg-amber-50 border-amber-200 text-amber-800"
        }`}
      >
        {metrics_comparable ? (
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
        ) : (
          <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
        )}
        <div>
          <span className="font-semibold">
            {metrics_comparable
              ? "Metrics Directly Comparable"
              : "Numerical Metrics Not Directly Comparable"}
            :{" "}
          </span>
          <span>{metrics_comparison_notes}</span>
        </div>
      </div>

      {/* Key Differences Summary */}
      {key_differences_summary && (
        <div className="bg-slate-50 border border-[#E2E8F0] rounded-xl p-5">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-2">
            Key Differences Summary
          </h4>
          <p className="text-xs text-[#334155] leading-relaxed">
            {key_differences_summary}
          </p>
        </div>
      )}

      {/* Pairwise Similarity Matrix (Hybrid Embedding + TF-IDF) */}
      {similarity_matrix && Object.keys(similarity_matrix).length > 1 && (
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs space-y-3">
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
              Pairwise Similarity Matrix (Embedding + TF-IDF)
            </h4>
            <p className="text-[11px] text-[#64748B] mt-0.5">
              Weighted semantic cosine similarity (60%) and lexical TF-IDF overlap (40%) between selected papers.
            </p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-[#E2E8F0]">
                  <th className="p-2.5 text-left font-semibold text-[#172554]">Paper</th>
                  {papers.map((p, idx) => (
                    <th key={p.paper_id} className="p-2.5 text-center font-semibold text-[#1E293B]">
                      P{idx + 1}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E2E8F0]">
                {papers.map((p1, rIdx) => (
                  <tr key={p1.paper_id}>
                    <td className="p-2.5 font-medium text-[#1E293B] max-w-xs truncate">
                      <span className="font-semibold text-[#172554] mr-1.5">P{rIdx + 1}:</span>
                      {p1.title}
                    </td>
                    {papers.map((p2) => {
                      const score = similarity_matrix?.[p1.paper_id]?.[p2.paper_id] ?? 0;
                      const pct = Math.round(score * 100);
                      const isSelf = p1.paper_id === p2.paper_id;
                      return (
                        <td key={p2.paper_id} className="p-2.5 text-center">
                          <span
                            className={`inline-block px-2.5 py-1 rounded-md font-semibold ${
                              isSelf
                                ? "bg-slate-100 text-[#64748B]"
                                : pct >= 70
                                ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                : pct >= 40
                                ? "bg-blue-50 text-blue-700 border border-blue-200"
                                : "bg-amber-50 text-amber-700 border border-amber-200"
                            }`}
                          >
                            {pct}%
                          </span>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Side-by-Side Comparison Table */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl shadow-2xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-100/70 border-b border-[#E2E8F0]">
                <th className="p-4 font-semibold text-[#172554] w-48 shrink-0">
                  Dimension
                </th>
                {papers.map((p) => (
                  <th key={p.paper_id} className="p-4 font-semibold text-[#1E293B] min-w-[280px]">
                    <div className="line-clamp-2">{p.title}</div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]">
              {COMPARISON_DIMENSIONS.map((dim) => (
                <tr key={dim.key} className="hover:bg-slate-50/50 transition-colors">
                  <td className="p-4 font-medium text-[#172554] bg-slate-50/30 align-top">
                    {dim.label}
                  </td>
                  {papers.map((p) => {
                    const val = p[dim.key] || "Not found";
                    const isNotFound = val === "Not found";
                    return (
                      <td key={p.paper_id} className="p-4 text-[#334155] leading-relaxed align-top">
                        <span className={isNotFound ? "text-[#94A3B8] italic" : ""}>
                          {val}
                        </span>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
