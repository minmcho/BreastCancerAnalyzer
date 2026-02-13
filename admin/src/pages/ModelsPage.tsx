import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getModels, registerModel, activateModel } from "../services/api";

export default function ModelsPage() {
  const queryClient = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    model_name: "",
    model_type: "classifier",
    version: "1.0.0",
    file_path: "",
    description: "",
  });

  const { data: models = [], isLoading } = useQuery({
    queryKey: ["models"],
    queryFn: () => getModels().then((r) => r.data),
  });

  const registerMut = useMutation({
    mutationFn: registerModel,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["models"] });
      setShowForm(false);
      setForm({ model_name: "", model_type: "classifier", version: "1.0.0", file_path: "", description: "" });
    },
  });

  const activateMut = useMutation({
    mutationFn: (id: number) => activateModel(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["models"] }),
  });

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Model Registry</h1>
        <button className="btn-primary" onClick={() => setShowForm(!showForm)}>
          {showForm ? "Cancel" : "Register Model"}
        </button>
      </div>

      {showForm && (
        <div className="card mb-6">
          <h2 className="text-lg font-semibold mb-4">Register New Model</h2>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              registerMut.mutate(form);
            }}
            className="grid grid-cols-1 md:grid-cols-2 gap-4"
          >
            <div>
              <label className="label">Model Name</label>
              <input
                className="input"
                value={form.model_name}
                onChange={(e) => setForm({ ...form, model_name: e.target.value })}
                required
                placeholder="breast_cancer_vit_v2"
              />
            </div>
            <div>
              <label className="label">Type</label>
              <select
                className="input"
                value={form.model_type}
                onChange={(e) => setForm({ ...form, model_type: e.target.value })}
              >
                <option value="classifier">Classifier</option>
                <option value="segmenter">Segmenter</option>
                <option value="llm">LLM</option>
                <option value="survival">Survival</option>
              </select>
            </div>
            <div>
              <label className="label">Version</label>
              <input
                className="input"
                value={form.version}
                onChange={(e) => setForm({ ...form, version: e.target.value })}
                required
              />
            </div>
            <div>
              <label className="label">File Path</label>
              <input
                className="input"
                value={form.file_path}
                onChange={(e) => setForm({ ...form, file_path: e.target.value })}
                required
                placeholder="models/weights/model.pt"
              />
            </div>
            <div className="md:col-span-2">
              <label className="label">Description</label>
              <textarea
                className="input"
                rows={2}
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </div>
            <div className="md:col-span-2">
              <button type="submit" className="btn-primary" disabled={registerMut.isPending}>
                {registerMut.isPending ? "Registering..." : "Register"}
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="card">
        {isLoading ? (
          <p className="text-gray-500 text-center py-8">Loading models...</p>
        ) : models.length === 0 ? (
          <p className="text-gray-400 text-center py-8">No models registered yet</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b">
                  <th className="pb-3 font-medium">Name</th>
                  <th className="pb-3 font-medium">Type</th>
                  <th className="pb-3 font-medium">Version</th>
                  <th className="pb-3 font-medium">Status</th>
                  <th className="pb-3 font-medium">Created</th>
                  <th className="pb-3 font-medium">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {models.map((m: any) => (
                  <tr key={m.id}>
                    <td className="py-3 font-medium">{m.model_name}</td>
                    <td className="py-3">
                      <span className="badge-blue">{m.model_type}</span>
                    </td>
                    <td className="py-3">{m.version}</td>
                    <td className="py-3">
                      {m.is_active ? (
                        <span className="badge-green">Active</span>
                      ) : (
                        <span className="badge-yellow">Inactive</span>
                      )}
                    </td>
                    <td className="py-3 text-gray-500">{m.created_at?.slice(0, 10)}</td>
                    <td className="py-3">
                      {!m.is_active && (
                        <button
                          className="text-primary-600 hover:text-primary-800 text-sm font-medium"
                          onClick={() => activateMut.mutate(m.id)}
                        >
                          Activate
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
