interface MetricBarProps {
  label: string;
  value: number;
  max: number;
  unit: string;
}

export default function MetricBar({ label, value, max, unit }: MetricBarProps) {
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
