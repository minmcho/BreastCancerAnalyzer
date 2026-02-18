interface SegmentationResultProps {
  tumorAreaPx: number;
  modelUsed: string;
  overlayUrl?: string;
}

export default function SegmentationResult({
  tumorAreaPx,
  modelUsed,
  overlayUrl,
}: SegmentationResultProps) {
  return (
    <div className="card">
      <h3 className="font-bold mb-3">Tumor Segmentation</h3>

      {overlayUrl && (
        <img
          src={overlayUrl}
          alt="Segmentation overlay"
          className="w-full rounded-xl mb-3 border"
        />
      )}

      <div className="grid grid-cols-2 gap-3 text-sm">
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-gray-500 text-xs">Tumor Area</p>
          <p className="font-bold">{tumorAreaPx.toFixed(0)} px</p>
        </div>
        <div className="bg-gray-50 rounded-lg p-3">
          <p className="text-gray-500 text-xs">Model</p>
          <p className="font-bold">{modelUsed}</p>
        </div>
      </div>
    </div>
  );
}
