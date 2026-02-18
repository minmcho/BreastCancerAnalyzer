import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { Upload, Loader2, CheckCircle, AlertCircle, Microscope } from "lucide-react";
import { classifyImage, createPatient, generateReport } from "../services/api";

type AnalysisState = "idle" | "uploading" | "analyzing" | "done" | "error";

interface Result {
  classification: any;
  segmentation: any;
  report: string | null;
}

export default function AnalyzePage() {
  const [state, setState] = useState<AnalysisState>("idle");
  const [preview, setPreview] = useState<string | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState("");
  const [patientId, setPatientId] = useState("");
  const [includeSegmentation, setIncludeSegmentation] = useState(true);

  const onDrop = useCallback((files: File[]) => {
    const file = files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => setPreview(reader.result as string);
    reader.readAsDataURL(file);
  }, []);

  const { getRootProps, getInputProps, isDragActive, acceptedFiles } =
    useDropzone({
      onDrop,
      accept: { "image/*": [".png", ".jpg", ".jpeg", ".tiff", ".tif"] },
      maxFiles: 1,
      maxSize: 100 * 1024 * 1024,
    });

  const handleAnalyze = async () => {
    const file = acceptedFiles[0];
    if (!file) return;

    setState("uploading");
    setError("");
    setResult(null);

    try {
      // Create patient case
      const pid = patientId || `P-${Date.now()}`;
      const caseRes = await createPatient({ patient_id: pid });
      const caseId = caseRes.data.id;

      setState("analyzing");

      // Classification + optional segmentation
      const formData = new FormData();
      formData.append("image", file);
      formData.append("case_id", String(caseId));
      formData.append("model_preference", "ensemble");
      formData.append("include_segmentation", String(includeSegmentation));

      const clsRes = await classifyImage(formData);
      const data = clsRes.data;

      // Generate report
      let report: string | null = null;
      try {
        const reportRes = await generateReport({
          case_id: caseId,
          report_type: "comprehensive",
          model: "llama",
        });
        report = reportRes.data.report;
      } catch {
        // Report generation optional
      }

      setResult({
        classification: data.classification,
        segmentation: data.segmentation,
        report,
      });
      setState("done");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Analysis failed");
      setState("error");
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      <h1 className="section-title mb-2">Image Analysis</h1>
      <p className="text-gray-500 mb-8">
        Upload a breast histopathology image for AI-powered classification and segmentation.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* Upload Panel */}
        <div>
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-colors ${
              isDragActive
                ? "border-brand-400 bg-brand-50"
                : "border-gray-200 hover:border-brand-300"
            }`}
          >
            <input {...getInputProps()} />
            {preview ? (
              <img
                src={preview}
                alt="Preview"
                className="max-h-64 mx-auto rounded-xl object-contain"
              />
            ) : (
              <div className="py-8">
                <Upload className="mx-auto text-gray-400 mb-3" size={40} />
                <p className="text-sm text-gray-500">
                  Drag & drop a histopathology image or click to browse
                </p>
                <p className="text-xs text-gray-400 mt-1">
                  PNG, JPG, TIFF up to 100MB
                </p>
              </div>
            )}
          </div>

          <div className="mt-4 space-y-3">
            <div>
              <label className="block text-sm font-medium mb-1">
                Patient ID (optional)
              </label>
              <input
                className="input"
                value={patientId}
                onChange={(e) => setPatientId(e.target.value)}
                placeholder="e.g., P-12345"
              />
            </div>

            <label className="flex items-center gap-2 text-sm cursor-pointer">
              <input
                type="checkbox"
                checked={includeSegmentation}
                onChange={(e) => setIncludeSegmentation(e.target.checked)}
                className="rounded"
              />
              Include tumor segmentation (SAM2)
            </label>

            <button
              className="btn-brand w-full"
              onClick={handleAnalyze}
              disabled={!acceptedFiles.length || state === "analyzing" || state === "uploading"}
            >
              {state === "uploading" && <Loader2 className="animate-spin" size={16} />}
              {state === "analyzing" && <Loader2 className="animate-spin" size={16} />}
              {state === "idle" || state === "done" || state === "error"
                ? "Analyze Image"
                : state === "uploading"
                  ? "Uploading..."
                  : "Analyzing..."}
            </button>
          </div>
        </div>

        {/* Results Panel */}
        <div>
          {state === "error" && (
            <div className="card border-red-200 bg-red-50">
              <div className="flex items-center gap-2 text-red-700 mb-2">
                <AlertCircle size={20} />
                <span className="font-semibold">Analysis Error</span>
              </div>
              <p className="text-sm text-red-600">{error}</p>
            </div>
          )}

          {result && (
            <div className="space-y-4">
              {/* Classification */}
              {result.classification && (
                <div className="card">
                  <div className="flex items-center gap-2 mb-3">
                    <CheckCircle className="text-green-500" size={20} />
                    <h3 className="font-bold">Classification Result</h3>
                  </div>

                  <div
                    className={`text-center py-4 rounded-xl mb-3 ${
                      result.classification.prediction === "malignant"
                        ? "bg-red-50"
                        : "bg-green-50"
                    }`}
                  >
                    <p
                      className={`text-2xl font-bold capitalize ${
                        result.classification.prediction === "malignant"
                          ? "text-red-600"
                          : "text-green-600"
                      }`}
                    >
                      {result.classification.prediction}
                    </p>
                    <p className="text-sm text-gray-500 mt-1">
                      Confidence: {(result.classification.confidence * 100).toFixed(1)}%
                    </p>
                  </div>

                  <div className="text-xs text-gray-500">
                    <p>Model: {result.classification.model_used}</p>
                    <p>
                      Processing: {result.classification.processing_time_ms?.toFixed(0)} ms
                    </p>
                  </div>
                </div>
              )}

              {/* Segmentation */}
              {result.segmentation && (
                <div className="card">
                  <h3 className="font-bold mb-3">Tumor Segmentation</h3>
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div className="bg-gray-50 rounded-lg p-3">
                      <p className="text-gray-500 text-xs">Tumor Area</p>
                      <p className="font-bold">
                        {result.segmentation.tumor_area_px?.toFixed(0)} px
                      </p>
                    </div>
                    <div className="bg-gray-50 rounded-lg p-3">
                      <p className="text-gray-500 text-xs">Model</p>
                      <p className="font-bold">{result.segmentation.model_used}</p>
                    </div>
                  </div>
                </div>
              )}

              {/* Report */}
              {result.report && (
                <div className="card">
                  <h3 className="font-bold mb-3">AI Medical Report</h3>
                  <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap text-xs leading-relaxed max-h-64 overflow-y-auto">
                    {result.report}
                  </div>
                </div>
              )}
            </div>
          )}

          {state === "idle" && !result && (
            <div className="card text-center text-gray-400 py-16">
              <Microscope className="mx-auto mb-3" size={40} />
              <p>Upload an image and click Analyze to see results</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
