import React from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import DashboardLayout from "./layouts/DashboardLayout";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import Library from "./pages/Library";
import PaperDetails from "./pages/PaperDetails";
import Assistant from "./pages/Assistant";
import Compare from "./pages/Compare";
import GapAnalysis from "./pages/GapAnalysis";
import Reports from "./pages/Reports";
import Settings from "./pages/Settings";
import { ToastProvider } from "./hooks/useToast";

export default function App() {
  return (
    <ToastProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<DashboardLayout />}>
            <Route index element={<Dashboard />} />
            <Route path="upload" element={<Upload />} />
            <Route path="library" element={<Library />} />
            <Route path="papers/:id" element={<PaperDetails />} />
            <Route path="assistant" element={<Assistant />} />
            <Route path="compare" element={<Compare />} />
            <Route path="gaps" element={<GapAnalysis />} />
            <Route path="reports" element={<Reports />} />
            <Route path="settings" element={<Settings />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ToastProvider>
  );
}
