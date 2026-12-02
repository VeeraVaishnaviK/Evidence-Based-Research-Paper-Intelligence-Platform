import React, { useState, useEffect } from "react";
import { Server, RotateCw, Trash2, CheckCircle2, Cpu, Loader2 } from "lucide-react";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";
import { useToast } from "../hooks/useToast";

export default function Settings() {
  const toast = useToast();
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [reindexing, setReindexing] = useState(false);
  const [clearingHistory, setClearingHistory] = useState(false);
  const [actionMsg, setActionMsg] = useState(null);

  const fetchHealth = async () => {
    try {
      const data = await api.getHealth();
      setHealth(data);
    } catch (err) {
      toast.error(`Health check failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHealth();
  }, []);

  const handleReindex = async () => {
    setReindexing(true);
    setActionMsg(null);
    try {
      const res = await api.reindexVectors();
      const msg = `FAISS index rebuilt successfully (${res.reindexed_vectors} vectors indexed).`;
      setActionMsg(msg);
      toast.success(msg);
      fetchHealth();
    } catch (err) {
      toast.error(`Re-indexing failed: ${err.message}`);
    } finally {
      setReindexing(false);
    }
  };

  const handleClearHistory = async () => {
    if (!window.confirm("Clear all locally saved search and Q&A history?")) return;
    setClearingHistory(true);
    setActionMsg(null);
    try {
      await api.clearHistory();
      const msg = "Search & Q&A history cleared.";
      setActionMsg(msg);
      toast.success(msg);
    } catch (err) {
      toast.error(`Failed to clear history: ${err.message}`);
    } finally {
      setClearingHistory(false);
    }
  };

  if (loading) return <LoadingState fullPage message="Querying system status..." />;

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Page Header */}
      <div>
        <h2 className="text-xl font-bold text-[#172554] tracking-tight">
          System Diagnostics &amp; Maintenance
        </h2>
        <p className="text-xs text-[#64748B] mt-1">
          Monitor underlying local storage directories, FAISS vector index status, and NLP model configurations.
        </p>
      </div>

      {actionMsg && (
        <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-lg flex items-center gap-2.5 text-xs text-emerald-800">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
          <span>{actionMsg}</span>
        </div>
      )}

      {/* Engine & Health Card */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl p-6 shadow-2xs space-y-4">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554] flex items-center gap-2">
          <Server className="w-4 h-4 text-blue-600" />
          Backend NLP Engine Status
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
            <span className="text-[#64748B] block text-[11px]">Server Status</span>
            <span className="font-semibold text-emerald-700 mt-0.5 flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              Online (FastAPI / Uvicorn)
            </span>
          </div>

          <div className="p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
            <span className="text-[#64748B] block text-[11px]">Platform Version</span>
            <span className="font-semibold text-[#1E293B] mt-0.5">v{health?.version || "1.0.0"}</span>
          </div>

          <div className="p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
            <span className="text-[#64748B] block text-[11px]">Indexed Documents</span>
            <span className="font-semibold text-[#1E293B] mt-0.5">
              {health?.processed_papers || 0} of {health?.total_papers || 0} complete
            </span>
          </div>

          <div className="p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
            <span className="text-[#64748B] block text-[11px]">Storage Directory</span>
            <span className="font-mono text-[11px] text-[#475569] mt-0.5 truncate block">
              {health?.storage_path || "backend/data"}
            </span>
          </div>
        </div>

        {/* Maintenance Actions */}
        <div className="pt-4 border-t border-[#E2E8F0] flex flex-wrap items-center gap-3">
          <button
            onClick={handleReindex}
            disabled={reindexing}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[#172554] hover:bg-navy-900 disabled:opacity-50 text-white text-xs font-semibold transition-colors shadow-2xs"
          >
            {reindexing ? (
              <Loader2 className="w-3.5 h-3.5 animate-spin" />
            ) : (
              <RotateCw className="w-3.5 h-3.5" />
            )}
            <span>{reindexing ? "Rebuilding Index..." : "Rebuild FAISS Index"}</span>
          </button>

          <button
            onClick={handleClearHistory}
            disabled={clearingHistory}
            className="flex items-center gap-2 px-4 py-2 rounded-lg border border-rose-200 text-rose-700 hover:bg-rose-50 disabled:opacity-50 text-xs font-semibold transition-colors"
          >
            {clearingHistory ? (
              <Loader2 className="w-3.5 h-3.5 animate-spin" />
            ) : (
              <Trash2 className="w-3.5 h-3.5" />
            )}
            <span>{clearingHistory ? "Clearing..." : "Clear Query History"}</span>
          </button>
        </div>
      </div>

      {/* Model Information Card */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl p-6 shadow-2xs space-y-4">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554] flex items-center gap-2">
          <Cpu className="w-4 h-4 text-teal-600" />
          Configured Local Models &amp; Frameworks
        </h3>

        <div className="space-y-3 text-xs">
          <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
            <div>
              <p className="font-semibold text-[#1E293B]">Embedding Transformer</p>
              <p className="text-[11px] text-[#64748B]">sentence-transformers/all-MiniLM-L6-v2 (384-dim normalized)</p>
            </div>
            <span className="text-[11px] font-semibold text-blue-700 bg-blue-50 px-2.5 py-1 rounded-full border border-blue-200">
              Active Singleton
            </span>
          </div>

          <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
            <div>
              <p className="font-semibold text-[#1E293B]">Vector Search Index</p>
              <p className="text-[11px] text-[#64748B]">FAISS-CPU IndexFlatIP (Cosine Similarity via Inner Product)</p>
            </div>
            <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200">
              Local Persistence
            </span>
          </div>

          <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-[#E2E8F0]">
            <div>
              <p className="font-semibold text-[#1E293B]">NLP &amp; Topic Modeling Engine</p>
              <p className="text-[11px] text-[#64748B]">spaCy en_core_web_sm • Gensim LDA • Scikit-Learn TF-IDF</p>
            </div>
            <span className="text-[11px] font-semibold text-teal-700 bg-teal-50 px-2.5 py-1 rounded-full border border-teal-200">
              Deterministic
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
