import { useQuery } from "@tanstack/react-query";
import { getPatients, getCaseResults } from "../services/api";

export function usePatients() {
  return useQuery({
    queryKey: ["patients"],
    queryFn: () => getPatients().then((r) => r.data),
  });
}

export function useCaseResults(caseId: number | null) {
  return useQuery({
    queryKey: ["results", caseId],
    queryFn: () => (caseId ? getCaseResults(caseId).then((r) => r.data) : []),
    enabled: !!caseId,
  });
}
