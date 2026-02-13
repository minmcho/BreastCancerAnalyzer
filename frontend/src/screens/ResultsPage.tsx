import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getPatients, getCaseResults, generateReport } from "../services/api";
import { FileText, ChevronRight, Loader2 } from "lucide-react";

export default function ResultsPage() {
  const [selectedCase, setSelectedCase] = useState<number | null>(null);
  const [generatingReport, setGeneratingReport] = useState(false);
  const [report, setReport] = useState<string | null>(null);

  const { data: patients = [] } = useQuery({
    queryKey: ["patients"],
    queryFn: () => getPatients().then((r) => r.data),
  });

  const { data: results = [], isLoading: loadingResults } = useQuery({
    queryKey: ["results", selectedCase],
    queryFn: () =>
      selectedCase ? getCaseResults(selectedCase).then((r) => r.data) : [],
    enabled: !!selectedCase,
  });

  const handleGenerateReport = async () => {
    if (!selectedCase) return;
    setGeneratingReport(true);
    try {
      const res = await generateReport({
        case_id: selectedCase,
        report_type: "comprehensive",
        model: "llama",
      });
      setReport(res.data.report);
    } catch (err) {
      console.error(err);
    } finally {
      setGeneratingReport(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto px-4 py-12">
      <h1 className="section-title mb-2">Analysis Results</h1>
      <p className="text-gray-500 mb-8">
        View past analyses and generate comprehensive reports.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Patient List */}
        <div className="card">
          <h2 className="font-bold mb-4">Patient Cases</h2>
          <div className="space-y-1 max-h-[600px] overflow-y-auto">
            {patients.length === 0 ? (
              <p className="text-sm text-gray-400 text-center py-8">
                No patient cases yet
              </p>
            ) : (
              patients.map((p: any) => (
                <button
                  key={p.id}
                  onClick={() => {
                    setSelectedCase(p.id);
                    setReport(null);
                  }}
                  className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-sm text-left transition-colors ${
                    selectedCase === p.id
                      ? "bg-brand-50 text-brand-700"
                      : "hover:bg-gray-50"
                  }`}
                >
                  <div>
                    <p className="font-medium">{p.patient_id}</p>
                    <p className="text-xs text-gray-400">
                      {p.created_at?.slice(0, 10)}
                    </p>
                  </div>
                  <ChevronRight size={16} className="text-gray-300" />
                </button>
              ))
            )}
          </div>
        </div>

        {/* Results Detail */}
        <div className="md:col-span-2 space-y-4">
          {selectedCase ? (
            <>
              {loadingResults ? (
                <div className="card text-center py-12 text-gray-400">
                  <Loader2 className="animate-spin mx-auto mb-2" size={24} />
                  Loading results...
                </div>
              ) : results.length === 0 ? (
                <div className="card text-center py-12 text-gray-400">
                  No analysis results for this case
                </div>
              ) : (
                results.map((r: any) => (
                  <div key={r.id} className="card">
                    <div className="flex items-center justify-between mb-3">
                      <span className="text-xs font-medium bg-brand-100 text-brand-700 px-2 py-1 rounded-full">
                        {r.analysis_type}
                      </span>
                      <span className="text-xs text-gray-400">
                        {r.created_at?.slice(0, 16)}
                      </span>
                    </div>

                    {r.classification && (
                      <div className="space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-sm text-gray-600">Prediction</span>
                          <span
                            className={`font-bold capitalize ${
                              r.classification.prediction === "malignant"
                                ? "text-red-600"
                                : "text-green-600"
                            }`}
                          >
                            {r.classification.prediction}
                          </span>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-sm text-gray-600">Confidence</span>
                          <span className="font-medium">
                            {(r.classification.confidence * 100).toFixed(1)}%
                          </span>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-sm text-gray-600">Model</span>
                          <span className="text-sm text-gray-500">
                            {r.classification.model_used}
                          </span>
                        </div>
                      </div>
                    )}
                  </div>
                ))
              )}

              {/* Generate Report Button */}
              <button
                className="btn-brand w-full"
                onClick={handleGenerateReport}
                disabled={generatingReport || !results.length}
              >
                {generatingReport ? (
                  <>
                    <Loader2 className="animate-spin" size={16} />
                    Generating Report...
                  </>
                ) : (
                  <>
                    <FileText size={16} />
                    Generate Comprehensive Report
                  </>
                )}
              </button>

              {/* Report */}
              {report && (
                <div className="card">
                  <h3 className="font-bold mb-3">AI Medical Report</h3>
                  <div className="prose prose-sm max-w-none whitespace-pre-wrap text-sm text-gray-700 leading-relaxed max-h-96 overflow-y-auto">
                    {report}
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="card text-center text-gray-400 py-20">
              <FileText className="mx-auto mb-3" size={40} />
              <p>Select a patient case to view results</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
