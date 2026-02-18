import type { LucideIcon } from "lucide-react";

interface EmptyStateProps {
  icon: LucideIcon;
  message: string;
}

export default function EmptyState({ icon: Icon, message }: EmptyStateProps) {
  return (
    <div className="card text-center text-gray-400 py-16">
      <Icon className="mx-auto mb-3" size={40} />
      <p>{message}</p>
    </div>
  );
}
