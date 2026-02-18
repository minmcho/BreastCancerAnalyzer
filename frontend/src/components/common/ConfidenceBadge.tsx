interface ConfidenceBadgeProps {
  prediction: string;
  confidence: number;
}

export default function ConfidenceBadge({ prediction, confidence }: ConfidenceBadgeProps) {
  const isMalignant = prediction === "malignant";
  return (
    <div
      className={`text-center py-4 rounded-xl ${
        isMalignant ? "bg-red-50" : "bg-green-50"
      }`}
    >
      <p
        className={`text-2xl font-bold capitalize ${
          isMalignant ? "text-red-600" : "text-green-600"
        }`}
      >
        {prediction}
      </p>
      <p className="text-sm text-gray-500 mt-1">
        Confidence: {(confidence * 100).toFixed(1)}%
      </p>
    </div>
  );
}
