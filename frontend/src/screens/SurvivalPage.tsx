import { useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from "recharts";
import { Activity, TrendingDown } from "lucide-react";
import { predictSurvival, createPatient } from "../services/api";

interface SurvivalResult {
  survival_months_median: number;
  survival_probability_1yr: number;
  survival_probability_3yr: number;
  survival_probability_5yr: number;
  risk_group: string;
  risk_score: number;
  survival_curve: { month: number; probability: number }[];
  factors_analysis: Record<string, string>;
}

export default function SurvivalPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<SurvivalResult | null>(null);
  const [form, setForm] = useState({
    age: 55,
    tumor_size_cm: 2.0,
    tumor_grade: 2,
    lymph_nodes_positive: 0,
    er_status: true,
    pr_status: true,
    her2_status: false,
    stage: "II",
  });

  const update = (key: string, value: any) => setForm({ ...form, [key]: value });

  const handlePredict = async () => {
    setLoading(true);
    try {
      const patientRes = await createPatient({ patient_id: `S-${Date.now()}` });
      const caseId = patientRes.data.id;

      const res = await predictSurvival({
        case_id: caseId,
        ...form,
      });
      setResult(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const riskColors: Record<string, string> = {
    low: "text-green-600 bg-green-50",
    medium: "text-amber-600 bg-amber-50",
    high: "text-red-600 bg-red-50",
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-12">
      <h1 className="section-title mb-2">Survival Prediction</h1>
      <p className="text-gray-500 mb-8">
        Enter clinical features to generate a personalized survival prediction.
      </p>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
        {/* Input Form */}
        <div className="lg:col-span-2">
          <div className="card">
            <h2 className="font-bold mb-4">Clinical Features</h2>
            <div className="space-y-3">
              <div>
                <label className="block text-xs font-medium mb-1">Age</label>
                <input
                  type="number"
                  className="input"
                  value={form.age}
                  onChange={(e) => update("age", parseInt(e.target.value))}
                  min={18}
                  max={100}
                />
              </div>

              <div>
                <label className="block text-xs font-medium mb-1">
                  Tumor Size (cm)
                </label>
                <input
                  type="number"
                  className="input"
                  value={form.tumor_size_cm}
                  onChange={(e) => update("tumor_size_cm", parseFloat(e.target.value))}
                  step={0.1}
                  min={0.1}
                />
              </div>

              <div>
                <label className="block text-xs font-medium mb-1">
                  Tumor Grade
                </label>
                <select
                  className="input"
                  value={form.tumor_grade}
                  onChange={(e) => update("tumor_grade", parseInt(e.target.value))}
                >
                  <option value={1}>Grade 1 (Well-differentiated)</option>
                  <option value={2}>Grade 2 (Moderately-differentiated)</option>
                  <option value={3}>Grade 3 (Poorly-differentiated)</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium mb-1">Stage</label>
                <select
                  className="input"
                  value={form.stage}
                  onChange={(e) => update("stage", e.target.value)}
                >
                  <option value="I">Stage I</option>
                  <option value="II">Stage II</option>
                  <option value="III">Stage III</option>
                  <option value="IV">Stage IV</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium mb-1">
                  Positive Lymph Nodes
                </label>
                <input
                  type="number"
                  className="input"
                  value={form.lymph_nodes_positive}
                  onChange={(e) =>
                    update("lymph_nodes_positive", parseInt(e.target.value))
                  }
                  min={0}
                />
              </div>

              <div className="space-y-2 pt-2">
                <label className="flex items-center gap-2 text-sm cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.er_status}
                    onChange={(e) => update("er_status", e.target.checked)}
                    className="rounded"
                  />
                  ER Positive
                </label>
                <label className="flex items-center gap-2 text-sm cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.pr_status}
                    onChange={(e) => update("pr_status", e.target.checked)}
                    className="rounded"
                  />
                  PR Positive
                </label>
                <label className="flex items-center gap-2 text-sm cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.her2_status}
                    onChange={(e) => update("her2_status", e.target.checked)}
                    className="rounded"
                  />
                  HER2 Positive
                </label>
              </div>

              <button
                className="btn-brand w-full mt-4"
                onClick={handlePredict}
                disabled={loading}
              >
                {loading ? "Predicting..." : "Predict Survival"}
              </button>
            </div>
          </div>
        </div>

        {/* Results */}
        <div className="lg:col-span-3 space-y-6">
          {result ? (
            <>
              {/* Key Metrics */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                <MetricCard
                  label="1-Year"
                  value={`${(result.survival_probability_1yr * 100).toFixed(1)}%`}
                />
                <MetricCard
                  label="3-Year"
                  value={`${(result.survival_probability_3yr * 100).toFixed(1)}%`}
                />
                <MetricCard
                  label="5-Year"
                  value={`${(result.survival_probability_5yr * 100).toFixed(1)}%`}
                />
                <div
                  className={`card text-center ${riskColors[result.risk_group]}`}
                >
                  <p className="text-xs font-medium mb-1">Risk Group</p>
                  <p className="text-xl font-bold capitalize">
                    {result.risk_group}
                  </p>
                </div>
              </div>

              {/* Survival Curve */}
              <div className="card">
                <h3 className="font-bold mb-4">Kaplan-Meier Survival Curve</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={result.survival_curve}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                    <XAxis
                      dataKey="month"
                      label={{ value: "Months", position: "bottom" }}
                      tick={{ fontSize: 12 }}
                    />
                    <YAxis
                      domain={[0, 1]}
                      tickFormatter={(v: number) => `${(v * 100).toFixed(0)}%`}
                      tick={{ fontSize: 12 }}
                    />
                    <Tooltip
                      formatter={(v: number) => `${(v * 100).toFixed(1)}%`}
                      labelFormatter={(l) => `Month ${l}`}
                    />
                    <ReferenceLine y={0.5} stroke="#999" strokeDasharray="5 5" />
                    <Line
                      type="stepAfter"
                      dataKey="probability"
                      stroke="#ec4899"
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
                <p className="text-xs text-gray-400 text-center mt-2">
                  Median survival: {result.survival_months_median.toFixed(1)} months
                </p>
              </div>

              {/* Factor Analysis */}
              <div className="card">
                <h3 className="font-bold mb-3">Risk Factor Analysis</h3>
                <div className="space-y-3">
                  {Object.entries(result.factors_analysis).map(([k, v]) => (
                    <div key={k} className="bg-gray-50 rounded-lg p-3">
                      <p className="text-xs font-medium text-gray-500 capitalize mb-1">
                        {k.replace("_", " ")}
                      </p>
                      <p className="text-sm text-gray-700">{v}</p>
                    </div>
                  ))}
                </div>
              </div>
            </>
          ) : (
            <div className="card text-center text-gray-400 py-20">
              <Activity className="mx-auto mb-3" size={40} />
              <p>Enter clinical features and click Predict to see results</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function MetricCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="card text-center">
      <p className="text-xs text-gray-500 font-medium mb-1">{label} Survival</p>
      <p className="text-xl font-bold text-gray-900">{value}</p>
    </div>
  );
}
