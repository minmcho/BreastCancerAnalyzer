from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models.product import Product

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)) -> Dict[str, Any]:
    total_products = db.query(Product).count()

    by_stage = {}
    for stage, count in db.query(Product.stage, func.count(Product.id)).group_by(Product.stage).all():
        by_stage[stage or "Unknown"] = count

    by_category = {}
    for cat, count in db.query(Product.category, func.count(Product.id)).group_by(Product.category).all():
        by_category[cat or "Unknown"] = count

    by_risk = {}
    for risk, count in db.query(Product.risk_level, func.count(Product.id)).group_by(Product.risk_level).all():
        by_risk[risk or "Unknown"] = count

    by_regulatory_pathway = {}
    for pathway, count in db.query(Product.regulatory_pathway, func.count(Product.id)).group_by(Product.regulatory_pathway).all():
        by_regulatory_pathway[pathway or "Unknown"] = count

    avg_risk_score = db.query(func.avg(Product.risk_score)).scalar() or 0.0
    total_budget = db.query(func.sum(Product.budget_million)).scalar() or 0.0
    total_team_size = db.query(func.sum(Product.team_size)).scalar() or 0

    return {
        "total_products": total_products,
        "by_stage": by_stage,
        "by_category": by_category,
        "by_risk": by_risk,
        "by_regulatory_pathway": by_regulatory_pathway,
        "avg_risk_score": round(float(avg_risk_score), 2),
        "total_budget": round(float(total_budget), 2),
        "total_team_size": int(total_team_size),
    }


@router.get("/pipeline")
def get_pipeline(db: Session = Depends(get_db)) -> Dict[str, Any]:
    stage_order = [
        "Research",
        "Preclinical",
        "Clinical Trial",
        "Regulatory Review",
        "Approved",
        "Market",
    ]

    pipeline = []
    for stage in stage_order:
        products = (
            db.query(Product)
            .filter(Product.stage == stage)
            .order_by(Product.priority.desc())
            .all()
        )
        pipeline.append({
            "stage": stage,
            "count": len(products),
            "products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "category": p.category,
                    "risk_level": p.risk_level,
                    "risk_score": p.risk_score,
                    "lead_researcher": p.lead_researcher,
                    "budget_million": p.budget_million,
                }
                for p in products
            ],
        })

    return {"pipeline": pipeline, "total_stages": len(stage_order)}


@router.get("/risk-matrix")
def get_risk_matrix(db: Session = Depends(get_db)) -> Dict[str, Any]:
    products = (
        db.query(Product)
        .filter(Product.risk_score.isnot(None))
        .order_by(Product.risk_score.desc())
        .all()
    )

    risk_buckets: Dict[str, List[Dict]] = {
        "Critical": [],
        "High": [],
        "Medium": [],
        "Low": [],
    }

    for p in products:
        entry = {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "stage": p.stage,
            "risk_level": p.risk_level,
            "risk_score": p.risk_score,
            "regulatory_pathway": p.regulatory_pathway,
            "therapeutic_area": p.therapeutic_area,
            "budget_million": p.budget_million,
        }
        bucket = p.risk_level or "Unknown"
        if bucket in risk_buckets:
            risk_buckets[bucket].append(entry)
        else:
            risk_buckets.setdefault(bucket, []).append(entry)

    return {
        "risk_matrix": risk_buckets,
        "total_assessed": len(products),
        "summary": {level: len(items) for level, items in risk_buckets.items()},
    }
