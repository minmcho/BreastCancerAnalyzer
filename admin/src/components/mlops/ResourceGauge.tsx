interface ResourceGaugeProps {
  label: string;
  value: number;
  max: number;
  unit: string;
}

export default function ResourceGauge({ label, value, max, unit }: ResourceGaugeProps) {
  const pct = max > 0 ? Math.min((value / max) * 100, 100) : 0;
  const color = pct > 90 ? "bg-red-500" : pct > 75 ? "bg-amber-500" : "bg-green-500";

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
