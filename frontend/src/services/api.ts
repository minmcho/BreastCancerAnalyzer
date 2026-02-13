import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "/api/v1";

const api = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth
export const register = (email: string, password: string, full_name: string) =>
  api.post("/auth/register", { email, password, full_name });

export const loginUser = (email: string, password: string) =>
  api.post("/auth/login", { email, password });

// Patient Cases
export const createPatient = (data: {
  patient_id: string;
  age?: number;
  gender?: string;
  clinical_notes?: string;
}) => api.post("/analysis/patients", data);

export const getPatients = () => api.get("/analysis/patients");

// Classification
export const classifyImage = (formData: FormData) =>
  api.post("/analysis/classify", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

// Segmentation
export const segmentImage = (formData: FormData) =>
  api.post("/analysis/segment", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });

// Survival
export const predictSurvival = (data: any) =>
  api.post("/analysis/survival", data);

// Reports
export const generateReport = (data: {
  case_id: number;
  report_type?: string;
  model?: string;
}) => api.post("/analysis/report", data);

// Results
export const getCaseResults = (caseId: number) =>
  api.get(`/analysis/results/${caseId}`);

export default api;
