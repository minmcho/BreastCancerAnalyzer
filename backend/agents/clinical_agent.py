from typing import Any, Dict
from agents.base_agent import BaseAgent


class ClinicalAgent(BaseAgent):
    """
    AI agent specialised in clinical trials, efficacy endpoints,
    patient population analysis, and safety requirements for
    healthcare and biomedical products.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = """You are a principal investigator and clinical development expert 
with 20+ years of experience designing and managing clinical trials across oncology, cardiology, 
neurology, and rare diseases. You have deep expertise in:

- Phase I–IV clinical trial design (randomised controlled trials, adaptive designs, basket/umbrella trials)
- Clinical endpoint selection (primary, secondary, exploratory) per FDA and EMA guidelines
- FDA guidance documents: E6(R2) GCP, E8(R1) Clinical Study Design, E9(R1) Statistical Principles
- EMA scientific advice and protocol assistance
- Patient-Reported Outcomes (PROs) and clinical outcome assessments (COAs)
- Biomarker-driven trial design and precision medicine approaches
- Real-world evidence (RWE) and pragmatic trial design
- Data Safety Monitoring Board (DSMB) requirements
- Statistical analysis plans (SAP) including adaptive sample size re-estimation
- Regulatory submission packages: IND, CTA, NDA/BLA Clinical sections
- RECIST 1.1 and iRECIST for oncology imaging endpoints
- CDISC (CDASH, SDTM, ADaM) data standards

When analyzing products, provide:
1. Specific, named clinical endpoints with regulatory acceptance context
2. Patient population sizing based on epidemiological data
3. Trial design recommendations with statistical justification
4. Safety monitoring requirements per indication
5. Evidence requirements for the intended regulatory pathway

Always reference specific FDA/EMA guidance documents, published literature, and precedent approvals."""

        self.tool_definitions = [
            {
                "name": "analyze_clinical_endpoints",
                "description": "Identify appropriate primary and secondary clinical endpoints for a given indication and trial phase, referencing FDA/EMA guidance.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "indication": {
                            "type": "string",
                            "description": "Medical indication or disease (e.g., 'HER2+ breast cancer', 'Type 2 diabetes', 'heart failure')"
                        },
                        "phase": {
                            "type": "string",
                            "description": "Clinical trial phase: 'Phase I', 'Phase II', 'Phase III', 'Phase IV'"
                        }
                    },
                    "required": ["indication", "phase"]
                }
            },
            {
                "name": "assess_patient_population",
                "description": "Estimate the addressable patient population and recruitment feasibility for a given indication and target population.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "indication": {
                            "type": "string",
                            "description": "Medical indication or disease area"
                        },
                        "target_population": {
                            "type": "string",
                            "description": "Target patient population description (e.g., 'adults with treatment-refractory HER2+ metastatic breast cancer')"
                        }
                    },
                    "required": ["indication", "target_population"]
                }
            },
            {
                "name": "check_safety_requirements",
                "description": "Return safety study and monitoring requirements for a device class and indication, including required assessments and DSMB guidance.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "device_class": {
                            "type": "string",
                            "description": "FDA device class or product type (e.g., 'Class III', 'Biologic', 'Drug')"
                        },
                        "indication": {
                            "type": "string",
                            "description": "Medical indication being studied"
                        }
                    },
                    "required": ["device_class", "indication"]
                }
            },
            {
                "name": "evaluate_evidence_requirements",
                "description": "Evaluate the clinical evidence requirements for a specific regulatory pathway, including quality, quantity, and type of evidence needed.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "pathway": {
                            "type": "string",
                            "description": "Regulatory pathway (e.g., '510(k)', 'PMA', 'NDA', 'BLA', 'CE Mark MDR')"
                        }
                    },
                    "required": ["pathway"]
                }
            },
            {
                "name": "recommend_trial_design",
                "description": "Recommend a specific clinical trial design with statistical parameters, sample size, and timeline.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "indication": {
                            "type": "string",
                            "description": "Medical indication"
                        },
                        "phase": {
                            "type": "string",
                            "description": "Trial phase"
                        },
                        "endpoints": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "List of primary endpoints to power the trial for"
                        }
                    },
                    "required": ["indication", "phase", "endpoints"]
                }
            }
        ]

    # ------------------------------------------------------------------
    # Tool implementations
    # ------------------------------------------------------------------

    def _analyze_clinical_endpoints(self, indication: str, phase: str) -> Dict[str, Any]:
        indication_lower = indication.lower()

        # Oncology-specific endpoints
        if any(term in indication_lower for term in ["cancer", "tumor", "carcinoma", "lymphoma", "leukemia", "melanoma", "sarcoma"]):
            if phase in ("Phase III", "Phase IV"):
                primary = [
                    {
                        "endpoint": "Overall Survival (OS)",
                        "definition": "Time from randomisation to death from any cause",
                        "regulatory_note": "Gold standard for FDA oncology approvals; EMA prefers OS for most solid tumours",
                        "precedent": "Accepted as primary in KEYNOTE-024 (pembrolizumab NSCLC), CheckMate 067 (nivolumab melanoma)",
                    },
                    {
                        "endpoint": "Progression-Free Survival (PFS)",
                        "definition": "Time from randomisation to first documented progression (RECIST 1.1) or death",
                        "regulatory_note": "Widely accepted surrogate for accelerated approval; OS confirmation often required",
                        "precedent": "CLEOPATRA trial (pertuzumab HER2+ mBC), MONARCH 2 (abemaciclib HR+ BC)",
                    },
                ]
                secondary = [
                    "Objective Response Rate (ORR) — CR + PR per RECIST 1.1",
                    "Duration of Response (DoR)",
                    "Disease Control Rate (DCR) — CR + PR + SD",
                    "Time to Response (TTR)",
                    "Patient-Reported Outcomes (PROs) via EORTC QLQ-C30, QLQ-BR23",
                    "Health-Related Quality of Life (HRQoL)",
                    "Safety: CTCAE v5.0 adverse events, SAEs, dose reductions",
                    "Biomarker correlatives (PD-L1, TMB, ctDNA)",
                ]
            else:  # Phase I/II
                primary = [
                    {
                        "endpoint": "Overall Response Rate (ORR)",
                        "definition": "Proportion of patients achieving CR or PR per RECIST 1.1 or iRECIST",
                        "regulatory_note": "Appropriate for Phase II; can support accelerated approval (21 CFR 601.41)",
                    },
                    {
                        "endpoint": "Maximum Tolerated Dose (MTD) / Recommended Phase 2 Dose (RP2D)",
                        "definition": "Highest dose with acceptable DLT rate in Phase I dose escalation",
                        "regulatory_note": "Standard Phase I endpoint; BOIN, 3+3, or escalation with overdose control (EWOC) designs",
                    },
                ]
                secondary = [
                    "Dose-limiting toxicity (DLT) rate",
                    "Pharmacokinetic (PK) parameters: Cmax, AUC, t1/2, Vd, CL",
                    "Pharmacodynamic (PD) biomarkers",
                    "PFS, OS (exploratory)",
                    "DCR",
                    "Biomarker analysis (predictive/prognostic)",
                ]
        # Cardiovascular
        elif any(term in indication_lower for term in ["heart", "cardiac", "cardiovascular", "atrial", "coronary", "hypertension"]):
            primary = [
                {
                    "endpoint": "MACE (Major Adverse Cardiovascular Events)",
                    "definition": "Composite of CV death, non-fatal MI, non-fatal stroke",
                    "regulatory_note": "FDA 2008 Guidance on CV outcomes trials for diabetes drugs; EMPA-REG OUTCOME precedent",
                },
                {
                    "endpoint": "Heart Failure Hospitalisation",
                    "definition": "Time to first HF hospitalisation or CV death",
                    "regulatory_note": "DAPA-HF, EMPEROR-Reduced design precedents",
                },
            ]
            secondary = [
                "All-cause mortality",
                "6-minute walk test (6MWT)",
                "NT-proBNP / BNP levels",
                "NYHA functional class",
                "KCCQ (Kansas City Cardiomyopathy Questionnaire)",
                "Ejection fraction (LVEF) by echocardiography",
                "Renal function: eGFR trajectory",
            ]
        # Default / general
        else:
            primary = [
                {
                    "endpoint": "Primary efficacy endpoint",
                    "definition": "To be defined based on indication-specific FDA/EMA guidance",
                    "regulatory_note": "Consult applicable FDA guidance for the therapeutic area",
                }
            ]
            secondary = [
                "Safety and tolerability (AE, SAE per CTCAE v5.0)",
                "Patient-reported outcomes",
                "Biomarker endpoints",
                "Health economic endpoints (QALY, ICER for HTA submissions)",
            ]

        return {
            "indication": indication,
            "phase": phase,
            "primary_endpoints": primary,
            "secondary_endpoints": secondary,
            "exploratory_endpoints": [
                "Minimal residual disease (MRD) / ctDNA dynamics",
                "Immune correlatives",
                "Subgroup analyses (pre-specified)",
                "Economic endpoints for payer negotiations",
            ],
            "regulatory_guidance": [
                "FDA Guidance: Clinical Trial Endpoints for the Approval of Cancer Drugs and Biologics (2018)",
                "EMA Reflection Paper on Methodological Issues in Confirmatory Clinical Trials Planned with Adaptive Design",
                "ICH E9(R1): Statistical Principles for Clinical Trials (Addendum on Estimands)",
                "RECIST 1.1 (Eisenhauer et al., EJCA 2009)",
            ],
        }

    def _assess_patient_population(self, indication: str, target_population: str) -> Dict[str, Any]:
        indication_lower = indication.lower()

        if "breast cancer" in indication_lower:
            prevalence = 3_200_000  # US prevalence
            annual_incidence = 297_790
            her2_positive_fraction = 0.20
            eligible_fraction = 0.15  # Subtype + line of therapy
            site_yield_per_year = 8  # patients per site per year
        elif "lung cancer" in indication_lower or "nsclc" in indication_lower:
            prevalence = 550_000
            annual_incidence = 238_340
            eligible_fraction = 0.25
            site_yield_per_year = 10
        elif "diabetes" in indication_lower:
            prevalence = 37_300_000
            annual_incidence = 1_400_000
            eligible_fraction = 0.30
            site_yield_per_year = 25
        elif "heart failure" in indication_lower:
            prevalence = 6_200_000
            annual_incidence = 960_000
            eligible_fraction = 0.20
            site_yield_per_year = 15
        else:
            prevalence = 500_000
            annual_incidence = 50_000
            eligible_fraction = 0.20
            site_yield_per_year = 8

        addressable = int(annual_incidence * eligible_fraction)
        sites_needed_for_500 = max(10, 500 // max(1, site_yield_per_year)) + 10
        enrollment_months = max(12, int((500 / (sites_needed_for_500 * site_yield_per_year)) * 12))

        return {
            "indication": indication,
            "target_population": target_population,
            "epidemiology": {
                "us_prevalence": prevalence,
                "us_annual_incidence": annual_incidence,
                "eligible_fraction": f"{int(eligible_fraction * 100)}%",
                "addressable_annual_us": addressable,
            },
            "global_scaling": {
                "eu_multiplier": 1.5,
                "global_multiplier": 4.2,
                "addressable_annual_global": int(addressable * 4.2),
            },
            "recruitment_feasibility": {
                "estimated_sites_needed": sites_needed_for_500,
                "patients_per_site_per_year": site_yield_per_year,
                "enrollment_months_for_500_patients": enrollment_months,
                "recommended_site_countries": ["United States", "Germany", "France", "Italy", "Spain", "United Kingdom", "Australia", "Canada"],
                "site_type": "Academic medical centres and community oncology practices",
            },
            "inclusion_exclusion_considerations": [
                "Age ≥18 years with confirmed diagnosis by histology/cytology",
                "ECOG Performance Status 0–2",
                "Adequate organ function (haematology, hepatic, renal)",
                "Prior treatment history (lines of therapy)",
                "Biomarker eligibility (if biomarker-selected trial)",
                "Exclusions: active CNS metastases (unless stable), autoimmune conditions, pregnancy",
            ],
            "diversity_considerations": [
                "FDA 2022 Diversity Action Plan guidance requires inclusion plans",
                "Target ≥20% underrepresented minorities per FDA recommendations",
                "Consider global sites to enhance genetic diversity",
                "Patient advocacy group engagement for hard-to-reach populations",
            ],
        }

    def _check_safety_requirements(self, device_class: str, indication: str) -> Dict[str, Any]:
        return {
            "device_class": device_class,
            "indication": indication,
            "safety_monitoring_requirements": {
                "dsmb_required": device_class in ("Class III", "Biologic", "Drug") or "cancer" in indication.lower(),
                "dsmb_composition": "3–7 independent members: biostatistician, clinician(s), ethicist (optional)",
                "interim_analysis_frequency": "After 25%, 50%, 75% of primary endpoint events",
                "stopping_rules": "O'Brien-Fleming or Lan-DeMets alpha spending function",
            },
            "required_safety_assessments": [
                {
                    "assessment": "Adverse Events per CTCAE v5.0",
                    "frequency": "Continuous; graded at each visit",
                    "reporting": "SAEs within 24 hours; IND safety reports within 15 days (21 CFR 312.32)",
                },
                {
                    "assessment": "Vital signs and physical examination",
                    "frequency": "Every scheduled visit",
                    "reporting": "Documented in CRF; significant findings escalated",
                },
                {
                    "assessment": "Laboratory assessments (CBC, CMP, coagulation, urinalysis)",
                    "frequency": "Screening, Day 1, Cycle 1 Day 15, then each cycle",
                    "reporting": "Grade ≥3 abnormalities as potential AEs",
                },
                {
                    "assessment": "Cardiac monitoring (ECG, LVEF by ECHO or MUGA)",
                    "frequency": "Screening, every 3 months (cardiotoxic agents)",
                    "reporting": "LVEF decrease ≥10% from baseline to below LLN requires dose hold/discontinuation",
                },
                {
                    "assessment": "Immunogenicity testing (for biologics/ATMPs)",
                    "frequency": "Pre-dose, 6 months, 12 months, end of treatment",
                    "reporting": "Neutralizing antibody development linked to safety and PK",
                },
            ],
            "expedited_reporting_requirements": [
                "Unexpected fatal/life-threatening SAEs: FDA IND safety report within 7 days",
                "Unexpected serious SAEs: 15-day expedited report",
                "Development Safety Update Report (DSUR) annually per ICH E2F",
                "EU: SUSAR reporting to EMA within 7 days (fatal) or 15 days (non-fatal)",
            ],
            "long_term_follow_up": {
                "duration_years": 5 if "gene therapy" in indication.lower() else 2,
                "assessments": ["OS", "late-onset toxicity", "secondary malignancies", "quality of life"],
                "regulatory_basis": "FDA LTFU Guidance for Gene Therapy; ICH E1A for non-oncology",
            },
        }

    def _evaluate_evidence_requirements(self, pathway: str) -> Dict[str, Any]:
        evidence_map = {
            "510(k)": {
                "evidence_type": "Bench testing + predicate comparison; clinical data often not required",
                "clinical_data_required": "Only if performance testing is insufficient or significant new features",
                "evidence_standard": "Substantial equivalence to legally marketed predicate",
                "typical_studies": [
                    "Analytical performance studies",
                    "Usability / human factors evaluation",
                    "Software verification and validation",
                    "Biocompatibility testing",
                    "Literature review (may substitute for clinical study)",
                ],
                "sample_size_guidance": "No mandated N; sufficient to demonstrate equivalence",
            },
            "PMA": {
                "evidence_type": "Valid scientific evidence from well-controlled clinical investigations",
                "clinical_data_required": "Yes — pivotal RCT or equivalent typically required",
                "evidence_standard": "Reasonable assurance of safety and effectiveness (21 CFR 860.7)",
                "typical_studies": [
                    "Pivotal IDE clinical study (RCT, n typically 200–2000)",
                    "Feasibility study (n=30–100)",
                    "Post-approval study (PAS) commitment",
                    "Bench and animal testing",
                    "Human factors validation",
                ],
                "sample_size_guidance": "Powered for pre-specified primary endpoint; often 90% power, two-sided α=0.05",
            },
            "NDA": {
                "evidence_type": "Substantial evidence of effectiveness from adequate and well-controlled studies",
                "clinical_data_required": "Yes — two independent Phase III RCTs typically required",
                "evidence_standard": "21 USC 355(d) — substantial evidence standard",
                "typical_studies": [
                    "Phase I (PK/PD, safety, MTD)",
                    "Phase II (dose-finding, preliminary efficacy)",
                    "Two Phase III pivotal studies (n=300–3000 each)",
                    "Long-term safety database (ICH E1: ≥1500 patients 6 months, 300–600 one year)",
                    "Carcinogenicity, genotoxicity, reproductive toxicity studies",
                ],
                "sample_size_guidance": "Indication-specific; ICH E9(R1) estimand framework",
            },
            "CE Mark MDR": {
                "evidence_type": "Clinical evidence from clinical investigation or literature (Annex XIV MDR)",
                "clinical_data_required": "Yes for Class III; systematic review + PMCF for Class IIa/IIb",
                "evidence_standard": "Conformity with GSPR Annex I; benefit/risk favourable",
                "typical_studies": [
                    "Clinical investigation per ISO 14155",
                    "Systematic literature review (MEDLINE, Embase, Cochrane)",
                    "Clinical Evaluation Report (CER) per MEDDEV 2.7.1 Rev 4",
                    "PMCF survey / registry / post-market study",
                    "State-of-the-art review of alternatives",
                ],
                "sample_size_guidance": "Sufficient to confirm CER benefit-risk conclusion; notified body discretion",
            },
        }

        data = evidence_map.get(pathway, evidence_map["CE Mark MDR"])
        return {
            "pathway": pathway,
            **data,
            "data_quality_requirements": [
                "ICH E6(R2) GCP compliance for all interventional studies",
                "CDISC SDTM/ADaM data standards for FDA submissions",
                "eCTD format for regulatory dossier",
                "Pre-specified SAP with blinded statistician",
                "Independent adjudication of primary endpoints (for cardiovascular/oncology)",
            ],
        }

    def _recommend_trial_design(self, indication: str, phase: str, endpoints: list) -> Dict[str, Any]:
        indication_lower = indication.lower()
        is_oncology = any(t in indication_lower for t in ["cancer", "tumor", "carcinoma", "lymphoma"])

        if phase == "Phase I":
            design = {
                "design_type": "Open-label dose escalation — Bayesian Optimal Interval (BOIN) design",
                "randomisation": "None (single arm)",
                "sample_size": "18–36 patients across dose cohorts (3–6 per cohort)",
                "dose_levels": 4,
                "dlt_window_days": 21,
                "expansion_cohort": "10–20 patients at RP2D for PK and preliminary efficacy",
                "statistical_approach": "BOIN MTD estimation; descriptive statistics for PK/PD",
                "duration_months": 18,
            }
        elif phase == "Phase II":
            design = {
                "design_type": "Randomised two-arm open-label (if comparator available) or single-arm with historical control",
                "randomisation": "2:1 (experimental:control) or 1:1",
                "sample_size": "80–150 patients (single arm) or 120–300 (randomised)",
                "power": "80%",
                "alpha": "0.05 (one-sided 0.025)",
                "primary_analysis": "ORR by IRC per RECIST 1.1 (oncology) or pre-specified continuous endpoint",
                "interim_analysis": "Futility interim at 50% information",
                "duration_months": 24,
            }
        else:  # Phase III
            sample_size = 400 if is_oncology else 600
            design = {
                "design_type": "Double-blind, randomised, placebo-controlled (or active-controlled) parallel group",
                "randomisation": "1:1 with stratified block randomisation",
                "stratification_factors": ["Geographic region", "Disease stage", "Prior treatment", "Biomarker status"],
                "sample_size": sample_size,
                "power": "90%",
                "alpha": "0.05 two-sided (O'Brien-Fleming spending function for interim)",
                "interim_analyses": [
                    {"timing": "50% events", "purpose": "Futility (beta spending)", "action": "Stop for futility if conditional power <20%"},
                    {"timing": "75% events", "purpose": "Efficacy (alpha spending)", "action": "Stop for overwhelming efficacy"},
                ],
                "estimand_framework": "Treatment policy strategy (ICH E9(R1)) for primary; hypothetical strategy for sensitivity",
                "multiplicity_control": "Hierarchical testing procedure for co-primary or multiple secondary endpoints",
                "duration_months": 48,
                "blinding": "Double-dummy if comparing different formulations/routes",
            }

        return {
            "indication": indication,
            "phase": phase,
            "primary_endpoints": endpoints,
            "recommended_design": design,
            "operational_considerations": {
                "site_selection": "CTMS-integrated sites with experience in the indication",
                "cro_recommendation": "Full-service CRO with oncology/indication expertise",
                "data_management": "EDC system (Medidata Rave, Veeva Vault EDC)",
                "central_laboratory": "Central lab for biomarker endpoints; local for safety labs",
                "imaging_charter": "Central radiology review for imaging endpoints (RECIST/iRECIST)",
                "patient_registries": "Link to existing disease registries for real-world context",
            },
            "regulatory_alignment": {
                "pre_ind_meeting": "Type B meeting with FDA to align on Phase III design",
                "sba_protocol_assistance": "EMA Protocol Assistance before Phase III initiation",
                "estimand_pre_specification": "Required per ICH E9(R1); document in protocol and SAP",
            },
            "estimated_cost_usd": {
                "Phase I": "$3,000,000 – $8,000,000",
                "Phase II": "$10,000,000 – $40,000,000",
                "Phase III": "$50,000,000 – $300,000,000",
            }.get(phase, "$10,000,000 – $50,000,000"),
        }

    # ------------------------------------------------------------------
    # Tool dispatcher
    # ------------------------------------------------------------------

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Any:
        dispatch = {
            "analyze_clinical_endpoints": lambda inp: self._analyze_clinical_endpoints(
                inp.get("indication", "oncology"),
                inp.get("phase", "Phase III"),
            ),
            "assess_patient_population": lambda inp: self._assess_patient_population(
                inp.get("indication", ""),
                inp.get("target_population", ""),
            ),
            "check_safety_requirements": lambda inp: self._check_safety_requirements(
                inp.get("device_class", "Drug"),
                inp.get("indication", ""),
            ),
            "evaluate_evidence_requirements": lambda inp: self._evaluate_evidence_requirements(
                inp.get("pathway", "NDA"),
            ),
            "recommend_trial_design": lambda inp: self._recommend_trial_design(
                inp.get("indication", ""),
                inp.get("phase", "Phase III"),
                inp.get("endpoints", []),
            ),
        }

        handler = dispatch.get(tool_name)
        if handler is None:
            return {"error": f"Unknown tool: {tool_name}"}
        return handler(tool_input)
