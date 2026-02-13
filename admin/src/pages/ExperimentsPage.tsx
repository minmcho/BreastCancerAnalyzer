import { useQuery } from "@tanstack/react-query";
import { getExperiments, getBestModel } from "../services/api";

export default function ExperimentsPage() {
  const { data: experiments = [] } = useQuery({
    queryKey: ["experiments"],
    queryFn: () => getExperiments(50).then((r) => r.data),
  });

  const { data: bestModel } = useQuery({
    queryKey: ["best-model"],
    queryFn: () => getBestModel("accuracy").then((r) => r.data),
  });

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Experiment Tracking</h1>

      {/* Best Model */}
      {bestModel && bestModel.run_id && (
        <div className="card mb-6 border-green-200 bg-green-50">
          <h2 className="text-lg font-semibold text-green-800 mb-2">
            Best Model by Accuracy
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-green-600 font-medium">Run ID</span>
              <p className="font-mono text-xs mt-1">{bestModel.run_id}</p>
            </div>
            {bestModel.metrics &&
              Object.entries(bestModel.metrics).map(([k, v]) => (
                <div key={k}>
                  <span className="text-green-600 font-medium">{k}</span>
                  <p className="mt-1">{typeof v === "number" ? (v as number).toFixed(4) : String(v)}</p>
                </div>
              ))}
          </div>
        </div>
      )}

      {/* Experiments Table */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">MLflow Experiment Runs</h2>
        {experiments.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <p>No experiments recorded yet.</p>
            <p className="text-sm mt-1">
              Experiments will appear here once training jobs are run with MLflow tracking enabled.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b">
                  <th className="pb-3 font-medium">Run Name</th>
                  <th className="pb-3 font-medium">Status</th>
                  <th className="pb-3 font-medium">Metrics</th>
                  <th className="pb-3 font-medium">Parameters</th>
                  <th className="pb-3 font-medium">Started</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {experiments.map((exp: any) => (
                  <tr key={exp.run_id}>
                    <td className="py-3 font-medium">{exp.run_name || exp.run_id?.slice(0, 8)}</td>
                    <td className="py-3">
                      <span
                        className={
                          exp.status === "FINISHED"
                            ? "badge-green"
                            : exp.status === "FAILED"
                              ? "badge-red"
                              : "badge-yellow"
                        }
                      >
                        {exp.status}
                      </span>
                    </td>
                    <td className="py-3 text-xs">
                      {exp.metrics &&
                        Object.entries(exp.metrics)
                          .slice(0, 3)
                          .map(([k, v]) => (
                            <div key={k}>
                              {k}: {typeof v === "number" ? (v as number).toFixed(4) : String(v)}
                            </div>
                          ))}
                    </td>
                    <td className="py-3 text-xs text-gray-600">
                      {exp.params &&
                        Object.entries(exp.params)
                          .slice(0, 3)
                          .map(([k, v]) => (
                            <div key={k}>
                              {k}: {String(v)}
                            </div>
                          ))}
                    </td>
                    <td className="py-3 text-gray-500">
                      {exp.start_time
                        ? new Date(exp.start_time).toLocaleDateString()
                        : "—"}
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
