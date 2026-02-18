import { Loader2 } from "lucide-react";

interface LoadingSpinnerProps {
  message?: string;
  size?: number;
}

export default function LoadingSpinner({ message = "Loading...", size = 24 }: LoadingSpinnerProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-gray-400">
      <Loader2 className="animate-spin mb-2" size={size} />
      <p className="text-sm">{message}</p>
    </div>
  );
}
