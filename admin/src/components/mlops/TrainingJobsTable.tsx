const STATUS_STYLES: Record<string, string> = {
  pending: "badge-yellow",
  running: "badge-blue",
  completed: "badge-green",
  failed: "badge-red",
};

interface TrainingJob {
  id: number;
  job_name: string;
  model_type: string;
  status: string;
  metrics?: Record<string, number>;
  started_at?: string;
  completed_at?: string;
}

interface TrainingJobsTableProps {
  jobs: TrainingJob[];
}

export default function TrainingJobsTable({ jobs }: TrainingJobsTableProps) {
  if (jobs.length === 0) {
    return (
      <div className="text-center py-12 text-gray-400">
        <p className="text-lg">No training jobs yet</p>
        <p className="text-sm mt-1">Start a fine-tuning job from the Fine-Tuning page</p>
      </div>
    );
  }

  return (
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
          {jobs.map((job) => (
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
                        {k}: {typeof v === "number" ? v.toFixed(4) : String(v)}
                      </div>
                    ))}
                  </div>
                ) : (
                  "\u2014"
                )}
              </td>
              <td className="py-3 text-gray-500">{job.started_at?.slice(0, 16) || "\u2014"}</td>
              <td className="py-3 text-gray-500">
                {job.completed_at?.slice(0, 16) || "\u2014"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
