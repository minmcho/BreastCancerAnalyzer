interface Analysis {
  id: number;
  type: string;
  model: string;
  prediction?: string;
  confidence?: number;
  created_at?: string;
}

interface RecentAnalysesTableProps {
  analyses: Analysis[];
}

export default function RecentAnalysesTable({ analyses }: RecentAnalysesTableProps) {
  return (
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
          {analyses.map((a) => (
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
                {a.confidence ? `${(a.confidence * 100).toFixed(1)}%` : "\u2014"}
              </td>
              <td className="py-3 text-gray-500">{a.created_at?.slice(0, 10)}</td>
            </tr>
          ))}
          {analyses.length === 0 && (
            <tr>
              <td colSpan={6} className="py-8 text-center text-gray-400">
                No analyses yet
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
