import React, { useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  UploadCloud,
  BookOpen,
  BotMessageSquare,
  GitCompare,
  TrendingUp,
  FileText,
  Settings,
  Sparkles,
  Server
} from "lucide-react";
import { api } from "../services/api";

const navItems = [
  { name: "Dashboard", path: "/", icon: LayoutDashboard },
  { name: "Upload Papers", path: "/upload", icon: UploadCloud },
  { name: "Paper Library", path: "/library", icon: BookOpen },
  { name: "AI Assistant", path: "/assistant", icon: BotMessageSquare },
  { name: "Compare Papers", path: "/compare", icon: GitCompare },
  { name: "Research Gaps", path: "/gaps", icon: TrendingUp },
  { name: "Review Reports", path: "/reports", icon: FileText },
  { name: "Settings", path: "/settings", icon: Settings },
];

export default function Sidebar() {
  const [systemHealth, setSystemHealth] = useState({ online: false, papers: 0 });

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const res = await api.getHealth();
        setSystemHealth({
          online: res.status === "online",
          papers: res.processed_papers || 0,
        });
      } catch (e) {
        setSystemHealth({ online: false, papers: 0 });
      }
    };
    checkHealth();
    const interval = setInterval(checkHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <aside className="w-64 bg-white border-r border-[#E2E8F0] flex flex-col justify-between h-screen fixed left-0 top-0 z-30 select-none">
      <div>
        {/* Brand header */}
        <div className="h-16 flex items-center px-6 border-b border-[#E2E8F0] gap-3">
          <div className="w-8 h-8 rounded-lg bg-[#172554] flex items-center justify-center text-white shadow-sm">
            <Sparkles className="w-4 h-4 text-teal-400" />
          </div>
          <div>
            <h1 className="font-bold text-[#172554] text-base leading-tight tracking-tight">
              Evi-RE Intelligence
            </h1>
            <p className="text-[11px] text-[#64748B] font-medium tracking-wide uppercase">
              Academic NLP Engine
            </p>
          </div>
        </div>

        {/* Navigation list */}
        <nav className="p-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-150 ${
                    isActive
                      ? "bg-[#172554] text-white shadow-sm"
                      : "text-[#64748B] hover:text-[#1E293B] hover:bg-slate-50"
                  }`
                }
              >
                {({ isActive }) => (
                  <>
                    <Icon className={`w-4 h-4 ${isActive ? "text-teal-400" : "text-[#64748B]"}`} />
                    <span>{item.name}</span>
                  </>
                )}
              </NavLink>
            );
          })}
        </nav>
      </div>

      {/* Footer System Status */}
      <div className="p-4 border-t border-[#E2E8F0] bg-slate-50/50 m-3 rounded-lg border">
        <div className="flex items-center justify-between text-xs">
          <div className="flex items-center gap-2">
            <span
              className={`w-2 h-2 rounded-full ${
                systemHealth.online ? "bg-emerald-500 animate-pulse" : "bg-rose-500"
              }`}
            />
            <span className="font-medium text-[#1E293B]">
              {systemHealth.online ? "Engine Ready" : "Connecting..."}
            </span>
          </div>
          <Server className="w-3.5 h-3.5 text-[#64748B]" />
        </div>
        <div className="mt-2 text-[11px] text-[#64748B] flex justify-between">
          <span>Active Corpus:</span>
          <span className="font-semibold text-[#172554]">{systemHealth.papers} papers</span>
        </div>
      </div>
    </aside>
  );
}
