import React, { useState, useEffect } from "react";
import {
  TrendingUp,
  Compass,
  AlertCircle,
  Layers,
  ArrowRight,
  Sparkles,
  Bookmark,
  CheckCircle2,
  HelpCircle,
  FileText
} from "lucide-react";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";

export default function GapAnalysis() {
  const [gapData, setGapData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState(null);

  const fetchGaps = async () => {
    setLoading(true);
    setErrorMsg(null);
    try {
      const data = await api.getGapAnalysis();
      setGapData(data);
    } catch (err) {
      setErrorMsg(err.message || "Failed to analyze research gaps");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGaps();
  }, []);

  if (loading) return <LoadingState fullPage message="Performing cross-paper TF-IDF, limitation clustering, and gap discovery..." />;

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Page Header */}
      <div>
        <div className="flex items-center gap-2 mb-1">
          <h2 className="text-xl font-bold text-[#172554] tracking-tight">
            Research Gap & Trend Discovery
          </h2>
          <span className="px-2.5 py-0.5 rounded-full text-[11px] font-medium bg-teal-50 text-teal-700 border border-teal-200">
            Collective Synthesis
          </span>
        </div>
        <p className="text-xs text-[#64748B] leading-relaxed">
          Uncovers methodological blindspots, recurring paper limitations, and unexplored intersections
          (Algorithm × Dataset × Topic) across your ingested research corpus.
        </p>
      </div>

      {errorMsg && (
        <div className="p-3 bg-rose-50 border border-rose-200 rounded-lg flex items-center gap-2.5 text-xs text-rose-800">
          <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Corpus Macro Synthesis (Topics, Algorithms, Datasets) */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Frequent Topics */}
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-3 flex items-center gap-2">
            <TrendingUp className="w-3.5 h-3.5 text-blue-600" />
            Recurring Topics
          </h4>
          <div className="space-y-1.5">
            {gapData?.frequent_topics && gapData.frequent_topics.length > 0 ? (
              gapData.frequent_topics.slice(0, 5).map((t, idx) => (
                <div key={idx} className="flex items-center justify-between text-xs py-1 border-b border-slate-50">
                  <span className="text-[#1E293B] font-medium">{t.topic}</span>
                  <span className="text-[11px] text-[#64748B] font-semibold bg-slate-100 px-2 py-0.5 rounded">
                    {t.count} papers
                  </span>
                </div>
              ))
            ) : (
              <p className="text-xs text-[#94A3B8]">Insufficient topic data.</p>
            )}
          </div>
        </div>

        {/* Common Algorithms */}
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-3 flex items-center gap-2">
            <Layers className="w-3.5 h-3.5 text-teal-600" />
            Prevalent Algorithms
          </h4>
          <div className="space-y-1.5">
            {gapData?.common_algorithms && gapData.common_algorithms.length > 0 ? (
              gapData.common_algorithms.slice(0, 5).map((a, idx) => (
                <div key={idx} className="flex items-center justify-between text-xs py-1 border-b border-slate-50">
                  <span className="text-[#1E293B] font-medium">{a.algorithm}</span>
                  <span className="text-[11px] text-[#0D9488] font-semibold bg-teal-50 px-2 py-0.5 rounded">
                    {a.count} mentions
                  </span>
                </div>
              ))
            ) : (
              <p className="text-xs text-[#94A3B8]">Insufficient algorithm data.</p>
            )}
          </div>
        </div>

        {/* Repeated Datasets */}
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-3 flex items-center gap-2">
            <Compass className="w-3.5 h-3.5 text-indigo-600" />
            Standard Datasets
          </h4>
          <div className="space-y-1.5">
            {gapData?.repeated_datasets && gapData.repeated_datasets.length > 0 ? (
              gapData.repeated_datasets.slice(0, 5).map((d, idx) => (
                <div key={idx} className="flex items-center justify-between text-xs py-1 border-b border-slate-50">
                  <span className="text-[#1E293B] font-medium">{d.dataset}</span>
                  <span className="text-[11px] text-[#64748B] font-semibold bg-slate-100 px-2 py-0.5 rounded">
                    {d.count} papers
                  </span>
                </div>
              ))
            ) : (
              <p className="text-xs text-[#94A3B8]">Insufficient dataset data.</p>
            )}
          </div>
        </div>
      </div>

      {/* Discovered Research Gaps */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-[#172554] uppercase tracking-wider flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-teal-600" />
            Synthesized Research Gaps ({gapData?.gaps?.length || 0})
          </h3>
          <span className="text-[11px] text-[#64748B] italic">
            * Scoped strictly to potential gaps within the analyzed collection
          </span>
        </div>

        {gapData?.gaps && gapData.gaps.length > 0 ? (
          <div className="space-y-5">
            {gapData.gaps.map((gap, i) => (
              <div
                key={i}
                className="bg-white border border-[#E2E8F0] rounded-xl p-6 shadow-2xs hover:border-slate-300 transition-all space-y-4"
              >
                {/* Gap Header */}
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2.5 mb-1.5">
                      <span className="w-6 h-6 rounded-md bg-[#172554] text-white flex items-center justify-center text-xs font-bold">
                        G{i + 1}
                      </span>
                      <h4 className="text-sm font-bold text-[#1E293B] leading-tight">
                        {gap.title}
                      </h4>
                    </div>
                    <p className="text-xs text-[#475569] leading-relaxed">
                      {gap.description}
                    </p>
                  </div>

                  <span
                    className={`text-[10px] font-semibold px-2.5 py-1 rounded-full uppercase tracking-wider shrink-0 ${
                      gap.evidence_coverage === "High"
                        ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                        : gap.evidence_coverage === "Moderate"
                        ? "bg-blue-50 text-blue-700 border border-blue-200"
                        : "bg-purple-50 text-purple-700 border border-purple-200"
                    }`}
                  >
                    {gap.evidence_coverage} Evidence
                  </span>
                </div>

                {/* Grid Comparison: Existing Approaches vs Missing Aspects */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
                  <div className="bg-slate-50/70 border border-[#E2E8F0] rounded-lg p-3 text-xs">
                    <span className="font-semibold text-[#172554] block mb-1">
                      Existing Approaches in Corpus:
                    </span>
                    <ul className="list-disc list-inside space-y-0.5 text-[#475569]">
                      {gap.existing_approaches.map((app, idx) => (
                        <li key={idx} className="line-clamp-2">{app}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="bg-amber-50/40 border border-amber-200/60 rounded-lg p-3 text-xs">
                    <span className="font-semibold text-amber-900 block mb-1">
                      Identified Blindspots / Missing Aspects:
                    </span>
                    <ul className="list-disc list-inside space-y-0.5 text-amber-800">
                      {gap.missing_aspects.map((miss, idx) => (
                        <li key={idx} className="line-clamp-2">{miss}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Stated Limitations in Supporting Papers */}
                {gap.relevant_limitations && gap.relevant_limitations.length > 0 && (
                  <div className="text-xs bg-slate-50 p-3 rounded-lg border border-[#E2E8F0]">
                    <span className="font-semibold text-[#1E293B] block mb-1">
                      Corroborating Paper Limitations:
                    </span>
                    <div className="space-y-1 text-[#475569] italic">
                      {gap.relevant_limitations.map((lim, idx) => (
                        <p key={idx}>"{lim}"</p>
                      ))}
                    </div>
                  </div>
                )}

                {/* Suggested Research Direction */}
                <div className="p-3 bg-teal-50/50 border border-teal-200/60 rounded-lg text-xs flex items-start gap-2.5 text-[#0F766E]">
                  <ArrowRight className="w-4 h-4 text-teal-600 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-semibold">Suggested Future Investigation: </span>
                    <span>{gap.suggested_direction}</span>
                  </div>
                </div>

                {/* Supporting Papers References */}
                {gap.supporting_papers && gap.supporting_papers.length > 0 && (
                  <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[#E2E8F0] text-[11px] text-[#64748B]">
                    <span className="font-medium text-[#1E293B]">Supporting Papers:</span>
                    {gap.supporting_papers.map((sp, idx) => (
                      <span key={idx} className="bg-slate-100 text-[#334155] px-2 py-0.5 rounded border border-slate-200">
                        {sp.title} {sp.page ? `(p. ${sp.page})` : ""}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="bg-white border border-[#E2E8F0] rounded-xl p-12 text-center shadow-2xs">
            <Compass className="w-10 h-10 text-slate-300 mx-auto mb-3" />
            <h4 className="text-sm font-semibold text-[#1E293B]">No gaps synthesized yet</h4>
            <p className="mt-1 text-xs text-[#64748B]">
              Upload more research papers with clear limitation sections to synthesize collective gaps.
            </p>
          </div>
        )}
      </div>

      {/* Unexplored Intersections Matrix */}
      {gapData?.unexplored_combinations && gapData.unexplored_combinations.length > 0 && (
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs space-y-3">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554] flex items-center gap-2">
            <Compass className="w-3.5 h-3.5 text-teal-600" />
            Unexplored Intersections (Algorithm × Dataset × Topic)
          </h4>
          <p className="text-xs text-[#64748B]">
            Novel combinatorial opportunities found by cross-referencing algorithms and datasets that appear
            separately in the collection without a co-evaluated paper.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {gapData.unexplored_combinations.map((comb, idx) => (
              <div key={idx} className="p-3 bg-slate-50 rounded-lg border border-[#E2E8F0] text-xs space-y-1">
                <div className="font-semibold text-[#1E293B]">{comb.title}</div>
                <div className="text-[11px] text-[#64748B]">
                  <strong>Algorithm:</strong> {comb.algorithm}
                </div>
                <div className="text-[11px] text-[#64748B]">
                  <strong>Dataset:</strong> {comb.dataset}
                </div>
                <p className="text-[11px] text-[#334155] mt-1 pt-1 border-t border-slate-200">
                  {comb.note}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Latent Topics (LDA) & Underrepresented Topics */}
      {(gapData?.lda_topics?.length > 0 || gapData?.underrepresented_topics?.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {gapData?.lda_topics?.length > 0 && (
            <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs space-y-3">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
                Latent Topic Clusters (Gensim LDA)
              </h4>
              <div className="space-y-2.5">
                {gapData.lda_topics.map((topic) => (
                  <div key={topic.topic_id} className="p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
                    <span className="text-[11px] font-semibold text-[#2563EB]">
                      Topic Cluster #{topic.topic_id}
                    </span>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {topic.keywords.map((kw, kIdx) => (
                        <span
                          key={kIdx}
                          className="text-[11px] bg-white border border-[#E2E8F0] text-[#334155] px-2 py-0.5 rounded"
                        >
                          {kw}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {gapData?.underrepresented_topics?.length > 0 && (
            <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs space-y-3">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
                Underrepresented Topics in Collection
              </h4>
              <p className="text-[11px] text-[#64748B]">
                Topics appearing in only a single document within the analyzed collection.
              </p>
              <div className="flex flex-wrap gap-2">
                {gapData.underrepresented_topics.map((ut, idx) => (
                  <span
                    key={idx}
                    className="text-xs font-medium bg-amber-50 text-amber-800 border border-amber-200 px-3 py-1 rounded-full"
                  >
                    {ut.topic}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Similarity-Based Topic & Paper Relationship Graph */}
      {gapData?.topic_relationships?.nodes?.length >= 2 && (
        <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs space-y-3">
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
              Corpus Similarity Relationship Graph
            </h4>
            <p className="text-[11px] text-[#64748B] mt-0.5">
              Semantic similarity links between indexed papers based on embedding &amp; TF-IDF proximity.
            </p>
          </div>
          <div className="w-full overflow-x-auto flex justify-center bg-slate-50/50 rounded-lg border border-[#E2E8F0] p-4">
            {(() => {
              const nodes = gapData.topic_relationships.nodes.slice(0, 10);
              const edges = gapData.topic_relationships.edges || [];
              const width = 620;
              const height = 280;
              const cx = width / 2;
              const cy = height / 2;
              const radius = 100;
              const posMap = {};
              nodes.forEach((n, idx) => {
                const angle = (2 * Math.PI * idx) / nodes.length - Math.PI / 2;
                posMap[n.id] = {
                  x: cx + radius * Math.cos(angle),
                  y: cy + radius * Math.sin(angle),
                  node: n,
                };
              });

              return (
                <svg width={width} height={height} className="max-w-full">
                  {edges.map((e, i) => {
                    const p1 = posMap[e.source];
                    const p2 = posMap[e.target];
                    if (!p1 || !p2) return null;
                    return (
                      <g key={i}>
                        <line
                          x1={p1.x}
                          y1={p1.y}
                          x2={p2.x}
                          y2={p2.y}
                          stroke="#94A3B8"
                          strokeWidth={Math.max(1, e.weight * 4)}
                          strokeOpacity={0.55}
                        />
                        <text
                          x={(p1.x + p2.x) / 2}
                          y={(p1.y + p2.y) / 2 - 4}
                          fontSize="10"
                          fill="#475569"
                          textAnchor="middle"
                        >
                          {Math.round(e.weight * 100)}%
                        </text>
                      </g>
                    );
                  })}
                  {nodes.map((n, i) => {
                    const { x, y } = posMap[n.id];
                    return (
                      <g key={n.id}>
                        <circle cx={x} cy={y} r={18} fill="#172554" stroke="#2563EB" strokeWidth={2} />
                        <text x={x} y={y + 4} fontSize="10" fontWeight="bold" fill="#FFFFFF" textAnchor="middle">
                          P{i + 1}
                        </text>
                        <text
                          x={x}
                          y={y + 32}
                          fontSize="10"
                          fill="#1E293B"
                          textAnchor="middle"
                        >
                          {n.label.slice(0, 22)}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              );
            })()}
          </div>
        </div>
      )}
    </div>
  );
}
