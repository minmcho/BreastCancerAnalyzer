from typing import Any, Dict, List
from agents.base_agent import BaseAgent


class MarketAgent(BaseAgent):
    """
    AI agent specialised in healthcare market analysis, competitive intelligence,
    pricing strategy, and market access for biomedical products.
    """

    def __init__(self):
        super().__init__()
        self.system_prompt = """You are a healthcare market access and commercial strategy expert 
with 18+ years of experience in pharmaceutical, medical device, and digital health markets. 
You have deep expertise in:

- Total addressable market (TAM), serviceable addressable market (SAM), and serviceable obtainable market (SOM) sizing
- Competitive landscape analysis: pipeline intelligence, market share, positioning
- Payer landscape: US (Medicare/Medicaid/commercial), EU (NICE, HAS, IQWiG, AIFA), Japan (PMDA/MHLW)
- Health Technology Assessment (HTA): NICE technology appraisal, AMCP dossier, ICER reports
- Pricing strategy: value-based pricing, reference pricing, outcomes-based contracts
- Market access: formulary positioning, prior authorisation, step-edit requirements
- Commercial launch planning and lifecycle management
- KOL mapping and medical affairs strategy
- Real-world evidence (RWE) strategy for payer value demonstrations
- Orphan drug and rare disease market dynamics
- Digital health reimbursement (DTx, RPM, AI-based diagnostics)

When analysing products, provide:
1. Market size estimates with methodology and data sources
2. Competitive positioning vs. current standard of care
3. Pricing benchmarks based on comparable products
4. Reimbursement pathway complexity scoring
5. Market access barriers and mitigation strategies

Reference specific payer policies, HTA decisions, and competitor pricing where available."""

        self.tool_definitions = [
            {
                "name": "analyze_market_size",
                "description": "Estimate market size for a therapeutic area in a given geography, including growth rates and market segmentation.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "therapeutic_area": {
                            "type": "string",
                            "description": "Therapeutic area (e.g., 'HER2+ breast cancer', 'Type 2 diabetes', 'heart failure')"
                        },
                        "geography": {
                            "type": "string",
                            "description": "Geography (e.g., 'US', 'EU5', 'Global', 'Asia Pacific')"
                        }
                    },
                    "required": ["therapeutic_area", "geography"]
                }
            },
            {
                "name": "identify_competitors",
                "description": "Identify current and pipeline competitors for a product category and therapeutic area, including their market share, pricing, and differentiators.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_category": {
                            "type": "string",
                            "description": "Product category (e.g., 'CDK4/6 inhibitor', 'HER2-targeted antibody', 'continuous glucose monitor')"
                        },
                        "therapeutic_area": {
                            "type": "string",
                            "description": "Therapeutic area"
                        }
                    },
                    "required": ["product_category", "therapeutic_area"]
                }
            },
            {
                "name": "assess_market_access",
                "description": "Assess the reimbursement landscape and market access strategy for a product pathway and payer mix.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "pathway": {
                            "type": "string",
                            "description": "Regulatory pathway of the product (e.g., 'FDA PMA', 'FDA NDA', 'CE Mark')"
                        },
                        "payer_landscape": {
                            "type": "string",
                            "description": "Primary payer landscape (e.g., 'US commercial', 'Medicare Part B', 'EU multi-payer', 'NHS England')"
                        }
                    },
                    "required": ["pathway", "payer_landscape"]
                }
            },
            {
                "name": "estimate_pricing_strategy",
                "description": "Recommend pricing strategy based on product type, comparable products, and market data.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_type": {
                            "type": "string",
                            "description": "Product type (e.g., 'biologic oncology drug', 'Class III medical device', 'digital therapeutic')"
                        },
                        "market_data": {
                            "type": "object",
                            "description": "Available market data including therapeutic area, indication, and clinical differentiation"
                        }
                    },
                    "required": ["product_type", "market_data"]
                }
            },
            {
                "name": "calculate_tam_sam_som",
                "description": "Calculate TAM, SAM, and SOM with methodology and assumptions.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "market_size": {
                            "type": "number",
                            "description": "Total market size in millions USD"
                        },
                        "target_segment": {
                            "type": "string",
                            "description": "Description of the target patient/customer segment"
                        }
                    },
                    "required": ["market_size", "target_segment"]
                }
            }
        ]

    # ------------------------------------------------------------------
    # Tool implementations
    # ------------------------------------------------------------------

    def _analyze_market_size(self, therapeutic_area: str, geography: str) -> Dict[str, Any]:
        ta_lower = therapeutic_area.lower()

        market_data = {
            "breast cancer": {
                "global_2024_bn": 22.4,
                "cagr_pct": 7.8,
                "2030_projection_bn": 35.2,
                "key_segments": {
                    "HER2+": {"share_pct": 30, "market_bn": 6.7, "cagr": 9.2},
                    "HR+/HER2-": {"share_pct": 45, "market_bn": 10.1, "cagr": 8.1},
                    "Triple-negative": {"share_pct": 15, "market_bn": 3.4, "cagr": 12.5},
                    "Early stage adjuvant": {"share_pct": 10, "market_bn": 2.2, "cagr": 6.0},
                },
                "top_products_2023": ["Herceptin ($6.8B)", "Keytruda ($25B global)", "Verzenio ($2.7B)", "Trodelvy ($1.1B)"],
                "growth_drivers": ["Expanding biomarker testing", "ADC pipeline", "CDK4/6 inhibitor penetration", "Neoadjuvant expansion"],
            },
            "diabetes": {
                "global_2024_bn": 78.2,
                "cagr_pct": 6.5,
                "2030_projection_bn": 113.4,
                "key_segments": {
                    "GLP-1 agonists": {"share_pct": 38, "market_bn": 29.7, "cagr": 18.2},
                    "SGLT2 inhibitors": {"share_pct": 20, "market_bn": 15.6, "cagr": 9.4},
                    "Insulin": {"share_pct": 25, "market_bn": 19.6, "cagr": 3.1},
                    "CGM/Devices": {"share_pct": 10, "market_bn": 7.8, "cagr": 12.0},
                },
                "top_products_2023": ["Ozempic ($13.9B)", "Jardiance ($6.7B)", "Dexcom ($3.6B)", "FreeStyle Libre ($5.9B)"],
                "growth_drivers": ["Obesity/weight management expansion", "CV outcomes labels", "CGM adoption", "Biosimilar insulin pressure"],
            },
            "heart failure": {
                "global_2024_bn": 14.8,
                "cagr_pct": 8.2,
                "2030_projection_bn": 23.6,
                "key_segments": {
                    "HFrEF pharmacology": {"share_pct": 55, "market_bn": 8.1, "cagr": 7.0},
                    "HFpEF pharmacology": {"share_pct": 20, "market_bn": 3.0, "cagr": 15.0},
                    "Devices (CRT, ICD)": {"share_pct": 18, "market_bn": 2.7, "cagr": 4.5},
                    "Digital/remote monitoring": {"share_pct": 7, "market_bn": 1.0, "cagr": 22.0},
                },
                "top_products_2023": ["Entresto ($5.4B)", "Jardiance HF ($2.1B)", "Farxiga HF ($1.8B)", "Corlanor ($0.5B)"],
                "growth_drivers": ["HFpEF market opening (SGLT2i data)", "ARNI uptake", "Remote monitoring adoption", "Quadruple therapy guideline uptake"],
            },
        }

        # Select best matching area
        matched_data = None
        for key, data in market_data.items():
            if key in ta_lower:
                matched_data = data
                break

        if not matched_data:
            matched_data = {
                "global_2024_bn": 8.5,
                "cagr_pct": 7.0,
                "2030_projection_bn": 13.0,
                "key_segments": {"Primary indication": {"share_pct": 60, "market_bn": 5.1, "cagr": 7.0}},
                "growth_drivers": ["Unmet medical need", "Innovation", "Aging population"],
            }

        # Geography adjustment
        geo_multipliers = {"US": 0.42, "EU5": 0.30, "Japan": 0.10, "Asia Pacific": 0.12, "Global": 1.0, "ROW": 0.06}
        geo_mult = geo_multipliers.get(geography, 0.42)
        geo_market_bn = round(matched_data["global_2024_bn"] * geo_mult, 2)
        geo_2030_bn = round(matched_data["2030_projection_bn"] * geo_mult, 2)

        return {
            "therapeutic_area": therapeutic_area,
            "geography": geography,
            "market_size_2024_bn_usd": geo_market_bn,
            "market_size_2030_projection_bn_usd": geo_2030_bn,
            "global_market_2024_bn_usd": matched_data["global_2024_bn"],
            "cagr_2024_2030_pct": matched_data["cagr_pct"],
            "key_segments": matched_data["key_segments"],
            "top_marketed_products": matched_data.get("top_products_2023", []),
            "key_growth_drivers": matched_data.get("growth_drivers", []),
            "market_maturity": "Growth" if matched_data["cagr_pct"] > 8 else "Mature",
            "data_sources": [
                "EvaluatePharma World Preview 2024",
                "IQVIA Midas 2024 sales data",
                "GlobalData Pharma Intelligence",
                "Company annual reports and earnings calls",
            ],
        }

    def _identify_competitors(self, product_category: str, therapeutic_area: str) -> Dict[str, Any]:
        ta_lower = therapeutic_area.lower()
        cat_lower = product_category.lower()

        if "breast cancer" in ta_lower or "her2" in ta_lower:
            marketed = [
                {
                    "product": "Herceptin (trastuzumab)",
                    "company": "Roche/Genentech",
                    "mechanism": "Anti-HER2 monoclonal antibody",
                    "us_revenue_2023_bn": 1.2,
                    "market_share_pct": 18,
                    "label": "HER2+ BC (early and metastatic)",
                    "biosimilars": ["Herzuma", "Ogivri", "Kanjinti", "Trazimera"],
                    "differentiator": "Established backbone; SC formulation available",
                },
                {
                    "product": "Perjeta (pertuzumab)",
                    "company": "Roche/Genentech",
                    "mechanism": "Anti-HER2 (epitope II) monoclonal antibody",
                    "us_revenue_2023_bn": 2.1,
                    "market_share_pct": 22,
                    "label": "HER2+ mBC first-line; neoadjuvant",
                    "differentiator": "Dual HER2 blockade with trastuzumab (CLEOPATRA data)",
                },
                {
                    "product": "Kadcyla (T-DM1)",
                    "company": "Roche/Genentech",
                    "mechanism": "Antibody-Drug Conjugate (HER2 ADC, DM1 payload)",
                    "us_revenue_2023_bn": 2.0,
                    "market_share_pct": 15,
                    "label": "HER2+ mBC (2L); residual disease after neoadjuvant",
                    "differentiator": "ADC with established OS data",
                },
                {
                    "product": "Enhertu (T-DXd)",
                    "company": "AstraZeneca/Daiichi Sankyo",
                    "mechanism": "ADC (anti-HER2, DXd payload — topoisomerase I inhibitor)",
                    "us_revenue_2023_bn": 2.8,
                    "market_share_pct": 28,
                    "label": "HER2+ mBC (2L+); HER2-low BC",
                    "differentiator": "Best-in-class DAR 8; bystander effect; HER2-low label (DESTINY-Breast04)",
                    "growth": "Fastest growing HER2-targeted therapy",
                },
                {
                    "product": "Verzenio (abemaciclib)",
                    "company": "Eli Lilly",
                    "mechanism": "CDK4/6 inhibitor",
                    "us_revenue_2023_bn": 2.7,
                    "market_share_pct": 32,
                    "label": "HR+/HER2- advanced and early-stage high-risk BC",
                    "differentiator": "Only CDK4/6i with early-stage OS data (monarchE)",
                },
            ]
            pipeline = [
                {"product": "Datopotamab deruxtecan (Dato-DXd)", "company": "AstraZeneca/Daiichi Sankyo", "phase": "Phase III", "mechanism": "TROP2 ADC", "status": "Filed FDA (NSCLC); ongoing BC trials"},
                {"product": "HER3-DXd", "company": "Daiichi Sankyo/AstraZeneca", "phase": "Phase II", "mechanism": "Anti-HER3 ADC", "status": "Pivotal trial ongoing"},
                {"product": "ARX788", "company": "AmbrX/NovaRx", "phase": "Phase III", "mechanism": "Anti-HER2 ADC (AS269 payload)", "status": "China approval 2023; US/EU ongoing"},
                {"product": "Inavolisib + palbociclib + fulvestrant", "company": "Roche", "phase": "Phase III", "mechanism": "PI3K alpha inhibitor combination", "status": "INAVO120 trial positive"},
            ]
        else:
            marketed = [
                {"product": "Standard of care A", "company": "Major pharma company", "mechanism": "Class mechanism", "market_share_pct": 35, "differentiator": "Established efficacy, broad label"},
                {"product": "Standard of care B", "company": "Competitor company", "mechanism": "Alternative mechanism", "market_share_pct": 25, "differentiator": "Favorable safety profile"},
            ]
            pipeline = [
                {"product": "Pipeline asset X", "company": "Emerging biotech", "phase": "Phase II", "mechanism": "Novel mechanism", "status": "Enrollment ongoing"},
            ]

        return {
            "product_category": product_category,
            "therapeutic_area": therapeutic_area,
            "competitive_intensity": "High" if len(marketed) > 3 else "Moderate",
            "marketed_competitors": marketed,
            "pipeline_competitors": pipeline,
            "competitive_dynamics": {
                "market_concentration": "Concentrated — top 3 products hold >65% share",
                "pricing_pressure": "High (biosimilar competition for established agents)",
                "innovation_velocity": "High — multiple ADCs and targeted agents in pipeline",
                "generic_biosimilar_threat": "Significant for originator trastuzumab (>10 biosimilars approved)",
            },
            "differentiation_requirements": [
                "Superior clinical efficacy (OS data preferred)",
                "Novel mechanism or target (e.g., HER2-low, HER3)",
                "Improved tolerability vs. existing ADCs",
                "Companion diagnostic development",
                "SC formulation for patient convenience",
                "Combination data with established backbone",
            ],
        }

    def _assess_market_access(self, pathway: str, payer_landscape: str) -> Dict[str, Any]:
        landscape_lower = payer_landscape.lower()

        if "medicare" in landscape_lower or "part b" in landscape_lower:
            reimbursement_details = {
                "reimbursement_mechanism": "Medicare Part B (physician-administered biologics and devices)",
                "coding": "HCPCS J-code assignment required; CMS coverage determination",
                "payment_rate": "ASP + 6% for Part B drugs; DRG-based for inpatient devices",
                "coverage_policy": "CMS National Coverage Determination (NCD) or Local Coverage Determination (LCD)",
                "formulary": "Not applicable for Part B (medical benefit)",
                "prior_authorization": "Increasing requirement from Medicare Advantage plans",
                "inflation_reduction_act_impact": "Drug price negotiation for high-spend Medicare drugs — monitor eligibility",
            }
        elif "commercial" in landscape_lower:
            reimbursement_details = {
                "reimbursement_mechanism": "Commercial/Private payer — pharmacy or medical benefit depending on product type",
                "formulary_tier": "Specialty Tier 4–5 for high-cost biologics; $150–$500 copay typical",
                "prior_authorization": "PA required for most specialty oncology drugs; step therapy common",
                "rebate_dynamics": "PBM rebates averaging 45–55% off WAC for branded drugs",
                "copay_assistance": "Manufacturer copay programs reduce OOP to $0–$25/month; PBM exclusions apply",
                "reimbursement_timeline": "6–18 months post-launch for formulary positioning",
            }
        elif "nhs" in landscape_lower or "nice" in landscape_lower:
            reimbursement_details = {
                "reimbursement_mechanism": "NHS England via NICE Technology Appraisal",
                "hta_body": "NICE (National Institute for Health and Care Excellence)",
                "evidence_requirement": "Cost-effectiveness: ICER <£20,000–30,000/QALY (£50,000 for end-of-life)",
                "managed_access": "Cancer Drugs Fund (CDF) for promising but uncertain therapies",
                "appraisal_types": "Single Technology Appraisal (STA) — 12–18 months; NICE Highly Specialised Technologies",
                "pricing": "Confidential Patient Access Scheme (PAS) discounts negotiated with NHSE",
            }
        else:
            reimbursement_details = {
                "reimbursement_mechanism": "Multi-payer European system with country-by-country HTA",
                "hta_bodies": {"Germany": "IQWiG/G-BA (AMNOG)", "France": "HAS/CT (ASMR rating)", "Italy": "AIFA", "Spain": "GENESIS/CIPM"},
                "eu_hta_regulation": "EU HTA Regulation 2021/2282 — joint clinical assessment from 2025",
                "timeline": "12–24 months for national reimbursement decisions",
            }

        return {
            "pathway": pathway,
            "payer_landscape": payer_landscape,
            "reimbursement_details": reimbursement_details,
            "market_access_barriers": [
                "Evidence gap between regulatory approval and payer standards of evidence",
                "Cost-effectiveness threshold — ICER/QALY requirements",
                "Formulary placement and prior authorisation policies",
                "Real-world evidence requirements for outcomes-based contracts",
                "Reference pricing and international price referencing (IPR)",
                "Budget impact thresholds triggering additional negotiation",
            ],
            "strategic_recommendations": [
                "Engage payers in Phase III protocol design (outcomes that matter to payers)",
                "Develop economic model (cost-effectiveness and budget impact) pre-launch",
                "Generate RWE during Phase III and post-launch via registry",
                "Consider outcomes-based or risk-sharing contracts for premium pricing defence",
                "Ensure label captures differentiated claims (vs. SoC) to support premium",
                "Build patient advocacy partnerships to support formulary access",
                "Phase access strategy: academic centres first, then community",
            ],
            "timeline_to_reimbursement_months": {
                "US Commercial": 6,
                "US Medicare": 12,
                "NHS England (NICE)": 15,
                "Germany (AMNOG)": 12,
                "France (HAS)": 18,
                "EU multi-country": 24,
            }.get(payer_landscape, 12),
        }

    def _estimate_pricing_strategy(self, product_type: str, market_data: Dict[str, Any]) -> Dict[str, Any]:
        product_lower = product_type.lower()

        if "biologic" in product_lower or "oncology" in product_lower or "antibody" in product_lower or "adc" in product_lower:
            price_range = {"wac_per_year_usd": 150000, "range_low": 120000, "range_high": 250000}
            benchmarks = [
                {"product": "Enhertu (T-DXd)", "wac_per_year_usd": 188400, "indication": "HER2+ mBC"},
                {"product": "Trodelvy (sacituzumab govitecan)", "wac_per_year_usd": 253800, "indication": "TNBC/HR+HER2-"},
                {"product": "Verzenio (abemaciclib)", "wac_per_year_usd": 152400, "indication": "HR+ BC"},
                {"product": "Keytruda (pembrolizumab)", "wac_per_year_usd": 191000, "indication": "Multiple"},
            ]
        elif "device" in product_lower or "diagnostic" in product_lower:
            price_range = {"wac_per_year_usd": 15000, "range_low": 5000, "range_high": 50000}
            benchmarks = [
                {"product": "Dexcom G7 CGM", "wac_per_year_usd": 6000, "indication": "Diabetes monitoring"},
                {"product": "Abbott FreeStyle Libre 3", "wac_per_year_usd": 4800, "indication": "Diabetes monitoring"},
                {"product": "Watchman FLX (LAA closure)", "wac_per_procedure_usd": 8500, "indication": "AF/stroke prevention"},
            ]
        elif "digital" in product_lower or "software" in product_lower or "dtx" in product_lower:
            price_range = {"wac_per_year_usd": 1200, "range_low": 600, "range_high": 3600}
            benchmarks = [
                {"product": "Somryst (insomnia DTx)", "wac_per_year_usd": 899, "indication": "Chronic insomnia"},
                {"product": "EndeavorRx (ADHD DTx)", "wac_per_month_usd": 99, "indication": "Pediatric ADHD"},
                {"product": "Pear reSET (SUD DTx)", "wac_per_90_days_usd": 900, "indication": "Substance use disorder"},
            ]
        else:
            price_range = {"wac_per_year_usd": 50000, "range_low": 20000, "range_high": 100000}
            benchmarks = []

        return {
            "product_type": product_type,
            "recommended_pricing_strategy": "Value-based pricing anchored to clinical differentiation",
            "price_range": price_range,
            "comparable_benchmarks": benchmarks,
            "pricing_rationale": {
                "value_drivers": [
                    "Clinical efficacy improvement over standard of care",
                    "OS or PFS benefit magnitude",
                    "Patient quality of life improvement",
                    "Reduction in hospitalisations or subsequent treatments",
                    "Companion diagnostic / precision medicine premium",
                ],
                "value_detractors": [
                    "Existing generic/biosimilar alternatives",
                    "Narrow label limiting addressable population",
                    "Safety signals requiring monitoring",
                    "Head-to-head inferiority vs. SoC",
                ],
            },
            "pricing_scenarios": {
                "premium_scenario": {
                    "wac_per_year_usd": price_range["range_high"],
                    "conditions": "Superior OS data, novel mechanism, strong KOL endorsement",
                    "probability": "20%",
                },
                "base_scenario": {
                    "wac_per_year_usd": price_range["wac_per_year_usd"],
                    "conditions": "Competitive parity with clear differentiation",
                    "probability": "60%",
                },
                "conservative_scenario": {
                    "wac_per_year_usd": price_range["range_low"],
                    "conditions": "Intense competition, formulary access challenges",
                    "probability": "20%",
                },
            },
            "rebate_and_net_price": {
                "gross_to_net_spread_pct": "40–55% for commercial payers",
                "net_price_estimate_usd": int(price_range["wac_per_year_usd"] * 0.55),
                "note": "Net realised price highly variable by contract and geography",
            },
            "international_pricing": {
                "EU5_vs_US_pct": "40–65% of US WAC",
                "japan_vs_us_pct": "55–70% of US WAC",
                "ema_considerations": "Reference pricing — lowest EU country sets floor; confidential PAS discounts in UK",
            },
        }

    def _calculate_tam_sam_som(self, market_size: float, target_segment: str) -> Dict[str, Any]:
        # TAM = total market passed in
        tam = market_size

        # SAM = realistic fraction of TAM addressable by the product
        sam_fraction = 0.35
        sam = round(tam * sam_fraction, 1)

        # SOM = realistic market capture in 5 years
        som_fractions = {1: 0.01, 2: 0.03, 3: 0.06, 4: 0.09, 5: 0.12}
        som_by_year = {yr: round(sam * frac, 1) for yr, frac in som_fractions.items()}
        som_5yr = som_by_year[5]

        return {
            "target_segment": target_segment,
            "tam": {
                "value_million_usd": tam,
                "definition": "Total Addressable Market — all patients with the indication globally who could theoretically benefit",
                "methodology": "Prevalence × annual treatment cost × patient capture rate",
            },
            "sam": {
                "value_million_usd": sam,
                "definition": "Serviceable Addressable Market — patients in target geographies (US, EU5) accessible with the product label",
                "fraction_of_tam_pct": int(sam_fraction * 100),
                "assumptions": [
                    "US + EU5 represents ~72% of global pharma revenue",
                    "Label restrictions reduce eligible population by ~35%",
                    "Diagnosis rate and biomarker testing penetration",
                ],
            },
            "som": {
                "year_1_million_usd": som_by_year[1],
                "year_3_million_usd": som_by_year[3],
                "year_5_million_usd": som_5yr,
                "definition": "Serviceable Obtainable Market — realistic revenue capture given competition, launch ramp, and payer access",
                "assumptions": [
                    "Market entry as 2nd-3rd entrant in competitive field",
                    "Formulary access secured in Year 1–2",
                    "Sales force of 100–150 reps for launch",
                    "KOL adoption rate 15–20% in Year 1",
                    "Payer prior authorisation approval rate 75–85%",
                ],
                "year_5_market_share_pct": 12,
            },
            "peak_sales_estimate": {
                "year": 7,
                "value_million_usd": round(sam * 0.18, 1),
                "peak_market_share_pct": 18,
                "drivers": ["Full formulary access", "Phase IV evidence supporting label expansion", "Class effect education"],
            },
            "revenue_ramp_chart": som_by_year,
            "sensitivity_analysis": {
                "optimistic": {"som_5yr": round(som_5yr * 1.5, 1), "assumption": "First-in-class approval, superior OS data"},
                "base": {"som_5yr": som_5yr, "assumption": "Competitive entry with differentiation"},
                "conservative": {"som_5yr": round(som_5yr * 0.6, 1), "assumption": "Intense competition, payer restrictions"},
            },
        }

    # ------------------------------------------------------------------
    # Tool dispatcher
    # ------------------------------------------------------------------

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Any:
        dispatch = {
            "analyze_market_size": lambda inp: self._analyze_market_size(
                inp.get("therapeutic_area", "oncology"),
                inp.get("geography", "US"),
            ),
            "identify_competitors": lambda inp: self._identify_competitors(
                inp.get("product_category", "oncology drug"),
                inp.get("therapeutic_area", ""),
            ),
            "assess_market_access": lambda inp: self._assess_market_access(
                inp.get("pathway", "FDA NDA"),
                inp.get("payer_landscape", "US commercial"),
            ),
            "estimate_pricing_strategy": lambda inp: self._estimate_pricing_strategy(
                inp.get("product_type", "biologic oncology drug"),
                inp.get("market_data", {}),
            ),
            "calculate_tam_sam_som": lambda inp: self._calculate_tam_sam_som(
                float(inp.get("market_size", 1000)),
                inp.get("target_segment", ""),
            ),
        }

        handler = dispatch.get(tool_name)
        if handler is None:
            return {"error": f"Unknown tool: {tool_name}"}
        return handler(tool_input)
