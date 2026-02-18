import { ChevronRight } from "lucide-react";

interface Patient {
  id: number;
  patient_id: string;
  created_at?: string;
}

interface PatientListProps {
  patients: Patient[];
  selectedId: number | null;
  onSelect: (id: number) => void;
}

export default function PatientList({ patients, selectedId, onSelect }: PatientListProps) {
  if (patients.length === 0) {
    return (
      <p className="text-sm text-gray-400 text-center py-8">No patient cases yet</p>
    );
  }

  return (
    <div className="space-y-1 max-h-[600px] overflow-y-auto">
      {patients.map((p) => (
        <button
          key={p.id}
          onClick={() => onSelect(p.id)}
          className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-sm text-left transition-colors ${
            selectedId === p.id
              ? "bg-brand-50 text-brand-700"
              : "hover:bg-gray-50"
          }`}
        >
          <div>
            <p className="font-medium">{p.patient_id}</p>
            <p className="text-xs text-gray-400">{p.created_at?.slice(0, 10)}</p>
          </div>
          <ChevronRight size={16} className="text-gray-300" />
        </button>
      ))}
    </div>
  );
}
