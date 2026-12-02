import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  BookOpen,
  CheckCircle2,
  Layers,
  HelpCircle,
  TrendingUp,
  ArrowRight,
  UploadCloud,
  Clock,
  Sparkles
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Cell
} from "recharts";
import StatCard from "../components/StatCard";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await api.getDashboardStats();
        setStats(data);
      } catch (err) {
        setError(err.message || "Failed to load dashboard statistics");
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  if (loading) return <LoadingState fullPage message="Aggregating corpus analytics..." />;

  const hasPapers = stats && stats.total_papers > 0;

  return (
    <div className="space-y-8">
      {/* Top Welcome & KPI row */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-[#172554] tracking-tight">
            Corpus Intelligence Overview
          </h2>
          <p className="text-xs text-[#64748B] mt-1">
            Real-time NLP synthesis and analytics across your local research library.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            to="/upload"
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 text-white text-xs font-semibold shadow-xs transition-colors"
          >
            <UploadCloud className="w-3.5 h-3.5" />
            <span>Ingest More Papers</span>
          </Link>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Documents"
          value={stats?.total_papers || 0}
          subtitle={`${stats?.processed_papers || 0} fully parsed and indexed`}
          icon={BookOpen}
        />
        <StatCard
          title="Processed Papers"
          value={stats?.processed_papers || 0}
          badge={
            stats?.total_papers
              ? `${Math.round((stats.processed_papers / stats.total_papers) * 100)}% Ready`
              : "0%"
          }
          subtitle={`${stats?.failed_papers || 0} failed / unreadable`}
          icon={CheckCircle2}
        />
        <StatCard
          title="Indexed Vector Chunks"
          value={stats?.total_chunks || 0}
          subtitle="Sentence-bounded ~500 word passages"
          icon={Layers}
        />
        <StatCard
          title="Questions Answered"
          value={stats?.total_questions_asked || 0}
          subtitle="Grounded strictly with cited evidence"
          icon={HelpCircle}
        />
      </div>

      {/* When no papers exist, show onboarding state */}
      {!hasPapers ? (
        <div className="bg-white border border-[#E2E8F0] rounded-2xl p-12 text-center max-w-xl mx-auto shadow-2xs">
          <div className="w-12 h-12 rounded-full bg-blue-50 text-[#2563EB] flex items-center justify-center mx-auto mb-4">
            <BookOpen className="w-6 h-6" />
          </div>
          <h3 className="text-base font-bold text-[#1E293B]">Your library is empty</h3>
          <p className="mt-2 text-xs text-[#64748B] leading-relaxed">
            Get started by uploading research paper PDFs. The NLP engine will automatically extract
            metadata, detect sections, build structured summaries, and index semantic embeddings.
          </p>
          <div className="mt-6 flex justify-center">
            <Link
              to="/upload"
              className="flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#2563EB] hover:bg-blue-700 text-white text-xs font-semibold shadow-xs transition-colors"
            >
              <UploadCloud className="w-4 h-4" />
              <span>Upload Your First Papers</span>
            </Link>
          </div>
        </div>
      ) : (
        <>
          {/* Charts Row */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Top Topics Chart */}
            <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-1">
                Dominant Research Topics & Keywords
              </h3>
              <p className="text-[11px] text-[#64748B] mb-4">
                Frequency of extracted keywords across indexed papers
              </p>

              {stats?.top_topics && stats.top_topics.length > 0 ? (
                <div className="h-60 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.top_topics} layout="vertical" margin={{ left: 10, right: 20, top: 10, bottom: 10 }}>
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#F1F5F9" />
                      <XAxis type="number" tick={{ fontSize: 11, fill: "#64748B" }} allowDecimals={false} />
                      <YAxis
                        type="category"
                        dataKey="topic"
                        width={130}
                        tick={{ fontSize: 11, fill: "#1E293B" }}
                      />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#172554",
                          borderRadius: "8px",
                          border: "none",
                          color: "#fff",
                          fontSize: "12px",
                        }}
                      />
                      <Bar dataKey="count" fill="#2563EB" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="h-48 flex items-center justify-center text-xs text-[#94A3B8]">
                  No keywords extracted yet from corpus.
                </div>
              )}
            </div>

            {/* Papers by Publication Year */}
            <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-1">
                Temporal Distribution
              </h3>
              <p className="text-[11px] text-[#64748B] mb-4">
                Papers organized by detected publication year
              </p>

              {stats?.papers_by_year && stats.papers_by_year.length > 0 ? (
                <div className="h-60 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.papers_by_year} margin={{ left: -10, right: 10, top: 10, bottom: 10 }}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F1F5F9" />
                      <XAxis dataKey="year" tick={{ fontSize: 11, fill: "#1E293B" }} />
                      <YAxis tick={{ fontSize: 11, fill: "#64748B" }} allowDecimals={false} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#172554",
                          borderRadius: "8px",
                          border: "none",
                          color: "#fff",
                          fontSize: "12px",
                        }}
                      />
                      <Bar dataKey="count" fill="#0D9488" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="h-48 flex items-center justify-center text-xs text-[#94A3B8]">
                  No publication years detected yet.
                </div>
              )}
            </div>

            {/* Prevalent Algorithms Chart */}
            <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-1">
                Prevalent Algorithms
              </h3>
              <p className="text-[11px] text-[#64748B] mb-4">
                Methods & architectures extracted from corpus
              </p>

              {stats?.top_algorithms && stats.top_algorithms.length > 0 ? (
                <div className="h-60 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.top_algorithms} layout="vertical" margin={{ left: 10, right: 20, top: 10, bottom: 10 }}>
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#F1F5F9" />
                      <XAxis type="number" tick={{ fontSize: 11, fill: "#64748B" }} allowDecimals={false} />
                      <YAxis
                        type="category"
                        dataKey="algorithm"
                        width={110}
                        tick={{ fontSize: 11, fill: "#1E293B" }}
                      />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#172554",
                          borderRadius: "8px",
                          border: "none",
                          color: "#fff",
                          fontSize: "12px",
                        }}
                      />
                      <Bar dataKey="count" fill="#172554" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="h-48 flex items-center justify-center text-xs text-[#94A3B8]">
                  No algorithms extracted yet.
                </div>
              )}
            </div>
          </div>

          {/* Bottom Row: Recent Papers & Recent Searches */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Recent Uploads (2 cols) */}
            <div className="lg:col-span-2 bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
                  Recently Ingested Papers
                </h3>
                <Link
                  to="/library"
                  className="text-xs font-semibold text-[#2563EB] hover:text-blue-800 flex items-center gap-1"
                >
                  <span>View All in Library</span>
                  <ArrowRight className="w-3 h-3" />
                </Link>
              </div>

              <div className="divide-y divide-[#E2E8F0]">
                {stats?.recent_papers && stats.recent_papers.length > 0 ? (
                  stats.recent_papers.map((p) => (
                    <div key={p.paper_id} className="py-3 flex items-center justify-between gap-4">
                      <div className="min-w-0">
                        <Link
                          to={`/papers/${p.paper_id}`}
                          className="text-xs font-semibold text-[#1E293B] hover:text-[#2563EB] truncate block"
                        >
                          {p.title}
                        </Link>
                        <p className="text-[11px] text-[#64748B] mt-0.5">
                          {p.authors && p.authors.length > 0
                            ? p.authors.slice(0, 3).join(", ")
                            : "Authors not specified"}{" "}
                          {p.year ? `• ${p.year}` : ""}
                        </p>
                      </div>

                      <span
                        className={`text-[10px] font-semibold px-2 py-0.5 rounded-full shrink-0 ${
                          p.status === "completed"
                            ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                            : p.status === "failed"
                            ? "bg-rose-50 text-rose-700 border border-rose-200"
                            : "bg-blue-50 text-blue-700 border border-blue-200"
                        }`}
                      >
                        {p.status}
                      </span>
                    </div>
                  ))
                ) : (
                  <p className="py-4 text-xs text-[#94A3B8]">No papers uploaded yet.</p>
                )}
              </div>
            </div>

            {/* Recent Searches (1 col) */}
            <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554] mb-4">
                Recent Inquiries
              </h3>

              <div className="space-y-3">
                {stats?.recent_searches && stats.recent_searches.length > 0 ? (
                  stats.recent_searches.map((s, i) => (
                    <div key={i} className="p-3 bg-slate-50 rounded-lg border border-[#E2E8F0] text-xs">
                      <p className="font-medium text-[#1E293B] line-clamp-2">{s.query}</p>
                      <div className="mt-1 flex items-center gap-1.5 text-[10px] text-[#64748B]">
                        <Clock className="w-3 h-3" />
                        <span>{s.timestamp ? new Date(s.timestamp).toLocaleDateString() : "Recent"}</span>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="py-6 text-center text-xs text-[#94A3B8]">
                    <Sparkles className="w-5 h-5 mx-auto mb-2 text-slate-300" />
                    <span>No questions recorded yet.</span>
                  </div>
                )}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
