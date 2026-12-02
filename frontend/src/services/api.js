import axios from "axios";

const API_BASE_URL = "http://127.0.0.1:8000/api";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Response interceptor to unwrap standard response envelope
apiClient.interceptors.response.use(
  (response) => {
    if (response.data && response.data.success !== undefined) {
      if (!response.data.success) {
        return Promise.reject(new Error(response.data.error || "Unknown server error"));
      }
      return response.data.data;
    }
    return response.data;
  },
  (error) => {
    const errorMsg =
      error.response?.data?.error ||
      error.response?.data?.detail ||
      error.message ||
      "Network or Server Error";
    return Promise.reject(new Error(errorMsg));
  }
);

export const api = {
  // System & Dashboard
  getHealth: () => apiClient.get("/health"),
  getDashboardStats: () => apiClient.get("/dashboard/stats"),
  reindexVectors: () => apiClient.post("/system/reindex"),
  clearHistory: () => apiClient.delete("/history"),

  // Papers & Upload
  uploadPapers: (formData, onProgress) =>
    apiClient.post("/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percent);
        }
      },
    }),
  getPapers: (params = {}) => apiClient.get("/papers", { params }),
  getPaper: (id) => apiClient.get(`/papers/${id}`),
  deletePaper: (id) => apiClient.delete(`/papers/${id}`),
  reprocessPaper: (id) => apiClient.post(`/papers/${id}/process`),
  getPaperSummary: (id) => apiClient.get(`/papers/${id}/summary`),
  getPaperFileUrl: (id) => `${API_BASE_URL}/papers/${id}/file`,

  // Search & QA
  searchPapers: (payload) => apiClient.post("/search", payload),
  askQuestion: (payload) => apiClient.post("/ask", payload),
  getHistory: () => apiClient.get("/history"),

  // Comparison & Gaps
  comparePapers: (paper_ids) => apiClient.post("/compare", { paper_ids }),
  getGapAnalysis: (paper_ids = null) =>
    apiClient.post("/gap-analysis", { paper_ids: paper_ids && paper_ids.length > 0 ? paper_ids : null }),

  // Reports
  generateReport: (payload) => apiClient.post("/reports/generate", payload),
  getReports: () => apiClient.get("/reports"),
  getReportPdfUrl: (reportId) => `${API_BASE_URL}/reports/${reportId}/file`,
};

export default api;
