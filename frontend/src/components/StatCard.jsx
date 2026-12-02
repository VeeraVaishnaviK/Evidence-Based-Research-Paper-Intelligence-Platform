import React from "react";

export default function StatCard({ title, value, subtitle, icon: Icon, badge }) {
  return (
    <div className="bg-white rounded-xl border border-[#E2E8F0] p-5 shadow-2xs hover:border-slate-300 transition-all">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold text-[#64748B] tracking-wider uppercase">
          {title}
        </span>
        {Icon && (
          <div className="p-2 rounded-lg bg-slate-50 border border-[#E2E8F0] text-[#172554]">
            <Icon className="w-4 h-4 text-[#2563EB]" />
          </div>
        )}
      </div>

      <div className="mt-3 flex items-baseline gap-2">
        <span className="text-2xl font-bold text-[#1E293B] tracking-tight">{value}</span>
        {badge && (
          <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
            {badge}
          </span>
        )}
      </div>

      {subtitle && (
        <p className="mt-1 text-xs text-[#64748B] font-normal leading-relaxed">
          {subtitle}
        </p>
      )}
    </div>
  );
}
