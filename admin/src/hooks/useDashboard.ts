import { useQuery } from "@tanstack/react-query";
import {
  getDashboard,
  getModels,
  getTrainingJobs,
  getSystemMetrics,
  getModelHealth,
  getExperiments,
} from "../services/api";

export function useDashboard() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: () => getDashboard().then((r) => r.data),
    refetchInterval: 30_000,
  });
}

export function useModels() {
  return useQuery({
    queryKey: ["models"],
    queryFn: () => getModels().then((r) => r.data),
  });
}

export function useTrainingJobs() {
  return useQuery({
    queryKey: ["training-jobs"],
    queryFn: () => getTrainingJobs().then((r) => r.data),
    refetchInterval: 10_000,
  });
}

export function useSystemMetrics() {
  return useQuery({
    queryKey: ["system-metrics"],
    queryFn: () => getSystemMetrics().then((r) => r.data),
    refetchInterval: 5_000,
  });
}

export function useModelHealth() {
  return useQuery({
    queryKey: ["model-health"],
    queryFn: () => getModelHealth().then((r) => r.data),
    refetchInterval: 15_000,
  });
}

export function useExperiments(limit = 50) {
  return useQuery({
    queryKey: ["experiments", limit],
    queryFn: () => getExperiments(limit).then((r) => r.data),
  });
}
