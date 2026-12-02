import React from "react";
import { Loader2 } from "lucide-react";

export default function LoadingState({ message = "Loading data...", fullPage = false }) {
  if (fullPage) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-3">
        <Loader2 className="w-8 h-8 animate-spin text-[#2563EB]" />
        <p className="text-sm font-medium text-[#64748B]">{message}</p>
      </div>
    );
  }

  return (
    <div className="py-8 flex flex-col items-center justify-center gap-2">
      <Loader2 className="w-5 h-5 animate-spin text-[#2563EB]" />
      <span className="text-xs text-[#64748B] font-medium">{message}</span>
    </div>
  );
}
