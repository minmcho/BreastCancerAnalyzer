"""LLM service for generating medical reports using LLaMA and Qwen.

Provides structured medical report generation from classification,
segmentation, and survival analysis results.
"""

import json

from loguru import logger

from backend.app.core.config import settings


class LLMService:
    """Medical report generation using LLaMA (via llama.cpp) and Qwen."""

    def __init__(self):
        self.llama_model = None
        self.qwen_model = None
        self.qwen_tokenizer = None

    async def load_llama(self):
        """Load LLaMA model via llama-cpp-python for efficient CPU/GPU inference."""
        try:
            from llama_cpp import Llama

            model_path = settings.LLAMA_MODEL_PATH
            logger.info(f"Loading LLaMA model from {model_path}")

            import os
            if not os.path.exists(model_path):
                logger.warning(
                    f"LLaMA model not found at {model_path}. "
                    "Download a medical LLaMA GGUF model to enable LLaMA reports."
                )
                return

            self.llama_model = Llama(
                model_path=model_path,
                n_ctx=4096,
                n_gpu_layers=-1,  # Use all GPU layers if available
                n_threads=4,
                verbose=False,
            )
            logger.info("LLaMA model loaded successfully")

        except ImportError:
            logger.warning("llama-cpp-python not installed. LLaMA reports unavailable.")
        except Exception as e:
            logger.warning(f"Failed to load LLaMA: {e}")

    async def load_qwen(self):
        """Load Qwen2.5 text model for report generation."""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            import torch

            model_id = "Qwen/Qwen2.5-7B-Instruct"
            logger.info(f"Loading Qwen text model: {model_id}")

            self.qwen_tokenizer = AutoTokenizer.from_pretrained(
                model_id, trust_remote_code=True, token=settings.HF_TOKEN or None
            )
            self.qwen_model = AutoModelForCausalLM.from_pretrained(
                model_id,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None,
                trust_remote_code=True,
                token=settings.HF_TOKEN or None,
            )
            logger.info("Qwen text model loaded successfully")

        except Exception as e:
            logger.warning(f"Failed to load Qwen text model: {e}")

    async def generate_report(
        self,
        classification_result: dict | None = None,
        segmentation_result: dict | None = None,
        survival_result: dict | None = None,
        patient_info: dict | None = None,
        report_type: str = "comprehensive",
        model: str = "llama",
    ) -> dict:
        """Generate a structured medical report from analysis results.

        Args:
            classification_result: Output from the classifier.
            segmentation_result: Output from the segmenter.
            survival_result: Output from the survival analyzer.
            patient_info: Patient demographic/clinical data.
            report_type: 'comprehensive', 'summary', or 'clinical'.
            model: 'llama' or 'qwen'.
        """
        prompt = self._build_prompt(
            classification_result,
            segmentation_result,
            survival_result,
            patient_info,
            report_type,
        )

        if model == "llama" and self.llama_model is not None:
            return await self._generate_llama(prompt)
        elif model == "qwen" and self.qwen_model is not None:
            return await self._generate_qwen(prompt)
        else:
            # Fallback: structured template report
            return self._generate_template_report(
                classification_result,
                segmentation_result,
                survival_result,
                patient_info,
            )

    def _build_prompt(
        self,
        classification: dict | None,
        segmentation: dict | None,
        survival: dict | None,
        patient: dict | None,
        report_type: str,
    ) -> str:
        """Build the LLM prompt from analysis results."""
        sections = []

        sections.append(
            "You are a board-certified pathologist and oncologist AI assistant. "
            "Generate a professional medical report based on the following breast cancer "
            "analysis results. Use standard medical terminology and format the report "
            "with clear sections."
        )

        if patient:
            sections.append(f"\n## Patient Information\n{json.dumps(patient, indent=2)}")

        if classification:
            sections.append(
                f"\n## Classification Results\n"
                f"- Prediction: {classification.get('prediction', 'N/A')}\n"
                f"- Confidence: {classification.get('confidence', 0):.1%}\n"
                f"- Model: {classification.get('model_used', 'N/A')}\n"
                f"- Class probabilities: {json.dumps(classification.get('class_probabilities', {}))}"
            )

        if segmentation:
            sections.append(
                f"\n## Segmentation Results\n"
                f"- Tumor area: {segmentation.get('tumor_area_px', 0):.0f} px\n"
                f"- Circularity: {segmentation.get('circularity', 0):.3f}\n"
                f"- Solidity: {segmentation.get('solidity', 0):.3f}\n"
                f"- Aspect ratio: {segmentation.get('aspect_ratio', 0):.2f}\n"
                f"- Number of regions: {segmentation.get('num_regions', 0)}"
            )

        if survival:
            sections.append(
                f"\n## Survival Analysis\n"
                f"- Median survival: {survival.get('survival_months_median', 0):.1f} months\n"
                f"- 1-year survival: {survival.get('survival_probability_1yr', 0):.1%}\n"
                f"- 3-year survival: {survival.get('survival_probability_3yr', 0):.1%}\n"
                f"- 5-year survival: {survival.get('survival_probability_5yr', 0):.1%}\n"
                f"- Risk group: {survival.get('risk_group', 'N/A')}"
            )

        format_instructions = {
            "comprehensive": (
                "\n\nGenerate a COMPREHENSIVE medical report with sections: "
                "Clinical Summary, Histopathological Findings, Imaging Analysis, "
                "Survival Prognosis, Risk Assessment, and Recommendations."
            ),
            "summary": (
                "\n\nGenerate a BRIEF summary report (2-3 paragraphs) covering "
                "the key findings and clinical significance."
            ),
            "clinical": (
                "\n\nGenerate a CLINICAL report suitable for inclusion in a "
                "patient medical record, following standard pathology report format."
            ),
        }

        sections.append(format_instructions.get(report_type, format_instructions["comprehensive"]))
        sections.append(
            "\n\nIMPORTANT: This is an AI-assisted analysis. All findings must be "
            "confirmed by a qualified healthcare professional before clinical use."
        )

        return "\n".join(sections)

    async def _generate_llama(self, prompt: str) -> dict:
        """Generate report using LLaMA via llama.cpp."""
        response = self.llama_model(
            prompt,
            max_tokens=2048,
            temperature=0.3,
            top_p=0.9,
            stop=["</report>", "---END---"],
        )

        text = response["choices"][0]["text"].strip()
        tokens = response["usage"]["total_tokens"]

        return {
            "report": text,
            "model_used": "llama-3.2-medical",
            "tokens_used": tokens,
        }

    async def _generate_qwen(self, prompt: str) -> dict:
        """Generate report using Qwen2.5."""
        import torch

        messages = [
            {"role": "system", "content": "You are an expert oncology AI assistant."},
            {"role": "user", "content": prompt},
        ]

        text = self.qwen_tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.qwen_tokenizer(text, return_tensors="pt").to(self.qwen_model.device)

        with torch.no_grad():
            outputs = self.qwen_model.generate(
                **inputs,
                max_new_tokens=2048,
                temperature=0.3,
                top_p=0.9,
                do_sample=True,
            )

        new_tokens = outputs[0][inputs.input_ids.shape[1]:]
        report = self.qwen_tokenizer.decode(new_tokens, skip_special_tokens=True)

        return {
            "report": report.strip(),
            "model_used": "qwen2.5-7b",
            "tokens_used": len(new_tokens),
        }

    def _generate_template_report(
        self,
        classification: dict | None,
        segmentation: dict | None,
        survival: dict | None,
        patient: dict | None,
    ) -> dict:
        """Generate a structured template report when LLMs are unavailable."""
        parts = ["# Breast Cancer Analysis Report\n"]
        parts.append("*AI-Assisted Analysis — Must be reviewed by qualified healthcare professional*\n")

        if patient:
            parts.append("## Patient Information")
            if patient.get("age"):
                parts.append(f"- Age: {patient['age']}")
            if patient.get("gender"):
                parts.append(f"- Gender: {patient['gender']}")
            if patient.get("clinical_notes"):
                parts.append(f"- Clinical Notes: {patient['clinical_notes']}")
            parts.append("")

        if classification:
            pred = classification.get("prediction", "N/A")
            conf = classification.get("confidence", 0)
            parts.append("## Histopathological Classification")
            parts.append(f"- **Diagnosis**: {pred.upper()}")
            parts.append(f"- **Confidence**: {conf:.1%}")
            parts.append(f"- **Analysis Model**: {classification.get('model_used', 'N/A')}")
            probs = classification.get("class_probabilities", {})
            if probs:
                parts.append("- **Class Probabilities**:")
                for cls, prob in probs.items():
                    parts.append(f"  - {cls}: {prob:.1%}")
            parts.append("")

        if segmentation:
            parts.append("## Tumor Morphology (Image Segmentation)")
            parts.append(f"- Tumor Area: {segmentation.get('tumor_area_px', 0):.0f} px²")
            parts.append(f"- Circularity Index: {segmentation.get('circularity', 0):.3f}")
            parts.append(f"- Solidity: {segmentation.get('solidity', 0):.3f}")
            parts.append(f"- Aspect Ratio: {segmentation.get('aspect_ratio', 0):.2f}")
            parts.append(f"- Detected Regions: {segmentation.get('num_regions', 0)}")
            parts.append("")

        if survival:
            parts.append("## Survival Prognosis")
            parts.append(
                f"- Median Estimated Survival: "
                f"{survival.get('survival_months_median', 0):.1f} months"
            )
            parts.append(
                f"- 1-Year Survival Probability: "
                f"{survival.get('survival_probability_1yr', 0):.1%}"
            )
            parts.append(
                f"- 3-Year Survival Probability: "
                f"{survival.get('survival_probability_3yr', 0):.1%}"
            )
            parts.append(
                f"- 5-Year Survival Probability: "
                f"{survival.get('survival_probability_5yr', 0):.1%}"
            )
            parts.append(f"- Risk Group: **{survival.get('risk_group', 'N/A').upper()}**")

            factors = survival.get("factors_analysis", {})
            if factors:
                parts.append("\n### Contributing Factors")
                for factor, desc in factors.items():
                    parts.append(f"- **{factor.replace('_', ' ').title()}**: {desc}")
            parts.append("")

        parts.append("## Disclaimer")
        parts.append(
            "This report was generated by an AI system and is intended for "
            "informational purposes only. It does not constitute a medical diagnosis. "
            "All findings should be reviewed and confirmed by a qualified pathologist "
            "and oncology team before any clinical decision-making."
        )

        return {
            "report": "\n".join(parts),
            "model_used": "template",
            "tokens_used": 0,
        }


# Singleton instance
llm_service = LLMService()
