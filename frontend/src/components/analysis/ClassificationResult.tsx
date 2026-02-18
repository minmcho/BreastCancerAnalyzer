import { CheckCircle } from "lucide-react";
import ConfidenceBadge from "../common/ConfidenceBadge";

interface ClassificationResultProps {
  prediction: string;
  confidence: number;
  modelUsed: string;
  processingTimeMs?: number;
}

export default function ClassificationResult({
  prediction,
  confidence,
  modelUsed,
  processingTimeMs,
}: ClassificationResultProps) {
  return (
    <div className="card">
      <div className="flex items-center gap-2 mb-3">
        <CheckCircle className="text-green-500" size={20} />
        <h3 className="font-bold">Classification Result</h3>
      </div>

      <ConfidenceBadge prediction={prediction} confidence={confidence} />

      <div className="text-xs text-gray-500 mt-3">
        <p>Model: {modelUsed}</p>
        {processingTimeMs != null && <p>Processing: {processingTimeMs.toFixed(0)} ms</p>}
      </div>
    </div>
  );
}
