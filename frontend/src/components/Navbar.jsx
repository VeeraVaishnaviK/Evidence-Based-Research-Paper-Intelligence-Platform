import React from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { PlusCircle, Search, Sparkles } from "lucide-react";

const pageTitles = {
  "/": "Dashboard Overview",
  "/upload": "Document Ingestion & Processing",
  "/library": "Research Corpus Library",
  "/assistant": "Evidence-Based AI Assistant",
  "/compare": "Comparative Paper Analysis",
  "/gaps": "Research Gap & Trend Discovery",
  "/reports": "Literature Review Reports",
  "/settings": "System Diagnostics & Preferences",
};

export default function Navbar() {
  const location = useLocation();
  const navigate = useNavigate();

  // If viewing details page: /papers/:id
  const title =
    location.pathname.startsWith("/papers/")
      ? "Paper Deep-Dive & Evidence Inspection"
      : pageTitles[location.pathname] || "Research Intelligence";

  return (
    <header className="h-16 bg-white border-b border-[#E2E8F0] px-8 flex items-center justify-between sticky top-0 z-20">
      <div>
        <h2 className="text-lg font-bold text-[#1E293B] tracking-tight">{title}</h2>
      </div>

      <div className="flex items-center gap-3">
        {/* Quick action buttons */}
        <button
          onClick={() => navigate("/assistant")}
          className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg border border-[#E2E8F0] text-xs font-semibold text-[#1E293B] hover:bg-slate-50 transition-colors shadow-2xs"
        >
          <Sparkles className="w-3.5 h-3.5 text-teal-600" />
          <span>Ask Question</span>
        </button>

        <button
          onClick={() => navigate("/upload")}
          className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-[#2563EB] hover:bg-blue-700 text-white text-xs font-semibold transition-colors shadow-xs"
        >
          <PlusCircle className="w-3.5 h-3.5" />
          <span>Upload PDFs</span>
        </button>
      </div>
    </header>
  );
}
