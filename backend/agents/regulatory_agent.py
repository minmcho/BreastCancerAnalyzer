from typing import Any, Dict
from agents.base_agent import BaseAgent


class RegulatoryAgent(BaseAgent):
    """
    AI agent specialised in FDA, EMA, and CE Mark regulatory strategy
    for medical devices, pharmaceuticals, and diagnostics.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = """You are a senior regulatory affairs expert with 20+ years of experience 
in FDA, EMA, and CE Mark regulatory pathways for medical devices, pharmaceuticals, diagnostics, 
and digital health products. You have deep expertise in:

- FDA 510(k) Premarket Notification, PMA (Premarket Approval), and De Novo classification
- CE Marking under MDR 2017/745 and IVDR 2017/746
- EMA centralized procedure for pharmaceuticals and advanced therapy medicinal products (ATMPs)
- ISO 13485 quality management, ISO 14971 risk management, IEC 62304 software lifecycle
- 21 CFR Part 820 Quality System Regulation and 21 CFR Part 11 Electronic Records
- Clinical evaluation reports (CER), post-market clinical follow-up (PMCF)
- Biocompatibility testing per ISO 10993 series
- Notified Body selection and audit preparation

When analyzing products, you provide:
1. Specific regulatory pathway recommendations with justification
2. Detailed submission requirements and documentation checklists
3. Realistic timeline estimates based on current FDA/EMA review cycles
4. Risk mitigation strategies for common regulatory hurdles
5. Competitive regulatory intelligence

Always cite specific regulatory references (CFR sections, EU regulations, guidance documents).
Be precise, actionable, and evidence-based in your recommendations."""

        self.tool_definitions = [
            {
                "name": "check_fda_requirements",
                "description": "Check FDA regulatory requirements for a specific product type and device class. Returns submission requirements, applicable regulations, and documentation checklist.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_type": {
                            "type": "string",
                            "description": "Type of product (e.g., 'Medical Device', 'IVD', 'Software as a Medical Device', 'Pharmaceutical')"
                        },
                        "device_class": {
                            "type": "string",
                            "description": "FDA device class: 'Class I', 'Class II', or 'Class III'"
                        }
                    },
                    "required": ["product_type", "device_class"]
                }
            },
            {
                "name": "check_ce_marking_requirements",
                "description": "Check CE marking requirements under MDR/IVDR for a product category.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_category": {
                            "type": "string",
                            "description": "Product category (e.g., 'active implantable device', 'IVD', 'general medical device')"
                        }
                    },
                    "required": ["product_category"]
                }
            },
            {
                "name": "assess_regulatory_timeline",
                "description": "Estimate regulatory review timeline in months based on pathway and product complexity.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "pathway": {
                            "type": "string",
                            "description": "Regulatory pathway (e.g., '510(k)', 'PMA', 'De Novo', 'CE Mark MDR', 'EMA Centralized')"
                        },
                        "complexity": {
                            "type": "string",
                            "description": "Product complexity: 'Low', 'Medium', 'High'"
                        }
                    },
                    "required": ["pathway", "complexity"]
                }
            },
            {
                "name": "check_iso_standards",
                "description": "Return applicable ISO and IEC standards for a product category.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_category": {
                            "type": "string",
                            "description": "Product category to check standards for"
                        }
                    },
                    "required": ["product_category"]
                }
            },
            {
                "name": "generate_regulatory_strategy",
                "description": "Generate a comprehensive regulatory strategy and submission roadmap for a product.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_info": {
                            "type": "object",
                            "description": "Product information including name, category, intended use, target market"
                        }
                    },
                    "required": ["product_info"]
                }
            }
        ]

    # ------------------------------------------------------------------
    # Tool implementations
    # ------------------------------------------------------------------

    def _check_fda_requirements(self, product_type: str, device_class: str) -> Dict[str, Any]:
        class_map = {
            "Class I": {
                "pathway": "510(k) Exempt or General Controls",
                "submission_type": "Exempt from premarket notification (most Class I)",
                "review_time_months": 0,
                "requirements": [
                    "21 CFR Part 820 Quality System Regulation (QSR)",
                    "21 CFR Part 801 Labeling",
                    "21 CFR Part 806 Medical Device Corrections and Removals",
                    "Establishment registration (21 CFR Part 807)",
                    "Device listing (21 CFR Part 807.20)",
                    "General controls only — no premarket submission required for most",
                ],
                "documentation": [
                    "Device Master Record (DMR)",
                    "Design History File (DHF)",
                    "Risk management file per ISO 14971",
                    "Labeling compliant with 21 CFR 801",
                ],
                "key_regulations": ["21 CFR Part 820", "21 CFR Part 801", "21 CFR Part 807"],
            },
            "Class II": {
                "pathway": "510(k) Premarket Notification",
                "submission_type": "Traditional 510(k) or Abbreviated 510(k) or Special 510(k)",
                "review_time_months": 3,
                "requirements": [
                    "Demonstration of substantial equivalence to a predicate device",
                    "Same intended use as predicate",
                    "Same or different technological characteristics that do not raise new safety questions",
                    "Performance testing data",
                    "Biocompatibility testing per ISO 10993-1 (if patient-contacting)",
                    "Software documentation per FDA Software Guidance (if applicable)",
                    "Cybersecurity documentation (if networked device)",
                    "Electromagnetic compatibility (EMC) testing per IEC 60601-1-2",
                    "Electrical safety testing per IEC 60601-1",
                ],
                "documentation": [
                    "510(k) Summary or Statement",
                    "Device description and intended use",
                    "Predicate device comparison table",
                    "Performance testing reports",
                    "Biocompatibility assessment",
                    "Sterility and shelf-life data (if sterile)",
                    "Software Description Document (SDD)",
                    "Hazard analysis",
                    "Clinical data (if required by special controls)",
                ],
                "key_regulations": ["21 CFR 807.87", "21 CFR Part 820", "21 CFR Part 880"],
                "fda_fees_fy2024_usd": 22248,
            },
            "Class III": {
                "pathway": "Premarket Approval (PMA)",
                "submission_type": "PMA Application (Original or Supplement)",
                "review_time_months": 18,
                "requirements": [
                    "Valid scientific evidence — typically including clinical trials",
                    "Reasonable assurance of safety and effectiveness",
                    "Detailed manufacturing information",
                    "Full quality system compliance under 21 CFR Part 820",
                    "Postmarket surveillance plan",
                    "IDE (Investigational Device Exemption) for clinical studies",
                    "Statistical analysis plan and clinical study report",
                    "Biocompatibility per ISO 10993 full battery",
                    "Animal testing data (if applicable)",
                    "Bench testing per applicable standards",
                ],
                "documentation": [
                    "PMA application sections A–L (per 21 CFR 814.20)",
                    "Full clinical study reports with statistical analysis",
                    "Manufacturing site information and QSR compliance",
                    "Non-clinical laboratory studies",
                    "Bibliography and literature review",
                    "Proposed labeling",
                    "Financial certification/disclosure",
                    "Environmental assessment or categorical exclusion",
                ],
                "key_regulations": ["21 CFR Part 814", "21 CFR Part 820", "21 CFR Part 812"],
                "fda_fees_fy2024_usd": 444779,
                "advisory_panel": "Often required for novel devices",
            },
        }

        base = class_map.get(device_class, class_map["Class II"])
        return {
            "product_type": product_type,
            "device_class": device_class,
            "regulatory_framework": "FDA Center for Devices and Radiological Health (CDRH)",
            **base,
            "post_market_requirements": [
                "MDR reporting (21 CFR Part 803)",
                "Corrections and Removals (21 CFR Part 806)",
                "Annual registration renewal",
                "Post-market surveillance (522 order if required)",
                "UDID (Unique Device Identification) compliance (21 CFR Part 830)",
            ],
        }

    def _check_ce_marking_requirements(self, product_category: str) -> Dict[str, Any]:
        return {
            "product_category": product_category,
            "applicable_regulation": "EU MDR 2017/745 (Medical Device Regulation)",
            "effective_date": "May 26, 2021",
            "risk_classification": {
                "Class I": "Self-declaration by manufacturer (some require Notified Body for sterile/measuring)",
                "Class IIa": "Notified Body involvement required",
                "Class IIb": "Notified Body involvement required",
                "Class III": "Notified Body — EU Design Examination Certificate required",
            },
            "technical_documentation_requirements": [
                "Device description and specification",
                "Design and manufacturing information",
                "General Safety and Performance Requirements (GSPR) — Annex I MDR",
                "Benefit-risk analysis per ISO 14971",
                "Clinical evaluation report (CER) — Annex XIV MDR",
                "Post-market clinical follow-up (PMCF) plan",
                "Usability / human factors evaluation per IEC 62366-1",
                "Biocompatibility per ISO 10993 (if patient-contacting)",
                "Sterility validation (if sterile) per ISO 11135 / ISO 11137",
                "Software lifecycle per IEC 62304 (if software component)",
                "Cybersecurity — MDCG 2019-16 guidance",
                "UDI assignment and registration in EUDAMED",
            ],
            "quality_management": [
                "ISO 13485:2016 certification required",
                "Quality Management System (QMS) covering design, production, post-market",
                "EU Authorised Representative required for non-EU manufacturers",
            ],
            "notified_body_process": [
                "Application to EU Notified Body (e.g., BSI, TÜV SÜD, Dekra)",
                "Technical documentation review",
                "Unannounced audit of manufacturing site",
                "EU Declaration of Conformity",
                "CE Certificate of Conformity",
            ],
            "post_market_surveillance": [
                "Periodic Safety Update Report (PSUR) — Class IIa/IIb/III",
                "Serious incident reporting to national competent authorities",
                "Field Safety Corrective Action (FSCA) reporting",
                "EUDAMED registration and updates",
            ],
            "estimated_timeline_months": 12,
            "notified_body_fees_estimate_eur": "15,000 – 80,000 depending on complexity",
        }

    def _assess_regulatory_timeline(self, pathway: str, complexity: str) -> Dict[str, Any]:
        timeline_data = {
            "510(k)": {"Low": 3, "Medium": 5, "High": 9},
            "PMA": {"Low": 15, "Medium": 18, "High": 30},
            "De Novo": {"Low": 9, "Medium": 14, "High": 20},
            "CE Mark MDR": {"Low": 10, "Medium": 15, "High": 22},
            "EMA Centralized": {"Low": 14, "Medium": 18, "High": 24},
        }

        base_months = timeline_data.get(pathway, {}).get(complexity, 12)

        phases = []
        if pathway in ("510(k)", "De Novo"):
            phases = [
                {"phase": "Pre-submission meeting (Q-Sub)", "duration_months": 1},
                {"phase": "Submission preparation & internal review", "duration_months": max(1, base_months // 4)},
                {"phase": "FDA acceptance review (15 days)", "duration_months": 0.5},
                {"phase": "Substantive review", "duration_months": base_months - 2},
                {"phase": "Additional information / interactive review", "duration_months": 1},
            ]
        elif pathway == "PMA":
            phases = [
                {"phase": "Pre-PMA meeting", "duration_months": 2},
                {"phase": "Clinical trial (IDE)", "duration_months": 24},
                {"phase": "PMA preparation", "duration_months": 6},
                {"phase": "FDA filing review (45 days)", "duration_months": 1.5},
                {"phase": "Substantive review", "duration_months": base_months},
                {"phase": "Advisory panel meeting", "duration_months": 2},
                {"phase": "PMA order", "duration_months": 1},
            ]
        elif pathway == "CE Mark MDR":
            phases = [
                {"phase": "Technical documentation preparation", "duration_months": 6},
                {"phase": "Notified Body application", "duration_months": 1},
                {"phase": "Notified Body review", "duration_months": base_months - 4},
                {"phase": "Manufacturing audit", "duration_months": 2},
                {"phase": "Certificate issuance", "duration_months": 1},
            ]

        return {
            "pathway": pathway,
            "complexity": complexity,
            "estimated_total_months": base_months,
            "phases": phases,
            "key_milestones": [
                f"Pre-submission engagement: Month 1",
                f"Submission: Month {base_months // 3}",
                f"First response / questions: Month {base_months // 2}",
                f"Approval target: Month {base_months}",
            ],
            "risk_factors": [
                "Novel technology may require additional non-clinical studies",
                "Clinical data gaps could trigger advisory panel",
                "Manufacturing site readiness (GMP/ISO 13485)",
                "Software changes during review period",
                "Cybersecurity deficiencies (increasingly scrutinised)",
            ],
            "acceleration_options": [
                "Breakthrough Device Designation (FDA) — reduces review time by ~30%",
                "RMAT designation for regenerative medicines",
                "EMA PRIME scheme for medicines of major interest",
                "MHRA Innovation office meetings",
                "Pre-submission (Q-Sub) to align expectations early",
            ],
        }

    def _check_iso_standards(self, product_category: str) -> Dict[str, Any]:
        universal = [
            "ISO 13485:2016 — Medical devices QMS",
            "ISO 14971:2019 — Risk management",
            "IEC 62366-1:2015+AMD1:2020 — Usability engineering",
        ]

        category_standards = {
            "Medical Device": [
                "IEC 60601-1:2005+AMD1:2012+AMD2:2020 — Electrical safety (general)",
                "IEC 60601-1-2:2014+AMD1:2020 — EMC",
                "IEC 60601-1-6:2010+AMD1:2013+AMD2:2020 — Usability",
                "ISO 10993-1:2018 — Biocompatibility evaluation",
                "ISO 10993-5 — Tests for in vitro cytotoxicity",
                "ISO 10993-10 — Sensitisation",
                "ISO 11135:2014 — Sterilisation (EO)",
                "ISO 11137-1:2006 — Sterilisation (radiation)",
                "ISO 15223-1:2021 — Symbols for medical devices",
                "ISO 11607 — Packaging for sterile medical devices",
            ],
            "Diagnostic": [
                "ISO 15189:2022 — Medical laboratories requirements",
                "ISO 15190:2003 — Safety requirements for medical laboratories",
                "ISO 22870:2016 — Point-of-care testing",
                "ISO 17511:2020 — Metrological traceability",
                "CLSI EP05-A3 — Precision performance",
                "CLSI EP09 — Comparison of measurement procedures",
                "IEC 61010-2-101 — Safety for IVD equipment",
                "ISO 18113 — IVD labeling",
            ],
            "Software as a Medical Device": [
                "IEC 62304:2006+AMD1:2015 — Medical device software lifecycle",
                "IEC 62443 — Industrial cybersecurity (relevant sections)",
                "AAMI TIR57 — Principles for medical device security",
                "ISO/IEC 27001 — Information security management",
                "IEC 82304-1:2016 — Health software general requirements",
                "HL7 FHIR — Interoperability standard",
            ],
            "Pharmaceutical": [
                "ICH Q8(R2) — Pharmaceutical Development",
                "ICH Q9(R1) — Quality Risk Management",
                "ICH Q10 — Pharmaceutical Quality System",
                "ICH Q11 — Development and Manufacture of Drug Substances",
                "ICH Q12 — Lifecycle Management",
                "ICH E6(R2) — Good Clinical Practice",
                "ICH E8(R1) — General Considerations for Clinical Studies",
                "21 CFR Part 211 — cGMP for Finished Pharmaceuticals",
                "EU GMP Annex 1 (2022) — Sterile medicinal products",
            ],
        }

        specific = category_standards.get(product_category, category_standards["Medical Device"])

        return {
            "product_category": product_category,
            "universal_standards": universal,
            "category_specific_standards": specific,
            "certification_bodies": [
                "BSI (British Standards Institution)",
                "TÜV SÜD",
                "TÜV Rheinland",
                "Dekra",
                "SGS",
                "UL Solutions",
            ],
            "notes": "Standards should be verified against latest published versions. FDA and notified bodies accept alternative standards with justification.",
        }

    def _generate_regulatory_strategy(self, product_info: Dict[str, Any]) -> Dict[str, Any]:
        name = product_info.get("name", "Product")
        category = product_info.get("category", "Medical Device")
        intended_use = product_info.get("intended_use", "Not specified")
        target_market = product_info.get("target_market", ["US", "EU"])

        return {
            "product": name,
            "recommended_strategy": {
                "primary_pathway": "FDA 510(k) for US market; CE Mark MDR Class IIb for EU",
                "sequencing": "Pursue FDA 510(k) first (typically 3–9 months) then leverage clinical data for CE Mark",
                "parallel_activities": [
                    "ISO 13485 QMS implementation (12–18 months)",
                    "Technical documentation preparation",
                    "Clinical evidence generation strategy",
                    "Notified Body selection and engagement",
                    "Pre-submission meetings with FDA (Q-Sub program)",
                ],
            },
            "critical_path_items": [
                {
                    "item": "Pre-submission meeting with FDA",
                    "priority": "Critical",
                    "timeline": "Immediately — 3 months lead time to schedule",
                    "rationale": "Aligns FDA expectations on predicate selection and testing requirements",
                },
                {
                    "item": "Predicate device search and gap analysis",
                    "priority": "Critical",
                    "timeline": "0–2 months",
                    "rationale": "510(k) substantial equivalence depends on finding appropriate predicate",
                },
                {
                    "item": "ISO 13485 QMS certification",
                    "priority": "High",
                    "timeline": "12–18 months",
                    "rationale": "Required for CE Mark; strongly recommended for FDA",
                },
                {
                    "item": "Clinical evaluation strategy",
                    "priority": "High",
                    "timeline": "3–6 months",
                    "rationale": "MDR requires robust clinical evidence; FDA may require clinical data for novel features",
                },
                {
                    "item": "Cybersecurity risk assessment",
                    "priority": "Medium",
                    "timeline": "2–4 months",
                    "rationale": "FDA September 2023 guidance requires cybersecurity submission content",
                },
            ],
            "budget_estimate": {
                "regulatory_consulting": "$150,000 – $400,000",
                "testing_and_validation": "$200,000 – $800,000",
                "clinical_studies": "$500,000 – $5,000,000 (pathway-dependent)",
                "fda_fees": "$22,248 (510k) or $444,779 (PMA) for FY2024",
                "notified_body_fees": "€15,000 – €80,000 for CE Mark",
                "qms_implementation": "$100,000 – $300,000",
                "total_estimate": "$1,000,000 – $7,000,000 (highly variable by pathway)",
            },
            "key_risks": [
                "Novel technology without clear predicate may require De Novo or PMA",
                "Clinical data gap could extend timeline by 18–36 months",
                "Post-MDR notified body capacity constraints in EU",
                "Software updates triggering new regulatory submissions",
            ],
            "recommended_next_steps": [
                "Engage regulatory consultant for formal classification determination",
                "File Q-Sub with FDA within 60 days",
                "Initiate ISO 13485 gap assessment",
                "Identify and select EU Notified Body",
                "Develop integrated regulatory and clinical evidence plan",
            ],
        }

    # ------------------------------------------------------------------
    # Tool dispatcher
    # ------------------------------------------------------------------

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Any:
        dispatch = {
            "check_fda_requirements": lambda inp: self._check_fda_requirements(
                inp.get("product_type", "Medical Device"),
                inp.get("device_class", "Class II"),
            ),
            "check_ce_marking_requirements": lambda inp: self._check_ce_marking_requirements(
                inp.get("product_category", "general medical device")
            ),
            "assess_regulatory_timeline": lambda inp: self._assess_regulatory_timeline(
                inp.get("pathway", "510(k)"),
                inp.get("complexity", "Medium"),
            ),
            "check_iso_standards": lambda inp: self._check_iso_standards(
                inp.get("product_category", "Medical Device")
            ),
            "generate_regulatory_strategy": lambda inp: self._generate_regulatory_strategy(
                inp.get("product_info", {})
            ),
        }

        handler = dispatch.get(tool_name)
        if handler is None:
            return {"error": f"Unknown tool: {tool_name}"}
        return handler(tool_input)
