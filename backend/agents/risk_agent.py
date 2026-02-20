from typing import Any, Dict, List
from agents.base_agent import BaseAgent


class RiskAgent(BaseAgent):
    """
    AI agent specialised in comprehensive risk assessment and mitigation
    planning for healthcare and biomedical product development programmes.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = """You are a senior risk management expert specialising in healthcare 
product development with 20+ years of experience applying ISO 14971, ICH Q9(R1), and FDA/EMA 
risk frameworks to medical devices, pharmaceuticals, diagnostics, and digital health products.

Your expertise spans:
- ISO 14971:2019 risk management for medical devices (hazard identification, risk estimation, risk evaluation)
- ICH Q9(R1) Quality Risk Management for pharmaceuticals (FMEA, HAZOP, fault tree analysis)
- FDA Design Controls (21 CFR 820.30) and risk-based quality systems
- Clinical risk: patient safety, adverse event prediction, SAE risk modelling
- Technical risk: technology readiness levels (TRL 1–9), manufacturing scale-up risk
- Regulatory risk: pathway uncertainty, jurisdiction-specific risks, enforcement environment
- Market and commercial risk: competition, pricing, reimbursement, adoption
- Cybersecurity risk for connected medical devices (MDCG 2019-16, FDA cybersecurity guidance 2023)
- Supply chain risk and single-source dependency assessment
- Environmental, Social, and Governance (ESG) risk in healthcare

When assessing risk, you provide:
1. Quantitative risk scores (probability × severity) using standardised scales
2. Risk classification per ISO 14971 (acceptable, ALARP, unacceptable)
3. Specific, actionable mitigation strategies
4. Risk monitoring and KRI (Key Risk Indicators) frameworks
5. Residual risk assessment post-mitigation

Always reference specific standards, guidance documents, and comparable historical risk events."""

        self.tool_definitions = [
            {
                "name": "assess_technical_risk",
                "description": "Assess technical development risk based on technology readiness level and development complexity.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "technology_readiness": {
                            "type": "string",
                            "description": "Technology readiness level or description (e.g., 'TRL 3 - proof of concept', 'TRL 6 - prototype validated', 'TRL 8 - system qualified')"
                        },
                        "complexity": {
                            "type": "string",
                            "description": "Development complexity: 'Low', 'Medium', 'High', 'Very High'"
                        }
                    },
                    "required": ["technology_readiness", "complexity"]
                }
            },
            {
                "name": "assess_regulatory_risk",
                "description": "Assess regulatory submission and approval risk for a given pathway and jurisdiction.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "pathway": {
                            "type": "string",
                            "description": "Regulatory pathway (e.g., '510(k)', 'PMA', 'NDA', 'BLA', 'CE Mark MDR', 'EMA Centralized')"
                        },
                        "jurisdiction": {
                            "type": "string",
                            "description": "Primary regulatory jurisdiction (e.g., 'US FDA', 'EU EMA', 'UK MHRA', 'Japan PMDA')"
                        }
                    },
                    "required": ["pathway", "jurisdiction"]
                }
            },
            {
                "name": "assess_market_risk",
                "description": "Assess market and commercial risk based on competitive landscape and market maturity.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "competition": {
                            "type": "string",
                            "description": "Competitive landscape description: 'None', 'Low', 'Moderate', 'High', 'Intense'"
                        },
                        "market_maturity": {
                            "type": "string",
                            "description": "Market maturity stage: 'Emerging', 'Growth', 'Mature', 'Declining'"
                        }
                    },
                    "required": ["competition", "market_maturity"]
                }
            },
            {
                "name": "assess_clinical_risk",
                "description": "Assess clinical development risk including patient safety and trial execution risk.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "indication": {
                            "type": "string",
                            "description": "Medical indication being targeted"
                        },
                        "patient_population": {
                            "type": "string",
                            "description": "Target patient population description"
                        }
                    },
                    "required": ["indication", "patient_population"]
                }
            },
            {
                "name": "generate_risk_mitigation_plan",
                "description": "Generate a comprehensive risk mitigation and management plan for identified risks.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "risks": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "category": {"type": "string"},
                                    "description": {"type": "string"},
                                    "score": {"type": "number"}
                                }
                            },
                            "description": "List of identified risks with category, description, and score"
                        }
                    },
                    "required": ["risks"]
                }
            }
        ]

    # ------------------------------------------------------------------
    # Scoring helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _risk_level(score: float) -> str:
        if score >= 15:
            return "Critical"
        elif score >= 10:
            return "High"
        elif score >= 5:
            return "Medium"
        else:
            return "Low"

    # ------------------------------------------------------------------
    # Tool implementations
    # ------------------------------------------------------------------

    def _assess_technical_risk(self, technology_readiness: str, complexity: str) -> Dict[str, Any]:
        # TRL-based probability
        trl_text = technology_readiness.lower()
        if "trl 1" in trl_text or "trl 2" in trl_text or "concept" in trl_text:
            trl_score, trl_level, trl_num = 5, "Very Early", 2
        elif "trl 3" in trl_text or "trl 4" in trl_text or "proof" in trl_text:
            trl_score, trl_level, trl_num = 4, "Research", 4
        elif "trl 5" in trl_text or "trl 6" in trl_text or "prototype" in trl_text:
            trl_score, trl_level, trl_num = 3, "Development", 6
        elif "trl 7" in trl_text or "trl 8" in trl_text or "qualified" in trl_text:
            trl_score, trl_level, trl_num = 2, "Late Stage", 8
        else:
            trl_score, trl_level, trl_num = 1, "Proven", 9

        complexity_severity = {"Low": 1, "Medium": 2, "High": 3, "Very High": 4}.get(complexity, 2)
        risk_score = trl_score * complexity_severity
        risk_level = self._risk_level(risk_score)

        risk_factors = []
        if trl_num < 5:
            risk_factors.append({"risk": "Early-stage technology — fundamental science not yet proven in intended application", "probability": "High", "impact": "Critical — programme termination possible"})
        if trl_num < 7:
            risk_factors.append({"risk": "Manufacturing scale-up uncertainty — bench to pilot to GMP scale", "probability": "Medium", "impact": "High — 12–24 month delay"})
        if "Very High" in complexity:
            risk_factors.append({"risk": "Integration complexity — multiple subsystems and failure modes", "probability": "Medium", "impact": "High — extended V&V timeline"})

        risk_factors.extend([
            {"risk": "Intellectual property freedom-to-operate (FTO)", "probability": "Medium", "impact": "High — may require licensing or design around"},
            {"risk": "Key personnel dependency — knowledge concentration in 1–2 scientists", "probability": "Medium", "impact": "Medium — succession planning required"},
            {"risk": "Supplier/component availability for novel materials", "probability": "Low-Medium", "impact": "Medium — supply chain qualification delays"},
        ])

        return {
            "technology_readiness": technology_readiness,
            "trl_equivalent": trl_num,
            "complexity": complexity,
            "technical_risk_score": risk_score,
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "development_risks": {
                "v_and_v_risk": "High" if trl_num < 6 else "Medium",
                "manufacturing_scale_risk": "High" if trl_num < 7 else "Low",
                "reliability_risk": "Medium" if complexity in ("High", "Very High") else "Low",
                "cybersecurity_risk": "High — if connected device; must comply with FDA cybersecurity guidance 2023",
            },
            "iso_14971_application": {
                "hazard_identification_method": "FMEA (ISO 14971 Annex C) + HAZOP for novel process steps",
                "risk_estimation": "Probability × Severity (5×5 matrix per ISO 14971:2019 Annex D)",
                "acceptable_risk_criteria": "Risk benefit analysis per ISO 14971 Clause 9; ALARP principle",
                "design_controls": "21 CFR 820.30 Design and Development Planning and Review",
            },
            "mitigation_priorities": [
                "Establish comprehensive DFMEA by TRL 5",
                "Engage CMO/contract manufacturer by TRL 5–6 for scale-up planning",
                "Conduct FTO analysis with patent counsel",
                "Implement Design Controls per 21 CFR 820.30 from project inception",
                "Build redundancy in critical component supply chain",
            ],
        }

    def _assess_regulatory_risk(self, pathway: str, jurisdiction: str) -> Dict[str, Any]:
        pathway_lower = pathway.lower()
        jurisdiction_lower = jurisdiction.lower()

        # Base risk by pathway
        pathway_risk = {
            "510(k)": {"probability": 2, "severity": 2, "description": "Moderate — predicate identification may be challenging for novel devices"},
            "de novo": {"probability": 3, "severity": 3, "description": "High — novel classification; FDA may require additional data"},
            "pma": {"probability": 3, "severity": 4, "description": "High — extensive clinical data required; advisory panel common"},
            "nda": {"probability": 3, "severity": 4, "description": "High — two pivotal trials required; CMC and safety database scrutiny"},
            "bla": {"probability": 3, "severity": 4, "description": "High — immunogenicity, manufacturing complexity"},
            "ce mark": {"probability": 3, "severity": 3, "description": "High — Post-MDR capacity constraints at Notified Bodies; EUDAMED delays"},
            "ema": {"probability": 3, "severity": 4, "description": "High — centralised procedure; CHMP assessment stringent"},
        }

        matched_pathway = None
        for key in pathway_risk:
            if key in pathway_lower:
                matched_pathway = pathway_risk[key]
                break
        if not matched_pathway:
            matched_pathway = {"probability": 3, "severity": 3, "description": "Moderate-high regulatory risk"}

        risk_score = matched_pathway["probability"] * matched_pathway["severity"]
        risk_level = self._risk_level(risk_score)

        # Jurisdiction-specific risks
        jurisdiction_risks = []
        if "fda" in jurisdiction_lower or "us" in jurisdiction_lower:
            jurisdiction_risks = [
                {"risk": "Pre-submission (Q-Sub) rejection or adverse feedback", "probability": "Low-Medium", "mitigation": "Early engagement; address questions proactively"},
                {"risk": "Complete Response Letter (CRL) / Additional Information request", "probability": "Medium (40–60% for PMA)", "mitigation": "Pre-submission alignment; robust data package"},
                {"risk": "Advisory committee panel — negative vote", "probability": "Low-Medium", "mitigation": "KOL preparation; robust clinical data; QALY/benefit-risk framing"},
                {"risk": "FDA manufacturing inspection (PAI) — 483 observations", "probability": "Medium", "mitigation": "GMP audit preparation; internal quality systems maturity"},
                {"risk": "Breakthrough Device Designation rejection", "probability": "Medium", "mitigation": "Strong unmet need justification; clinical data gap argument"},
            ]
        elif "eu" in jurisdiction_lower or "ema" in jurisdiction_lower:
            jurisdiction_risks = [
                {"risk": "Notified Body capacity — 18–24 month wait times post-MDR", "probability": "High", "mitigation": "Early Notified Body engagement (contract 12–18 months before submission)"},
                {"risk": "CHMP List of Outstanding Issues (LoOI) in EMA review", "probability": "Medium-High", "mitigation": "Pre-submission scientific advice; robust dossier"},
                {"risk": "EU HTA joint clinical assessment — negative relative effectiveness", "probability": "Medium", "mitigation": "Engage HTA bodies in protocol design; COMP/PRIME designation"},
                {"risk": "EUDAMED registration requirements", "probability": "Medium", "mitigation": "Early UDI assignment and EUDAMED system integration"},
            ]

        return {
            "pathway": pathway,
            "jurisdiction": jurisdiction,
            "regulatory_risk_score": risk_score,
            "risk_level": risk_level,
            "pathway_risk_description": matched_pathway["description"],
            "jurisdiction_specific_risks": jurisdiction_risks,
            "common_regulatory_risks": [
                {"risk": "Data integrity issues (FDA 21 CFR Part 11 / EU GMP Annex 11)", "severity": "Critical", "mitigation": "Validated electronic systems; audit trails; training"},
                {"risk": "CMC / manufacturing inadequacy causing delay", "severity": "High", "mitigation": "CMC development parallel to clinical; early regulatory alignment"},
                {"risk": "Safety signal emerging during review", "severity": "Critical", "mitigation": "Robust pharmacovigilance; DSMB; independent safety monitoring"},
                {"risk": "Labelling dispute — indication scope narrower than expected", "severity": "High", "mitigation": "Label negotiation strategy; broad safety database"},
                {"risk": "Post-marketing commitment burden", "severity": "Medium", "mitigation": "Negotiate commitments; plan Phase IV infrastructure"},
            ],
            "regulatory_intelligence": {
                "recent_fda_rejection_rate_pma": "12–18% receive Complete Response Letters in first review cycle",
                "510k_mean_review_days": 177,
                "ce_mark_avg_timeline_months_post_mdr": 18,
                "ema_centralised_procedure_mean_months": 16,
            },
            "risk_reduction_actions": [
                "File Pre-submission (Q-Sub) or Scientific Advice 12–18 months before planned submission",
                "Conduct internal regulatory readiness assessment 6 months before submission",
                "Engage REMS (US) or RMP (EU) early if safety concerns anticipated",
                "Build complete eCTD module-by-module 6–12 months before submission deadline",
                "Engage patient advocacy groups for advisory panel preparation",
            ],
        }

    def _assess_market_risk(self, competition: str, market_maturity: str) -> Dict[str, Any]:
        competition_score = {"None": 1, "Low": 2, "Moderate": 3, "High": 4, "Intense": 5}.get(competition, 3)
        maturity_score = {"Emerging": 2, "Growth": 1, "Mature": 3, "Declining": 4}.get(market_maturity, 2)

        risk_score = competition_score + maturity_score
        normalised_score = round(risk_score / 9 * 20, 1)  # scale to 0–20
        risk_level = self._risk_level(normalised_score)

        return {
            "competition": competition,
            "market_maturity": market_maturity,
            "market_risk_score": normalised_score,
            "risk_level": risk_level,
            "commercial_risks": [
                {
                    "risk": "Pricing pressure from existing competitors / biosimilars",
                    "probability": "High" if competition in ("High", "Intense") else "Medium",
                    "impact": "High — gross-to-net spread widens; revenue lower than WAC",
                    "mitigation": "Value-based contracting; outcomes agreements; differentiated label",
                },
                {
                    "risk": "Formulary exclusion by major PBM (CVS Caremark, Express Scripts, OptumRx)",
                    "probability": "Medium" if competition in ("High", "Intense") else "Low",
                    "impact": "High — 30–40% of commercial covered lives blocked",
                    "mitigation": "Rebate strategy; strong clinical differentiation; payer advisory boards",
                },
                {
                    "risk": "Reimbursement denial / prior authorisation failure rate >25%",
                    "probability": "Medium",
                    "impact": "Medium — patient access delays; adherence impact",
                    "mitigation": "Payer engagement pre-launch; hub services; appeals support",
                },
                {
                    "risk": "KOL and physician adoption slower than forecast",
                    "probability": "Medium",
                    "impact": "Medium-High — 12–18 month ramp delay",
                    "mitigation": "Phase 3b trials for KOL engagement; medical education; real-world evidence",
                },
                {
                    "risk": "Pipeline competitor approval during launch window",
                    "probability": "Medium" if market_maturity in ("Emerging", "Growth") else "Low",
                    "impact": "High — market share captured by superior or earlier entrant",
                    "mitigation": "Accelerated regulatory strategy; differentiation roadmap; lifecycle management",
                },
                {
                    "risk": "Health Technology Assessment rejection (NICE/IQWiG negative)",
                    "probability": "Medium",
                    "impact": "High — EU5 market access blocked or delayed 2–3 years",
                    "mitigation": "Early HTA engagement; value dossier; outcomes-based contracts",
                },
            ],
            "market_risk_summary": {
                "competition_risk": "High" if competition_score >= 4 else "Moderate",
                "pricing_risk": "High" if competition_score >= 4 or market_maturity == "Mature" else "Low",
                "adoption_risk": "Medium" if market_maturity == "Emerging" else "Low",
                "reimbursement_risk": "High" if market_maturity == "Mature" else "Medium",
            },
            "commercial_strategy_recommendations": [
                "Develop early payer engagement programme (24 months pre-launch)",
                "Commission HEOR model (cost-effectiveness + budget impact) by Phase II",
                "Establish KOL advisory board with thought leaders in 12 months",
                "Invest in RWE infrastructure from Phase III",
                "Plan patient support programme (hub, copay, adherence)",
            ],
        }

    def _assess_clinical_risk(self, indication: str, patient_population: str) -> Dict[str, Any]:
        indication_lower = indication.lower()

        # Clinical risk factors based on indication
        if any(t in indication_lower for t in ["cancer", "tumor", "oncology", "carcinoma"]):
            base_probability = 3
            base_severity = 4
            safety_concerns = [
                "Haematological toxicity (neutropenia, thrombocytopenia, anaemia)",
                "Cardiotoxicity (LVEF decrease, QTc prolongation)",
                "Immunotoxicity (immune-related adverse events for IO agents)",
                "Peripheral neuropathy (ADC payload toxicity — tubulin inhibitors)",
                "Interstitial lung disease (ILD) — class effect risk for HER2-targeted ADCs",
                "Hepatotoxicity (ALT/AST elevations requiring monitoring)",
                "Embryo-fetal toxicity — contraception and REMS requirements",
            ]
            trial_execution_risks = [
                "Slow enrolment — competing trials for same biomarker-selected population",
                "Crossover — post-progression crossover confounding OS analysis",
                "PD-L1 / TMB / biomarker testing variability across sites",
                "Missing RECIST assessments affecting PFS analysis integrity",
            ]
        elif any(t in indication_lower for t in ["diabetes", "metabolic", "obesity"]):
            base_probability = 2
            base_severity = 2
            safety_concerns = [
                "Hypoglycaemia risk (especially with insulin combinations)",
                "Cardiovascular safety (EMA/FDA require CV outcomes data for diabetes drugs)",
                "Renal safety — eGFR monitoring",
                "Pancreatitis risk (GLP-1 agonists)",
                "Gastrointestinal side effects (nausea, vomiting, diarrhoea)",
                "Diabetic ketoacidosis risk (SGLT2 inhibitors)",
            ]
            trial_execution_risks = [
                "Long-term CV outcomes trial required — 3–5 year follow-up",
                "Glucose-lowering background therapy confounding",
                "Patient dropout due to GI side effects",
                "Standard-of-care evolution during long trial period",
            ]
        else:
            base_probability = 2
            base_severity = 3
            safety_concerns = ["Adverse events per CTCAE v5.0", "Off-target effects", "Drug interactions", "Long-term safety in chronic use"]
            trial_execution_risks = ["Enrolment competition", "Protocol deviations", "Investigator variability"]

        risk_score = base_probability * base_severity
        risk_level = self._risk_level(risk_score)

        return {
            "indication": indication,
            "patient_population": patient_population,
            "clinical_risk_score": risk_score,
            "risk_level": risk_level,
            "patient_safety_risks": safety_concerns,
            "trial_execution_risks": trial_execution_risks,
            "regulatory_clinical_risks": [
                {
                    "risk": "Negative Phase III primary endpoint — trial failure",
                    "historical_rate": "~60–70% of Phase III oncology trials fail",
                    "mitigation": "Robust Phase II data; biomarker selection; adaptive design with interim futility analysis",
                },
                {
                    "risk": "Safety signal leading to clinical hold (FDA) or suspension",
                    "probability": "Low-Medium",
                    "mitigation": "DSMB with predefined stopping rules; expedited SAE reporting; dose modification guidelines",
                },
                {
                    "risk": "Protocol amendment required — FDA/IRB/IEC delay",
                    "probability": "Medium",
                    "mitigation": "Robust protocol development with KOL input; protocol advisory committee",
                },
                {
                    "risk": "GCP inspection findings — data integrity",
                    "probability": "Low",
                    "mitigation": "Central monitoring; source data verification; RBQM approach",
                },
            ],
            "risk_based_monitoring_plan": {
                "approach": "Risk-Based Quality Management (RBQM) per ICH E6(R2) Addendum",
                "central_monitoring": "Statistical outlier detection for enrolment, protocol deviations, AE reporting",
                "on_site_monitoring": "Risk-adaptive visit frequency (high-risk sites: 4×/year; low-risk: 2×/year)",
                "key_risk_indicators": [
                    "Protocol deviation rate >5% of patients",
                    "SAE reporting within 24h compliance <95%",
                    "Data entry lag >14 days",
                    "Enrolment rate vs. plan >20% deviation",
                    "Patient dropout rate >15%",
                ],
            },
            "overall_development_success_probability": {
                "phase_to_approval": f"{'8–12%' if 'cancer' in indication_lower else '15–20%'}",
                "phase_i_to_ii": "63%",
                "phase_ii_to_iii": "32%" if "cancer" in indication_lower else "46%",
                "phase_iii_to_approval": "56%",
                "source": "BIO/QLS/Informa Pharma Intelligence Clinical Development Success Rates 2011–2022",
            },
        }

    def _generate_risk_mitigation_plan(self, risks: List[Dict[str, Any]]) -> Dict[str, Any]:
        mitigation_strategies = []

        for risk in risks:
            category = risk.get("category", "General")
            description = risk.get("description", "Risk not specified")
            score = risk.get("score", 5)
            risk_level = self._risk_level(score)

            if "technical" in category.lower():
                mitigation = {
                    "risk": description,
                    "risk_level": risk_level,
                    "score": score,
                    "primary_mitigation": "Invest in TRL advancement activities; engage experienced CRO/CDO for development",
                    "secondary_mitigation": "Establish technical advisory board; conduct design reviews at each TRL gate",
                    "contingency": "Identify alternative technology approaches; license complementary IP if needed",
                    "monitoring_kri": "Monthly TRL advancement review; quarterly design review gate",
                    "risk_owner": "CTO / Head of Development",
                    "target_residual_risk": max(1, score - 4),
                    "timeline": "Ongoing — quarterly review",
                }
            elif "regulatory" in category.lower():
                mitigation = {
                    "risk": description,
                    "risk_level": risk_level,
                    "score": score,
                    "primary_mitigation": "Engage regulatory affairs expert team; conduct pre-submission meetings 12–18 months before submission",
                    "secondary_mitigation": "Proactive FDA/EMA dialogue via Q-Sub or Scientific Advice; engage Notified Body early",
                    "contingency": "Prepare alternative regulatory pathway analysis; De Novo vs PMA contingency plan",
                    "monitoring_kri": "Pre-submission meeting held; regulatory feedback assessment; submission readiness score",
                    "risk_owner": "Head of Regulatory Affairs",
                    "target_residual_risk": max(1, score - 3),
                    "timeline": "12–24 months pre-submission",
                }
            elif "market" in category.lower() or "commercial" in category.lower():
                mitigation = {
                    "risk": description,
                    "risk_level": risk_level,
                    "score": score,
                    "primary_mitigation": "Develop payer value dossier and HEOR model 24 months pre-launch; engage KOL advisory board",
                    "secondary_mitigation": "Competitive differentiation strategy; outcomes-based contracting options",
                    "contingency": "Alternative market / geography entry; licensing or partnership for commercialisation",
                    "monitoring_kri": "Payer engagement meetings; competitive pipeline tracker; market research NPS score",
                    "risk_owner": "Chief Commercial Officer / Market Access Director",
                    "target_residual_risk": max(1, score - 3),
                    "timeline": "24 months pre-launch",
                }
            elif "clinical" in category.lower():
                mitigation = {
                    "risk": description,
                    "risk_level": risk_level,
                    "score": score,
                    "primary_mitigation": "Implement RBQM per ICH E6(R2); establish DSMB with predefined stopping rules",
                    "secondary_mitigation": "Adaptive trial design with futility interim analysis; central imaging review",
                    "contingency": "Protocol amendment process; add sites in geographies with higher enrolment rates",
                    "monitoring_kri": "Monthly enrolment rate vs. plan; SAE reporting compliance rate; protocol deviation rate",
                    "risk_owner": "Chief Medical Officer / Head of Clinical Operations",
                    "target_residual_risk": max(1, score - 4),
                    "timeline": "Throughout clinical programme",
                }
            else:
                mitigation = {
                    "risk": description,
                    "risk_level": risk_level,
                    "score": score,
                    "primary_mitigation": "Assign risk owner; develop specific mitigation action plan",
                    "secondary_mitigation": "Implement monitoring schedule with defined KRIs",
                    "contingency": "Define escalation triggers and executive decision points",
                    "monitoring_kri": "Quarterly risk register review",
                    "risk_owner": "Programme Management Office",
                    "target_residual_risk": max(1, score - 2),
                    "timeline": "Ongoing",
                }

            mitigation_strategies.append(mitigation)

        # Sort by score descending
        mitigation_strategies.sort(key=lambda x: x["score"], reverse=True)

        overall_risk_score = sum(r.get("score", 0) for r in risks) / max(1, len(risks))
        overall_level = self._risk_level(overall_risk_score)

        return {
            "overall_programme_risk_score": round(overall_risk_score, 1),
            "overall_risk_level": overall_level,
            "total_risks_assessed": len(risks),
            "critical_risks": sum(1 for m in mitigation_strategies if m["risk_level"] == "Critical"),
            "high_risks": sum(1 for m in mitigation_strategies if m["risk_level"] == "High"),
            "mitigation_strategies": mitigation_strategies,
            "risk_governance_framework": {
                "risk_register_review_frequency": "Monthly for Critical/High; Quarterly for Medium/Low",
                "executive_escalation_trigger": "Any Critical risk or cluster of High risks in same domain",
                "risk_committee": "Programme Risk Committee: CEO, CTO, CMO, CFO, Head of Regulatory",
                "risk_appetite_statement": "Zero tolerance for patient safety risks; Low tolerance for regulatory delay risks; Moderate tolerance for commercial risks",
                "iso_14971_alignment": "Risk management file maintained per ISO 14971:2019; post-production information feedback loop",
            },
            "top_3_priority_actions": [
                mitigation_strategies[i]["primary_mitigation"]
                for i in range(min(3, len(mitigation_strategies)))
            ],
            "risk_reporting": {
                "board_reporting": "Quarterly risk dashboard with traffic light status",
                "investor_disclosure": "Material risks disclosed per SEC guidance / prospectus requirements",
                "regulatory_submission": "Risk management summary included in regulatory dossier (ISO 14971 / ICH Q9)",
            },
        }

    # ------------------------------------------------------------------
    # Tool dispatcher
    # ------------------------------------------------------------------

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Any:
        dispatch = {
            "assess_technical_risk": lambda inp: self._assess_technical_risk(
                inp.get("technology_readiness", "TRL 5"),
                inp.get("complexity", "Medium"),
            ),
            "assess_regulatory_risk": lambda inp: self._assess_regulatory_risk(
                inp.get("pathway", "510(k)"),
                inp.get("jurisdiction", "US FDA"),
            ),
            "assess_market_risk": lambda inp: self._assess_market_risk(
                inp.get("competition", "Moderate"),
                inp.get("market_maturity", "Growth"),
            ),
            "assess_clinical_risk": lambda inp: self._assess_clinical_risk(
                inp.get("indication", ""),
                inp.get("patient_population", ""),
            ),
            "generate_risk_mitigation_plan": lambda inp: self._generate_risk_mitigation_plan(
                inp.get("risks", []),
            ),
        }

        handler = dispatch.get(tool_name)
        if handler is None:
            return {"error": f"Unknown tool: {tool_name}"}
        return handler(tool_input)
