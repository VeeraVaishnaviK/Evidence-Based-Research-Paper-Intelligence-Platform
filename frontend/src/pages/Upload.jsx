import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { UploadCloud, CheckCircle2, Clock, AlertCircle, ArrowRight, ExternalLink } from "lucide-react";
import UploadZone from "../components/UploadZone";
import { api } from "../services/api";

export default function Upload() {
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(false);

  const fetchRecentPapers = async () => {
    try {
      const data = await api.getPapers();
      setPapers(data.slice(0, 10)); // Top 10 recent
    } catch (err) {
      console.error("Error fetching papers:", err);
    }
  };

  useEffect(() => {
    fetchRecentPapers();

    // Check if any paper is actively processing
    const interval = setInterval(() => {
      api.getPapers().then((data) => {
        setPapers(data.slice(0, 10));
      }).catch(console.error);
    }, 4000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Page Header */}
      <div>
        <h2 className="text-xl font-bold text-[#172554] tracking-tight">
          Ingest Research Papers
        </h2>
        <p className="text-xs text-[#64748B] mt-1 leading-relaxed">
          Upload PDF documents. Our multi-stage NLP pipeline performs page extraction, clean tokenization,
          layout-aware metadata discovery, section classification, sentence-boundary chunking, and FAISS vector indexing.
        </p>
      </div>

      {/* Main Upload Zone */}
      <UploadZone onUploadComplete={() => fetchRecentPapers()} />

      {/* Pipeline Activity Queue */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl p-5 shadow-2xs">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#172554]">
            Recent Ingestion Queue & Status
          </h3>
          <Link
            to="/library"
            className="text-xs font-semibold text-[#2563EB] hover:text-blue-800 flex items-center gap-1"
          >
            <span>View All Papers</span>
            <ArrowRight className="w-3 h-3" />
          </Link>
        </div>

        {papers.length === 0 ? (
          <div className="py-8 text-center text-xs text-[#94A3B8]">
            No papers uploaded in this session yet.
          </div>
        ) : (
          <div className="divide-y divide-[#E2E8F0]">
            {papers.map((p) => {
              const isProcessing = p.processing_status === "processing" || p.processing_status === "queued";
              const isCompleted = p.processing_status === "completed";
              const isFailed = p.processing_status === "failed";

              return (
                <div key={p.paper_id} className="py-3.5 flex items-center justify-between gap-4">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-semibold text-[#1E293B] truncate">
                        {p.title || p.file_name}
                      </span>
                      {p.publication_year && (
                        <span className="text-[10px] text-[#64748B] bg-slate-100 px-1.5 py-0.5 rounded">
                          {p.publication_year}
                        </span>
                      )}
                    </div>
                    
                    {/* Progress bar if processing */}
                    {isProcessing && (
                      <div className="mt-2 w-full max-w-md">
                        <div className="flex justify-between text-[11px] text-[#64748B] mb-1">
                          <span>Running NLP pipeline...</span>
                          <span>{p.progress || 10}%</span>
                        </div>
                        <div className="w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
                          <div
                            className="bg-[#2563EB] h-1.5 transition-all duration-300"
                            style={{ width: `${p.progress || 10}%` }}
                          />
                        </div>
                      </div>
                    )}

                    {isFailed && p.processing_error && (
                      <p className="mt-1 text-[11px] text-rose-600">
                        {p.processing_error}
                      </p>
                    )}
                  </div>

                  <div className="flex items-center gap-3 shrink-0">
                    {isCompleted && (
                      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full border border-emerald-200">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                        Indexed ({p.chunk_count} chunks)
                      </span>
                    )}
                    {isProcessing && (
                      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-blue-700 bg-blue-50 px-2.5 py-1 rounded-full border border-blue-200">
                        <Clock className="w-3.5 h-3.5 animate-spin text-blue-600" />
                        Processing...
                      </span>
                    )}
                    {isFailed && (
                      <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-rose-700 bg-rose-50 px-2.5 py-1 rounded-full border border-rose-200">
                        <AlertCircle className="w-3.5 h-3.5 text-rose-600" />
                        Failed
                      </span>
                    )}

                    <Link
                      to={`/papers/${p.paper_id}`}
                      className="p-1.5 text-[#64748B] hover:text-[#2563EB] rounded transition-colors"
                      title="Inspect Paper"
                    >
                      <ExternalLink className="w-4 h-4" />
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
