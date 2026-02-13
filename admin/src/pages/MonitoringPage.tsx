import { useQuery } from "@tanstack/react-query";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { getSystemMetrics, getModelHealth } from "../services/api";

export default function MonitoringPage() {
  const { data: metrics } = useQuery({
    queryKey: ["system-metrics"],
    queryFn: () => getSystemMetrics().then((r) => r.data),
    refetchInterval: 5_000,
  });

  const { data: health } = useQuery({
    queryKey: ["model-health"],
    queryFn: () => getModelHealth().then((r) => r.data),
    refetchInterval: 15_000,
  });

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">System Monitoring</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Resource Gauges */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Resource Utilization</h2>
          {metrics ? (
            <div className="space-y-5">
              <ResourceGauge
                label="CPU"
                value={metrics.cpu_percent}
                max={100}
                unit="%"
              />
              <ResourceGauge
                label="RAM"
                value={metrics.ram_used_mb}
                max={metrics.ram_total_mb}
                unit="MB"
              />
              <ResourceGauge
                label="Disk"
                value={metrics.disk_used_gb}
                max={metrics.disk_total_gb}
                unit="GB"
              />
              {metrics.gpu_memory_total_mb != null && (
                <>
                  <ResourceGauge
                    label="GPU Memory"
                    value={metrics.gpu_memory_used_mb || 0}
                    max={metrics.gpu_memory_total_mb}
                    unit="MB"
                  />
                  {metrics.gpu_utilization != null && (
                    <ResourceGauge
                      label="GPU Utilization"
                      value={metrics.gpu_utilization}
                      max={100}
                      unit="%"
                    />
                  )}
                </>
              )}
            </div>
          ) : (
            <p className="text-gray-400 text-center py-8">Loading metrics...</p>
          )}
        </div>

        {/* Model Health */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Model Status</h2>
          {health ? (
            <div className="space-y-4">
              {Object.entries(health).map(([name, info]: [string, any]) => (
                <div
                  key={name}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                >
                  <div>
                    <p className="font-medium capitalize">{name}</p>
                    <p className="text-xs text-gray-500">
                      {info.loaded ? "Model loaded in memory" : "Not loaded"}
                    </p>
                  </div>
                  <StatusIndicator status={info.status} />
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-400 text-center py-8">Loading health status...</p>
          )}
        </div>
      </div>

      {/* Prometheus Info */}
      <div className="card mt-6">
        <h2 className="text-lg font-semibold mb-3">Metrics Endpoints</h2>
        <p className="text-sm text-gray-600 mb-4">
          Prometheus metrics are exposed for integration with Grafana dashboards.
        </p>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="font-medium">Prometheus</p>
            <code className="text-xs text-primary-600">/metrics</code>
          </div>
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="font-medium">Health Check</p>
            <code className="text-xs text-primary-600">/health</code>
          </div>
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="font-medium">API Docs</p>
            <code className="text-xs text-primary-600">/docs</code>
          </div>
        </div>
      </div>
    </div>
  );
}

function ResourceGauge({
  label,
  value,
  max,
  unit,
}: {
  label: string;
  value: number;
  max: number;
  unit: string;
}) {
  const pct = max > 0 ? Math.min((value / max) * 100, 100) : 0;
  const color =
    pct > 90 ? "bg-red-500" : pct > 75 ? "bg-amber-500" : "bg-green-500";

  return (
    <div>
      <div className="flex justify-between text-sm mb-1.5">
        <span className="font-medium">{label}</span>
        <span className="text-gray-500">
          {value.toFixed(1)} / {max.toFixed(1)} {unit} ({pct.toFixed(0)}%)
        </span>
      </div>
      <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
        <div
          className={`h-full ${color} rounded-full transition-all duration-500`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

function StatusIndicator({ status }: { status: string }) {
  const styles: Record<string, { dot: string; text: string }> = {
    healthy: { dot: "bg-green-500", text: "text-green-700" },
    error: { dot: "bg-red-500", text: "text-red-700" },
    not_loaded: { dot: "bg-gray-400", text: "text-gray-500" },
    template_only: { dot: "bg-amber-500", text: "text-amber-700" },
  };
  const s = styles[status] || styles.not_loaded;

  return (
    <div className={`flex items-center gap-2 ${s.text} text-sm font-medium`}>
      <div className={`w-2.5 h-2.5 rounded-full ${s.dot}`} />
      {status.replace("_", " ")}
    </div>
  );
}
