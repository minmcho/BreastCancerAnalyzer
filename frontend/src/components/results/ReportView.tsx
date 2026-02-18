interface ReportViewProps {
  report: string;
}

export default function ReportView({ report }: ReportViewProps) {
  return (
    <div className="card">
      <h3 className="font-bold mb-3">AI Medical Report</h3>
      <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap text-xs leading-relaxed max-h-96 overflow-y-auto">
        {report}
      </div>
    </div>
  );
}
