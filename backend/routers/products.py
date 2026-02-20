from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
from models.product import Product, ProductCreate, ProductUpdate, ProductResponse
from models.workflow import Workflow, WorkflowResponse
from models.agent_conversation import AgentConversation, ConversationResponse
from models.document import Document, DocumentResponse

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/stats/summary")
def get_stats_summary(db: Session = Depends(get_db)):
    total = db.query(Product).count()

    by_stage = {}
    stage_results = db.query(Product.stage, func.count(Product.id)).group_by(Product.stage).all()
    for stage, count in stage_results:
        by_stage[stage or "Unknown"] = count

    by_risk = {}
    risk_results = db.query(Product.risk_level, func.count(Product.id)).group_by(Product.risk_level).all()
    for risk, count in risk_results:
        by_risk[risk or "Unknown"] = count

    by_category = {}
    cat_results = db.query(Product.category, func.count(Product.id)).group_by(Product.category).all()
    for cat, count in cat_results:
        by_category[cat or "Unknown"] = count

    return {
        "total_products": total,
        "by_stage": by_stage,
        "by_risk_level": by_risk,
        "by_category": by_category,
    }


@router.get("/", response_model=List[ProductResponse])
def list_products(
    category: Optional[str] = Query(None),
    stage: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Product)
    if category:
        query = query.filter(Product.category == category)
    if stage:
        query = query.filter(Product.stage == stage)
    if risk_level:
        query = query.filter(Product.risk_level == risk_level)
    return query.order_by(Product.created_at.desc()).all()


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()


@router.get("/{product_id}/workflows", response_model=List[WorkflowResponse])
def get_product_workflows(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db.query(Workflow).filter(Workflow.product_id == product_id).all()


@router.get("/{product_id}/conversations", response_model=List[ConversationResponse])
def get_product_conversations(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db.query(AgentConversation).filter(AgentConversation.product_id == product_id).all()


@router.get("/{product_id}/documents", response_model=List[DocumentResponse])
def get_product_documents(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return db.query(Document).filter(Document.product_id == product_id).all()
