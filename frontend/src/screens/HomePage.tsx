import { Link } from "react-router-dom";
import { Microscope, Activity, Shield, Brain } from "lucide-react";

export default function HomePage() {
  return (
    <div>
      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-to-br from-brand-50 via-white to-pink-50">
        <div className="max-w-6xl mx-auto px-4 py-24 md:py-32 text-center">
          <div className="inline-flex items-center gap-2 bg-brand-100 text-brand-700 text-sm font-medium px-4 py-1.5 rounded-full mb-6">
            <Brain size={16} />
            AI-Powered Medical Imaging
          </div>
          <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6 leading-tight">
            Breast Cancer
            <br />
            <span className="text-brand-600">Classification & Survival</span>
            <br />
            Analyzer
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto mb-8">
            Advanced AI platform combining LLaMA, Qwen, and SAM models for
            histopathology image classification, tumor segmentation, and
            personalized survival prediction.
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link to="/analyze" className="btn-brand">
              Start Analysis
            </Link>
            <Link to="/survival" className="btn-outline">
              Survival Prediction
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-4 py-20">
        <h2 className="section-title text-center mb-12">Core Capabilities</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <FeatureCard
            icon={<Microscope className="text-brand-600" size={32} />}
            title="Image Classification"
            description="Upload histopathology images for AI-powered benign/malignant classification using ensemble models (ViT + Qwen2.5-VL)."
          />
          <FeatureCard
            icon={<Shield className="text-purple-600" size={32} />}
            title="Tumor Segmentation"
            description="Automatic tumor region segmentation using SAM2 (Segment Anything Model) with morphological feature extraction."
          />
          <FeatureCard
            icon={<Activity className="text-emerald-600" size={32} />}
            title="Survival Analysis"
            description="Personalized survival prediction based on clinical features, imaging biomarkers, and Cox proportional hazards modeling."
          />
        </div>
      </section>

      {/* AI Models */}
      <section className="bg-gray-50 py-20">
        <div className="max-w-6xl mx-auto px-4">
          <h2 className="section-title text-center mb-12">AI Models</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <ModelCard name="LLaMA 3.2" role="Medical Report Generation" description="Fine-tuned for generating structured pathology reports from analysis results." />
            <ModelCard name="Qwen 2.5-VL" role="Visual Classification" description="Multimodal vision-language model for histopathology image understanding." />
            <ModelCard name="SAM 2" role="Tumor Segmentation" description="Segment Anything Model for precise tumor region delineation." />
            <ModelCard name="ViT-B/16" role="Image Classification" description="Vision Transformer fine-tuned for breast cancer classification." />
          </div>
        </div>
      </section>

      {/* Disclaimer */}
      <section className="max-w-4xl mx-auto px-4 py-16 text-center">
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-8">
          <h3 className="font-bold text-amber-800 mb-2">Medical Disclaimer</h3>
          <p className="text-sm text-amber-700">
            This application is intended for research and educational purposes only.
            All AI-generated analyses, classifications, and survival predictions
            must be reviewed and confirmed by qualified healthcare professionals
            before any clinical decision-making.
          </p>
        </div>
      </section>
    </div>
  );
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="mb-4">{icon}</div>
      <h3 className="text-lg font-bold mb-2">{title}</h3>
      <p className="text-sm text-gray-600 leading-relaxed">{description}</p>
    </div>
  );
}

function ModelCard({
  name,
  role,
  description,
}: {
  name: string;
  role: string;
  description: string;
}) {
  return (
    <div className="card text-center hover:shadow-md transition-shadow">
      <div className="w-12 h-12 bg-brand-100 rounded-xl flex items-center justify-center mx-auto mb-3">
        <Brain className="text-brand-600" size={24} />
      </div>
      <h3 className="font-bold mb-1">{name}</h3>
      <p className="text-xs text-brand-600 font-medium mb-2">{role}</p>
      <p className="text-xs text-gray-500">{description}</p>
    </div>
  );
}
