import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Search, Filter, BookOpen, UploadCloud, RotateCw } from "lucide-react";
import PaperCard from "../components/PaperCard";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";
import { useToast } from "../hooks/useToast";

export default function Library() {
  const toast = useToast();
  const [papers, setPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedYear, setSelectedYear] = useState("");
  const [selectedStatus, setSelectedStatus] = useState("");

  const fetchPapers = async () => {
    try {
      const params = {};
      if (searchQuery) params.q = searchQuery;
      if (selectedYear) params.year = parseInt(selectedYear);
      if (selectedStatus) params.status = selectedStatus;

      const data = await api.getPapers(params);
      setPapers(data);
    } catch (err) {
      console.error("Error fetching library papers:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPapers();
  }, [selectedYear, selectedStatus]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchPapers();
  };

  const handleReprocess = async (paperId) => {
    try {
      await api.reprocessPaper(paperId);
      toast.info("Paper reprocessing queued.");
      fetchPapers();
    } catch (err) {
      toast.error(`Reprocess failed: ${err.message}`);
    }
  };

  const handleDelete = async (paperId) => {
    if (!window.confirm("Are you sure you want to delete this paper and remove its indexed vectors?")) {
      return;
    }
    try {
      await api.deletePaper(paperId);
      setPapers((prev) => prev.filter((p) => p.paper_id !== paperId));
      toast.success("Paper deleted and vectors removed from FAISS index.");
    } catch (err) {
      toast.error(`Delete failed: ${err.message}`);
    }
  };

  // Collect unique publication years for filter
  const years = Array.from(
    new Set(papers.map((p) => p.publication_year).filter(Boolean))
  ).sort((a, b) => b - a);

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold text-[#172554] tracking-tight">
            Research Corpus Library
          </h2>
          <p className="text-xs text-[#64748B] mt-1">
            Browse, search, reprocess, and inspect structured extractions across your ingested papers.
          </p>
        </div>

        <Link
          to="/upload"
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 text-white text-xs font-semibold shadow-xs transition-colors self-start sm:self-auto"
        >
          <UploadCloud className="w-3.5 h-3.5" />
          <span>Upload Papers</span>
        </Link>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-white border border-[#E2E8F0] rounded-xl p-4 shadow-2xs flex flex-col md:flex-row gap-3 items-center justify-between">
        {/* Search Input */}
        <form onSubmit={handleSearchSubmit} className="relative flex-1 w-full">
          <Search className="w-4 h-4 text-[#64748B] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search by paper title, authors, or keywords..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-20 py-2 rounded-lg border border-[#E2E8F0] text-xs text-[#1E293B] placeholder-[#94A3B8] focus:outline-none focus:border-[#2563EB] transition-colors"
          />
          <button
            type="submit"
            className="absolute right-1.5 top-1/2 -translate-y-1/2 px-3 py-1 bg-slate-100 hover:bg-slate-200 text-[#1E293B] rounded-md text-[11px] font-semibold transition-colors"
          >
            Search
          </button>
        </form>

        {/* Filters */}
        <div className="flex items-center gap-3 w-full md:w-auto">
          {/* Year Filter */}
          <select
            value={selectedYear}
            onChange={(e) => setSelectedYear(e.target.value)}
            className="px-3 py-2 rounded-lg border border-[#E2E8F0] text-xs text-[#1E293B] bg-white focus:outline-none focus:border-[#2563EB]"
          >
            <option value="">All Years</option>
            {years.map((y) => (
              <option key={y} value={y}>
                {y}
              </option>
            ))}
          </select>

          {/* Status Filter */}
          <select
            value={selectedStatus}
            onChange={(e) => setSelectedStatus(e.target.value)}
            className="px-3 py-2 rounded-lg border border-[#E2E8F0] text-xs text-[#1E293B] bg-white focus:outline-none focus:border-[#2563EB]"
          >
            <option value="">All Statuses</option>
            <option value="completed">Indexed (Completed)</option>
            <option value="processing">Processing</option>
            <option value="failed">Failed</option>
          </select>

          {/* Reset button */}
          {(searchQuery || selectedYear || selectedStatus) && (
            <button
              onClick={() => {
                setSearchQuery("");
                setSelectedYear("");
                setSelectedStatus("");
                setTimeout(fetchPapers, 50);
              }}
              className="text-xs text-[#2563EB] hover:underline whitespace-nowrap"
            >
              Reset
            </button>
          )}
        </div>
      </div>

      {/* Papers Grid */}
      {loading ? (
        <LoadingState message="Loading papers from local storage..." />
      ) : papers.length === 0 ? (
        <div className="bg-white border border-[#E2E8F0] rounded-2xl p-12 text-center max-w-lg mx-auto shadow-2xs">
          <BookOpen className="w-10 h-10 text-slate-300 mx-auto mb-3" />
          <h4 className="text-sm font-semibold text-[#1E293B]">No papers found</h4>
          <p className="mt-1 text-xs text-[#64748B]">
            No research papers match your current search and filter criteria.
          </p>
          <div className="mt-4">
            <Link
              to="/upload"
              className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#2563EB] text-white text-xs font-semibold shadow-xs"
            >
              <UploadCloud className="w-3.5 h-3.5" />
              <span>Ingest Papers</span>
            </Link>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {papers.map((paper) => (
            <PaperCard
              key={paper.paper_id}
              paper={paper}
              onReprocess={handleReprocess}
              onDelete={handleDelete}
            />
          ))}
        </div>
      )}
    </div>
  );
}
