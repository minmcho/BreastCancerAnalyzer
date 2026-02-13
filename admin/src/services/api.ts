import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "/api/v1";

const api = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
});

// Attach auth token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("admin_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("admin_token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

// Auth
export const login = (email: string, password: string) =>
  api.post("/auth/login", { email, password });

// Dashboard
export const getDashboard = () => api.get("/admin/dashboard");

// Models
export const getModels = () => api.get("/admin/models");
export const registerModel = (data: any) => api.post("/admin/models", data);
export const activateModel = (id: number) =>
  api.post(`/admin/models/${id}/activate`);

// Training Jobs
export const getTrainingJobs = () => api.get("/admin/training-jobs");
export const createTrainingJob = (data: any) =>
  api.post("/admin/training-jobs", data);
export const startFinetune = (data: any) => api.post("/admin/finetune", data);
export const getTrainingStatus = (id: number) =>
  api.get(`/admin/training-jobs/${id}/status`);

// Experiments
export const getExperiments = (limit = 20) =>
  api.get(`/admin/experiments?limit=${limit}`);
export const getBestModel = (metric = "accuracy") =>
  api.get(`/admin/experiments/best?metric=${metric}`);

// System
export const getSystemMetrics = () => api.get("/admin/system/metrics");
export const getModelHealth = () => api.get("/admin/system/health");

export default api;
