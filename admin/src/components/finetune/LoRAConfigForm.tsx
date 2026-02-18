interface LoRAConfig {
  lora_rank: number;
  lora_alpha: number;
  max_seq_length: number;
  gradient_accumulation_steps: number;
}

interface LoRAConfigFormProps {
  config: LoRAConfig;
  onChange: (key: string, value: number) => void;
}

export default function LoRAConfigForm({ config, onChange }: LoRAConfigFormProps) {
  return (
    <div>
      <h3 className="font-medium text-gray-700 mb-3">LoRA Configuration</h3>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div>
          <label className="label">LoRA Rank (r)</label>
          <input
            type="number"
            className="input"
            value={config.lora_rank}
            onChange={(e) => onChange("lora_rank", parseInt(e.target.value))}
            min={1}
            max={256}
          />
        </div>
        <div>
          <label className="label">LoRA Alpha</label>
          <input
            type="number"
            className="input"
            value={config.lora_alpha}
            onChange={(e) => onChange("lora_alpha", parseInt(e.target.value))}
            min={1}
          />
        </div>
        <div>
          <label className="label">Max Seq Length</label>
          <input
            type="number"
            className="input"
            value={config.max_seq_length}
            onChange={(e) => onChange("max_seq_length", parseInt(e.target.value))}
            min={128}
            max={8192}
          />
        </div>
        <div>
          <label className="label">Grad Accum Steps</label>
          <input
            type="number"
            className="input"
            value={config.gradient_accumulation_steps}
            onChange={(e) =>
              onChange("gradient_accumulation_steps", parseInt(e.target.value))
            }
            min={1}
          />
        </div>
      </div>
    </div>
  );
}
