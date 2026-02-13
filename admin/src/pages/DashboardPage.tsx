import { useQuery } from "@tanstack/react-query";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { Activity, Users, Box, Zap } from "lucide-react";
import { getDashboard } from "../services/api";

const COLORS = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444"];

function StatCard({
  title,
  value,
  icon: Icon,
  color,
}: {
  title: string;
  value: number | string;
  icon: any;
  color: string;
}) {
  return (
    <div className="card flex items-center gap-4">
      <div className={`p-3 rounded-lg ${color}`}>
        <Icon size={24} className="text-white" />
      </div>
      <div>
        <p className="text-sm text-gray-500">{title}</p>
        <p className="text-2xl font-bold">{value}</p>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["dashboard"],
    queryFn: () => getDashboard().then((r) => r.data),
    refetchInterval: 30_000,
  });

  if (isLoading) {
    return <div className="text-center py-20 text-gray-500">Loading dashboard...</div>;
  }

  const stats = data || {
    total_analyses: 0,
    total_patients: 0,
    total_models: 0,
    active_training_jobs: 0,
    recent_analyses: [],
    model_performance: {},
    system_metrics: null,
  };

  const modelHealthData = Object.entries(stats.model_performance || {}).map(
    ([name, info]: [string, any]) => ({
      name,
      status: info.status,
      loaded: info.loaded ? 1 : 0,
    })
  );

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">MLOps Dashboard</h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard
          title="Total Analyses"
          value={stats.total_analyses}
          icon={Activity}
          color="bg-blue-500"
        />
        <StatCard
          title="Patients"
          value={stats.total_patients}
          icon={Users}
          color="bg-green-500"
        />
        <StatCard
          title="Registered Models"
          value={stats.total_models}
          icon={Box}
          color="bg-amber-500"
        />
        <StatCard
          title="Active Training"
          value={stats.active_training_jobs}
          icon={Zap}
          color="bg-red-500"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Model Health */}
        <div className="card">
          <h2 className="text-lg font-semibold mb-4">Model Health</h2>
          <div className="space-y-3">
            {modelHealthData.map((m) => (
              <div key={m.name} className="flex items-center justify-between">
                <span className="font-medium capitalize">{m.name}</span>
                <span
                  className={
                    m.status === "healthy"
                      ? "badge-green"
                      : m.status === "error"
                        ? "badge-red"
                        : "badge-yellow"
                  }
                >
                  {m.status}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* System Metrics */}
        {stats.system_metrics && (
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">System Resources</h2>
            <div className="space-y-4">
              <MetricBar
                label="CPU"
                value={stats.system_metrics.cpu_percent}
                max={100}
                unit="%"
              />
              <MetricBar
                label="RAM"
                value={stats.system_metrics.ram_used_mb}
                max={stats.system_metrics.ram_total_mb}
                unit="MB"
              />
              <MetricBar
                label="Disk"
                value={stats.system_metrics.disk_used_gb}
                max={stats.system_metrics.disk_total_gb}
                unit="GB"
              />
              {stats.system_metrics.gpu_memory_total_mb && (
                <MetricBar
                  label="GPU Mem"
                  value={stats.system_metrics.gpu_memory_used_mb || 0}
                  max={stats.system_metrics.gpu_memory_total_mb}
                  unit="MB"
                />
              )}
            </div>
          </div>
        )}
      </div>

      {/* Recent Analyses */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Recent Analyses</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b">
                <th className="pb-3 font-medium">ID</th>
                <th className="pb-3 font-medium">Type</th>
                <th className="pb-3 font-medium">Model</th>
                <th className="pb-3 font-medium">Prediction</th>
                <th className="pb-3 font-medium">Confidence</th>
                <th className="pb-3 font-medium">Date</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {stats.recent_analyses.map((a: any) => (
                <tr key={a.id}>
                  <td className="py-3">{a.id}</td>
                  <td className="py-3">
                    <span className="badge-blue">{a.type}</span>
                  </td>
                  <td className="py-3">{a.model}</td>
                  <td className="py-3 font-medium">
                    {a.prediction && (
                      <span
                        className={
                          a.prediction === "malignant" ? "text-red-600" : "text-green-600"
                        }
                      >
                        {a.prediction}
                      </span>
                    )}
                  </td>
                  <td className="py-3">
                    {a.confidence ? `${(a.confidence * 100).toFixed(1)}%` : "—"}
                  </td>
                  <td className="py-3 text-gray-500">{a.created_at?.slice(0, 10)}</td>
                </tr>
              ))}
              {stats.recent_analyses.length === 0 && (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-gray-400">
                    No analyses yet
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function MetricBar({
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
  const pct = max > 0 ? (value / max) * 100 : 0;
  const color = pct > 90 ? "bg-red-500" : pct > 70 ? "bg-amber-500" : "bg-green-500";

  return (
    <div>
      <div className="flex justify-between text-sm mb-1">
        <span className="font-medium">{label}</span>
        <span className="text-gray-500">
          {value.toFixed(0)} / {max.toFixed(0)} {unit}
        </span>
      </div>
      <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
        <div className={`h-full ${color} rounded-full`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
