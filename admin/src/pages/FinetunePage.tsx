import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { startFinetune } from "../services/api";

export default function FinetunePage() {
  const [form, setForm] = useState({
    base_model: "llama",
    dataset_name: "",
    epochs: 3,
    batch_size: 4,
    learning_rate: 2e-5,
    warmup_steps: 100,
    max_seq_length: 2048,
    lora_rank: 16,
    lora_alpha: 32,
    gradient_accumulation_steps: 4,
    fp16: true,
    use_peft: true,
  });

  const finetuneMut = useMutation({
    mutationFn: () =>
      startFinetune({
        base_model: form.base_model,
        dataset_name: form.dataset_name,
        training_config: {
          epochs: form.epochs,
          batch_size: form.batch_size,
          learning_rate: form.learning_rate,
          warmup_steps: form.warmup_steps,
          max_seq_length: form.max_seq_length,
          lora_rank: form.lora_rank,
          lora_alpha: form.lora_alpha,
          gradient_accumulation_steps: form.gradient_accumulation_steps,
          fp16: form.fp16,
          use_peft: form.use_peft,
        },
      }),
  });

  const update = (key: string, value: any) => setForm({ ...form, [key]: value });

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Model Fine-Tuning</h1>

      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Configure LoRA Fine-Tuning</h2>
        <p className="text-sm text-gray-500 mb-6">
          Fine-tune LLaMA or Qwen models on breast cancer-specific datasets using
          Parameter-Efficient Fine-Tuning (PEFT) with LoRA adapters.
        </p>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            finetuneMut.mutate();
          }}
          className="space-y-6"
        >
          {/* Model & Dataset */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="label">Base Model</label>
              <select
                className="input"
                value={form.base_model}
                onChange={(e) => update("base_model", e.target.value)}
              >
                <option value="llama">LLaMA 3.2 (8B)</option>
                <option value="qwen">Qwen 2.5 (7B)</option>
              </select>
            </div>
            <div>
              <label className="label">Dataset</label>
              <input
                className="input"
                value={form.dataset_name}
                onChange={(e) => update("dataset_name", e.target.value)}
                placeholder="path/to/dataset or HuggingFace ID"
                required
              />
            </div>
          </div>

          {/* Training Params */}
          <div>
            <h3 className="font-medium text-gray-700 mb-3">Training Parameters</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <label className="label">Epochs</label>
                <input
                  type="number"
                  className="input"
                  value={form.epochs}
                  onChange={(e) => update("epochs", parseInt(e.target.value))}
                  min={1}
                  max={100}
                />
              </div>
              <div>
                <label className="label">Batch Size</label>
                <input
                  type="number"
                  className="input"
                  value={form.batch_size}
                  onChange={(e) => update("batch_size", parseInt(e.target.value))}
                  min={1}
                  max={128}
                />
              </div>
              <div>
                <label className="label">Learning Rate</label>
                <input
                  type="number"
                  className="input"
                  value={form.learning_rate}
                  onChange={(e) => update("learning_rate", parseFloat(e.target.value))}
                  step={0.00001}
                />
              </div>
              <div>
                <label className="label">Warmup Steps</label>
                <input
                  type="number"
                  className="input"
                  value={form.warmup_steps}
                  onChange={(e) => update("warmup_steps", parseInt(e.target.value))}
                  min={0}
                />
              </div>
            </div>
          </div>

          {/* LoRA Params */}
          <div>
            <h3 className="font-medium text-gray-700 mb-3">LoRA Configuration</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <label className="label">LoRA Rank (r)</label>
                <input
                  type="number"
                  className="input"
                  value={form.lora_rank}
                  onChange={(e) => update("lora_rank", parseInt(e.target.value))}
                  min={1}
                  max={256}
                />
              </div>
              <div>
                <label className="label">LoRA Alpha</label>
                <input
                  type="number"
                  className="input"
                  value={form.lora_alpha}
                  onChange={(e) => update("lora_alpha", parseInt(e.target.value))}
                  min={1}
                />
              </div>
              <div>
                <label className="label">Max Seq Length</label>
                <input
                  type="number"
                  className="input"
                  value={form.max_seq_length}
                  onChange={(e) => update("max_seq_length", parseInt(e.target.value))}
                  min={128}
                  max={8192}
                />
              </div>
              <div>
                <label className="label">Grad Accum Steps</label>
                <input
                  type="number"
                  className="input"
                  value={form.gradient_accumulation_steps}
                  onChange={(e) =>
                    update("gradient_accumulation_steps", parseInt(e.target.value))
                  }
                  min={1}
                />
              </div>
            </div>
          </div>

          {/* Toggles */}
          <div className="flex items-center gap-6">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={form.fp16}
                onChange={(e) => update("fp16", e.target.checked)}
                className="rounded"
              />
              <span className="text-sm">FP16 Mixed Precision</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={form.use_peft}
                onChange={(e) => update("use_peft", e.target.checked)}
                className="rounded"
              />
              <span className="text-sm">Use PEFT/LoRA</span>
            </label>
          </div>

          {/* Result */}
          {finetuneMut.isSuccess && (
            <div className="bg-green-50 text-green-700 px-4 py-3 rounded-lg">
              Fine-tuning job started: {finetuneMut.data?.data?.message}
              <br />
              Job ID: {finetuneMut.data?.data?.job_id}
            </div>
          )}
          {finetuneMut.isError && (
            <div className="bg-red-50 text-red-700 px-4 py-3 rounded-lg">
              Error: {(finetuneMut.error as any)?.response?.data?.detail || "Failed to start"}
            </div>
          )}

          <button type="submit" className="btn-primary" disabled={finetuneMut.isPending}>
            {finetuneMut.isPending ? "Starting Fine-Tuning..." : "Start Fine-Tuning"}
          </button>
        </form>
      </div>
    </div>
  );
}
