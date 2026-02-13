import { useQuery } from "@tanstack/react-query";
import { getTrainingJobs } from "../services/api";

const STATUS_STYLES: Record<string, string> = {
  pending: "badge-yellow",
  running: "badge-blue",
  completed: "badge-green",
  failed: "badge-red",
};

export default function TrainingPage() {
  const { data: jobs = [], isLoading } = useQuery({
    queryKey: ["training-jobs"],
    queryFn: () => getTrainingJobs().then((r) => r.data),
    refetchInterval: 10_000,
  });

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Training Jobs</h1>

      <div className="card">
        {isLoading ? (
          <p className="text-gray-500 text-center py-8">Loading jobs...</p>
        ) : jobs.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <p className="text-lg">No training jobs yet</p>
            <p className="text-sm mt-1">Start a fine-tuning job from the Fine-Tuning page</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b">
                  <th className="pb-3 font-medium">ID</th>
                  <th className="pb-3 font-medium">Name</th>
                  <th className="pb-3 font-medium">Model</th>
                  <th className="pb-3 font-medium">Status</th>
                  <th className="pb-3 font-medium">Metrics</th>
                  <th className="pb-3 font-medium">Started</th>
                  <th className="pb-3 font-medium">Completed</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {jobs.map((job: any) => (
                  <tr key={job.id}>
                    <td className="py-3">{job.id}</td>
                    <td className="py-3 font-medium">{job.job_name}</td>
                    <td className="py-3">{job.model_type}</td>
                    <td className="py-3">
                      <span className={STATUS_STYLES[job.status] || "badge-yellow"}>
                        {job.status}
                      </span>
                    </td>
                    <td className="py-3 text-xs text-gray-600">
                      {job.metrics ? (
                        <div>
                          {Object.entries(job.metrics).map(([k, v]) => (
                            <div key={k}>
                              {k}: {typeof v === "number" ? (v as number).toFixed(4) : String(v)}
                            </div>
                          ))}
                        </div>
                      ) : (
                        "—"
                      )}
                    </td>
                    <td className="py-3 text-gray-500">
                      {job.started_at?.slice(0, 16) || "—"}
                    </td>
                    <td className="py-3 text-gray-500">
                      {job.completed_at?.slice(0, 16) || "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
