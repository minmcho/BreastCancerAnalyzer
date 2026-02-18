import { AlertCircle } from "lucide-react";

interface ErrorAlertProps {
  title?: string;
  message: string;
}

export default function ErrorAlert({ title = "Error", message }: ErrorAlertProps) {
  return (
    <div className="card border-red-200 bg-red-50">
      <div className="flex items-center gap-2 text-red-700 mb-2">
        <AlertCircle size={20} />
        <span className="font-semibold">{title}</span>
      </div>
      <p className="text-sm text-red-600">{message}</p>
    </div>
  );
}
