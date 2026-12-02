import React, { useState, useEffect, useRef } from "react";
import {
  Send,
  Sparkles,
  Search,
  RotateCcw,
  Bot,
  Filter,
  CheckSquare,
  Square,
  Clock,
  X
} from "lucide-react";
import ChatMessage from "../components/ChatMessage";
import LoadingState from "../components/LoadingState";
import { api } from "../services/api";
import { useToast } from "../hooks/useToast";

const INITIAL_MESSAGE = {
  role: "assistant",
  content:
    "Hello! I am your Evidence-Based Research Assistant. Ask me any technical or empirical question about your papers. Every answer is strictly extracted from verified passages in your local corpus with paper, page, and section citations.",
  citations: [],
};

const STARTER_QUESTIONS = [
  "What are the main limitations identified across these papers?",
  "Which datasets and benchmarks were used for evaluation?",
  "What novel methodologies or algorithms were introduced?",
  "Summarize the empirical performance and state-of-the-art results.",
];

export default function Assistant() {
  const toast = useToast();
  const [messages, setMessages] = useState([INITIAL_MESSAGE]);
  const [inputQuery, setInputQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [papers, setPapers] = useState([]);
  const [selectedPaperIds, setSelectedPaperIds] = useState([]); // empty = all papers
  const [mode, setMode] = useState("ask"); // "ask" (QA) or "search" (semantic search)
  const [showScopeSelector, setShowScopeSelector] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [historyItems, setHistoryItems] = useState([]);

  // Semantic Search specific filters
  const [yearFrom, setYearFrom] = useState("");
  const [yearTo, setYearTo] = useState("");
  const [topicFilter, setTopicFilter] = useState("");

  const messagesEndRef = useRef(null);

  const loadHistory = async () => {
    try {
      const data = await api.getHistory();
      setHistoryItems(data || []);
    } catch (err) {
      toast.error(`Could not load history: ${err.message}`);
    }
  };

  useEffect(() => {
    api.getPapers({ status: "completed" })
      .then((data) => setPapers(data || []))
      .catch((err) => toast.error(`Could not load papers: ${err.message}`));
    loadHistory();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleTogglePaper = (id) => {
    setSelectedPaperIds((prev) =>
      prev.includes(id) ? prev.filter((p) => p !== id) : [...prev, id]
    );
  };

  const handleClearChat = () => {
    setMessages([INITIAL_MESSAGE]);
  };

  const handleRevisitHistory = (item) => {
    const queryText = item.question || item.query || "";
    if (item.answer) {
      setMessages((prev) => [
        ...prev,
        { role: "user", content: queryText },
        {
          role: "assistant",
          content: item.answer,
          citations: item.citations || [],
          confidence: item.confidence,
          has_sufficient_evidence: item.has_sufficient_evidence ?? true,
        },
      ]);
    } else {
      setMode("search");
      setInputQuery(queryText);
    }
    setShowHistory(false);
  };

  const handleSubmit = async (e) => {
    if (e) e.preventDefault();
    if (!inputQuery.trim() || loading) return;

    const userText = inputQuery.trim();
    setInputQuery("");
    setMessages((prev) => [...prev, { role: "user", content: userText }]);
    setLoading(true);

    try {
      if (mode === "ask") {
        const history = messages
          .filter((m) => m.role === "user" || m.role === "assistant")
          .map((m) => ({ role: m.role, content: m.content }));

        const response = await api.askQuestion({
          question: userText,
          paper_ids: selectedPaperIds.length > 0 ? selectedPaperIds : null,
          history: history.slice(-6),
        });

        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: response.answer,
            citations: response.citations || [],
            confidence: response.confidence,
            has_sufficient_evidence: response.has_sufficient_evidence,
          },
        ]);
      } else {
        const response = await api.searchPapers({
          query: userText,
          top_k: 5,
          paper_ids: selectedPaperIds.length > 0 ? selectedPaperIds : null,
          year_from: yearFrom ? parseInt(yearFrom, 10) : null,
          year_to: yearTo ? parseInt(yearTo, 10) : null,
          topic: topicFilter.trim() || null,
        });

        const citations = (response.results || []).map((r) => ({
          paper_id: r.paper_id,
          paper_title: r.paper_title,
          page_number: r.page_number,
          section: r.section,
          supporting_passage: r.text,
          relevance_score: r.score,
        }));

        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: `Found ${response.total_results} passage(s) matching your semantic search for: "${userText}"`,
            citations: citations,
            has_sufficient_evidence: citations.length > 0,
          },
        ]);
      }
      loadHistory();
    } catch (err) {
      toast.error(err.message || "Error retrieving evidence");
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Error retrieving evidence: ${err.message}`,
          citations: [],
          has_sufficient_evidence: false,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto flex gap-4 h-[calc(100vh-8rem)]">
      {/* Main Assistant Column */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Controls Bar */}
        <div className="bg-white border border-[#E2E8F0] rounded-xl px-4 py-3 mb-4 space-y-3 shadow-2xs">
          <div className="flex flex-wrap items-center justify-between gap-3">
            {/* Mode Toggle */}
            <div className="flex items-center gap-1 bg-slate-100 p-1 rounded-lg">
              <button
                onClick={() => setMode("ask")}
                className={`flex items-center gap-1.5 px-3 py-1 rounded-md text-xs font-semibold transition-all ${
                  mode === "ask"
                    ? "bg-white text-[#172554] shadow-xs"
                    : "text-[#64748B] hover:text-[#1E293B]"
                }`}
              >
                <Sparkles className="w-3.5 h-3.5 text-teal-600" />
                <span>AI Extractive Q&A</span>
              </button>
              <button
                onClick={() => setMode("search")}
                className={`flex items-center gap-1.5 px-3 py-1 rounded-md text-xs font-semibold transition-all ${
                  mode === "search"
                    ? "bg-white text-[#172554] shadow-xs"
                    : "text-[#64748B] hover:text-[#1E293B]"
                }`}
              >
                <Search className="w-3.5 h-3.5 text-blue-600" />
                <span>Semantic Search</span>
              </button>
            </div>

            {/* Right controls: Scope, History, Reset */}
            <div className="flex items-center gap-2">
              <div className="relative">
                <button
                  onClick={() => setShowScopeSelector(!showScopeSelector)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] text-xs font-semibold text-[#1E293B] hover:bg-slate-50 transition-colors"
                >
                  <Filter className="w-3.5 h-3.5 text-[#64748B]" />
                  <span>
                    {selectedPaperIds.length === 0
                      ? "All Papers"
                      : `${selectedPaperIds.length} Paper(s)`}
                  </span>
                </button>

                {showScopeSelector && (
                  <div className="absolute right-0 top-full mt-2 w-72 bg-white border border-[#E2E8F0] rounded-xl shadow-lg p-3 z-30 space-y-2">
                    <div className="flex items-center justify-between pb-2 border-b border-[#E2E8F0] text-xs font-semibold text-[#172554]">
                      <span>Filter Target Papers</span>
                      {selectedPaperIds.length > 0 && (
                        <button
                          onClick={() => setSelectedPaperIds([])}
                          className="text-[11px] text-[#2563EB] hover:underline"
                        >
                          Select All
                        </button>
                      )}
                    </div>
                    <div className="max-h-56 overflow-y-auto space-y-1 pr-1">
                      {papers.length === 0 ? (
                        <p className="text-[11px] text-[#94A3B8] py-2 text-center">
                          No indexed papers available.
                        </p>
                      ) : (
                        papers.map((p) => {
                          const isChecked = selectedPaperIds.includes(p.paper_id);
                          return (
                            <div
                              key={p.paper_id}
                              onClick={() => handleTogglePaper(p.paper_id)}
                              className="flex items-center gap-2 p-1.5 hover:bg-slate-50 rounded cursor-pointer text-xs"
                            >
                              {isChecked ? (
                                <CheckSquare className="w-4 h-4 text-[#2563EB] shrink-0" />
                              ) : (
                                <Square className="w-4 h-4 text-[#94A3B8] shrink-0" />
                              )}
                              <span className="truncate text-[#1E293B]">
                                {p.title || p.file_name}
                              </span>
                            </div>
                          );
                        })
                      )}
                    </div>
                  </div>
                )}
              </div>

              <button
                onClick={() => {
                  loadHistory();
                  setShowHistory(!showHistory);
                }}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg border text-xs font-semibold transition-colors ${
                  showHistory
                    ? "bg-[#172554] text-white border-[#172554]"
                    : "border-[#E2E8F0] text-[#1E293B] hover:bg-slate-50"
                }`}
              >
                <Clock className="w-3.5 h-3.5" />
                <span>History ({historyItems.length})</span>
              </button>

              <button
                onClick={handleClearChat}
                title="Reset conversation"
                className="p-1.5 rounded-lg border border-[#E2E8F0] text-[#64748B] hover:text-[#1E293B] hover:bg-slate-50 transition-colors"
              >
                <RotateCcw className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          {/* Search-mode specific metadata filters */}
          {mode === "search" && (
            <div className="pt-2 border-t border-[#E2E8F0] flex flex-wrap items-center gap-3 text-xs">
              <span className="text-[11px] font-semibold text-[#64748B] uppercase tracking-wide">
                Search Filters:
              </span>
              <input
                type="number"
                placeholder="Year from (e.g. 2020)"
                value={yearFrom}
                onChange={(e) => setYearFrom(e.target.value)}
                className="w-36 px-2.5 py-1 rounded-md border border-[#E2E8F0] text-xs focus:outline-none focus:border-[#2563EB]"
              />
              <input
                type="number"
                placeholder="Year to (e.g. 2026)"
                value={yearTo}
                onChange={(e) => setYearTo(e.target.value)}
                className="w-36 px-2.5 py-1 rounded-md border border-[#E2E8F0] text-xs focus:outline-none focus:border-[#2563EB]"
              />
              <input
                type="text"
                placeholder="Topic / keyword (e.g. Transformer)"
                value={topicFilter}
                onChange={(e) => setTopicFilter(e.target.value)}
                className="flex-1 min-w-[180px] px-2.5 py-1 rounded-md border border-[#E2E8F0] text-xs focus:outline-none focus:border-[#2563EB]"
              />
              {(yearFrom || yearTo || topicFilter) && (
                <button
                  onClick={() => {
                    setYearFrom("");
                    setYearTo("");
                    setTopicFilter("");
                  }}
                  className="text-[11px] text-[#2563EB] hover:underline"
                >
                  Clear Filters
                </button>
              )}
            </div>
          )}
        </div>

        {/* Messages Container */}
        <div className="flex-1 overflow-y-auto space-y-6 pr-2 mb-4">
          {messages.map((msg, i) => (
            <ChatMessage key={i} message={msg} />
          ))}

          {loading && (
            <div className="flex gap-4 max-w-xl mr-auto">
              <div className="w-8 h-8 rounded-full bg-[#2563EB] text-white flex items-center justify-center shrink-0">
                <Bot className="w-4 h-4" />
              </div>
              <div className="bg-white border border-[#E2E8F0] rounded-2xl p-4 shadow-2xs">
                <LoadingState message="Retrieving FAISS vector embeddings & extracting direct citations..." />
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Suggested Starter Questions */}
        {messages.length === 1 && (
          <div className="mb-4">
            <p className="text-[11px] font-semibold text-[#64748B] uppercase tracking-wider mb-2">
              Suggested Research Questions
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {STARTER_QUESTIONS.map((q, idx) => (
                <button
                  key={idx}
                  onClick={() => setInputQuery(q)}
                  className="text-left text-xs text-[#334155] p-2.5 rounded-lg bg-white border border-[#E2E8F0] hover:border-[#2563EB] hover:text-[#2563EB] transition-all shadow-2xs"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Query Input Bar */}
        <form onSubmit={handleSubmit} className="relative">
          <input
            type="text"
            placeholder={
              mode === "ask"
                ? "Ask a question (e.g., 'What datasets were used in the evaluation?')..."
                : "Enter semantic concepts to find matching paper passages..."
            }
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            disabled={loading}
            className="w-full pl-4 pr-24 py-3 rounded-xl border border-[#E2E8F0] bg-white text-xs text-[#1E293B] placeholder-[#94A3B8] shadow-2xs focus:outline-none focus:border-[#2563EB] transition-colors"
          />
          <button
            type="submit"
            disabled={!inputQuery.trim() || loading}
            className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#2563EB] hover:bg-blue-700 disabled:opacity-40 text-white text-xs font-semibold shadow-xs transition-colors"
          >
            <span>{mode === "ask" ? "Ask" : "Search"}</span>
            <Send className="w-3.5 h-3.5" />
          </button>
        </form>
      </div>

      {/* Revisitable History Sidebar */}
      {showHistory && (
        <aside className="w-72 bg-white border border-[#E2E8F0] rounded-xl p-4 shadow-2xs flex flex-col shrink-0">
          <div className="flex items-center justify-between pb-3 border-b border-[#E2E8F0]">
            <h4 className="text-xs font-bold text-[#172554] uppercase tracking-wider flex items-center gap-1.5">
              <Clock className="w-3.5 h-3.5 text-[#2563EB]" />
              Query History
            </h4>
            <button
              onClick={() => setShowHistory(false)}
              className="p-1 text-[#64748B] hover:text-[#1E293B] rounded"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>

          <div className="flex-1 overflow-y-auto mt-3 space-y-2 pr-1">
            {historyItems.length === 0 ? (
              <p className="text-xs text-[#94A3B8] text-center py-8">
                No past queries recorded yet.
              </p>
            ) : (
              historyItems.map((item, idx) => (
                <button
                  key={idx}
                  onClick={() => handleRevisitHistory(item)}
                  className="w-full text-left p-2.5 rounded-lg border border-[#E2E8F0] bg-slate-50/70 hover:bg-blue-50/40 hover:border-[#2563EB] transition-all space-y-1"
                >
                  <div className="flex items-center justify-between text-[10px]">
                    <span className="font-semibold uppercase text-[#0D9488]">
                      {item.type === "search" ? "Semantic Search" : "Q&A"}
                    </span>
                    <span className="text-[#64748B]">
                      {item.timestamp ? new Date(item.timestamp).toLocaleDateString() : ""}
                    </span>
                  </div>
                  <p className="text-xs font-medium text-[#1E293B] line-clamp-2">
                    {item.question || item.query}
                  </p>
                </button>
              ))
            )}
          </div>
        </aside>
      )}
    </div>
  );
}
