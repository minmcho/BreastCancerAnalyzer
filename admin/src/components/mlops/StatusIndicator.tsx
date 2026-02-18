const styles: Record<string, { dot: string; text: string }> = {
  healthy: { dot: "bg-green-500", text: "text-green-700" },
  error: { dot: "bg-red-500", text: "text-red-700" },
  not_loaded: { dot: "bg-gray-400", text: "text-gray-500" },
  template_only: { dot: "bg-amber-500", text: "text-amber-700" },
};

interface StatusIndicatorProps {
  status: string;
}

export default function StatusIndicator({ status }: StatusIndicatorProps) {
  const s = styles[status] || styles.not_loaded;

  return (
    <div className={`flex items-center gap-2 ${s.text} text-sm font-medium`}>
      <div className={`w-2.5 h-2.5 rounded-full ${s.dot}`} />
      {status.replace("_", " ")}
    </div>
  );
}
