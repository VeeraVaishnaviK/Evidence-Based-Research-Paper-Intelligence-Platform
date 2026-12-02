import React, { useState } from "react";
import { Bot, User, Copy, Check, AlertCircle, Sparkles } from "lucide-react";
import EvidenceCard from "./EvidenceCard";

export default function ChatMessage({ message }) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (isUser) {
    return (
      <div className="flex justify-end gap-3 max-w-3xl ml-auto">
        <div className="bg-[#172554] text-white rounded-2xl rounded-tr-xs px-5 py-3 text-sm leading-relaxed shadow-xs">
          <p className="font-normal">{message.content}</p>
        </div>
        <div className="w-8 h-8 rounded-full bg-slate-200 flex items-center justify-center text-[#1E293B] shrink-0 mt-0.5">
          <User className="w-4 h-4" />
        </div>
      </div>
    );
  }

  // Assistant message
  const hasLowEvidence = message.has_sufficient_evidence === false;

  return (
    <div className="flex gap-4 max-w-4xl mr-auto">
      <div className="w-8 h-8 rounded-full bg-[#2563EB] text-white flex items-center justify-center shrink-0 mt-0.5 shadow-xs">
        <Bot className="w-4 h-4" />
      </div>

      <div className="flex-1 space-y-4">
        {/* Main answer card */}
        <div className="bg-white border border-[#E2E8F0] rounded-2xl rounded-tl-xs p-5 shadow-2xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-semibold text-[#172554] flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-teal-600" />
              Evidence-Grounded Answer
            </span>
            <button
              onClick={handleCopy}
              className="text-xs text-[#64748B] hover:text-[#1E293B] flex items-center gap-1 transition-colors"
            >
              {copied ? (
                <>
                  <Check className="w-3 h-3 text-emerald-600" />
                  <span className="text-emerald-600">Copied</span>
                </>
              ) : (
                <>
                  <Copy className="w-3 h-3" />
                  <span>Copy</span>
                </>
              )}
            </button>
          </div>

          {/* Insufficient evidence warning */}
          {hasLowEvidence && (
            <div className="mb-3 p-3 bg-amber-50 border border-amber-200 rounded-lg flex items-start gap-2.5 text-xs text-amber-800">
              <AlertCircle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
              <span>
                <strong>Insufficient Evidence:</strong> The analyzed corpus did not contain passages with sufficient relevance to answer this query with high confidence. Below is what was retrieved.
              </span>
            </div>
          )}

          {/* Answer text */}
          <div className="text-sm text-[#1E293B] leading-relaxed whitespace-pre-wrap">
            {message.content}
          </div>
        </div>

        {/* Citations section */}
        {message.citations && message.citations.length > 0 && (
          <div className="space-y-2">
            <h5 className="text-xs font-semibold uppercase tracking-wider text-[#64748B] px-1">
              Supporting Citations ({message.citations.length})
            </h5>
            <div className="grid grid-cols-1 gap-2.5">
              {message.citations.map((c, i) => (
                <EvidenceCard key={i} citation={c} index={i} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
