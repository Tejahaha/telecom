from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
import schemas
import json
import numpy as np
from textblob import TextBlob

from services.classifier import predict_category, get_embedding, find_similar
from services.priority import assign_priority
from services.routing import route_department

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/complaints")
def create_complaint(
    complaint: schemas.ComplaintCreate,
    db: Session = Depends(get_db)
):

    # 1️⃣ Multi-label classification
    category = predict_category(complaint.complaint_text)
    
    # Fallback if no categories were predicted
    if not category:
        category = ["General"]

    # 2️⃣ Priority assignment
    priority = assign_priority(complaint.complaint_text, category)

    # 3️⃣ Routing (handle multiple categories safely)
    primary_category = category[0] if isinstance(category, list) and category else "General"
    department = route_department(primary_category)

    # 4️⃣ Sentiment Analysis
    blob = TextBlob(complaint.complaint_text)
    sentiment_score = round(blob.sentiment.polarity, 4)
    if sentiment_score < -0.3:
        sentiment_label = "ANGRY"
    elif sentiment_score < 0:
        sentiment_label = "FRUSTRATED"
    elif sentiment_score < 0.3:
        sentiment_label = "NEUTRAL"
    else:
        sentiment_label = "POSITIVE"

    # Auto-escalate angry customers
    if sentiment_label == "ANGRY":
        priority = "High"

    # 5️⃣ Generate embedding
    embedding = get_embedding(complaint.complaint_text)

    # 6️⃣ Fetch existing embeddings
    existing_complaints = db.query(models.Complaint).all()

    stored_embeddings = []
    stored_ids = []

    for c in existing_complaints:
        if c.embedding:
            stored_embeddings.append(json.loads(c.embedding))
            stored_ids.append(c.id)

    similarity_score_val = None

    # 7️⃣ Compute similarity if DB has data
    similar_ticket = None
    if stored_embeddings:
        similarities = find_similar(embedding, stored_embeddings)

        max_sim = max(similarities)
        max_index = similarities.index(max_sim)

        if max_sim > 0.6:  # similarity threshold (lowered for real-world paraphrased complaints)
            similarity_score_val = float(max_sim)
            similar_ticket = db.query(models.Complaint).filter(
                models.Complaint.id == stored_ids[max_index]
            ).first()

    # 8️⃣ Save new complaint
    db_complaint = models.Complaint(
        customer_id=complaint.customer_id,
        complaint_text=complaint.complaint_text,
        category=",".join(category) if isinstance(category, list) else category,
        priority=priority,
        department=department,
        embedding=json.dumps(embedding.tolist()),
        sentiment_score=sentiment_score,
        sentiment_label=sentiment_label,
    )

    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)

    # 9️⃣ Return enriched response
    return {
        "id": db_complaint.id,
        "category": db_complaint.category,
        "priority": db_complaint.priority,
        "department": db_complaint.department,
        "status": db_complaint.status,
        "sentiment_score": db_complaint.sentiment_score,
        "sentiment_label": db_complaint.sentiment_label,
        "similar_ticket": {
            "id": similar_ticket.id,
            "complaint_text": similar_ticket.complaint_text,
            "category": similar_ticket.category,
            "priority": similar_ticket.priority,
            "status": similar_ticket.status,
            "resolution_notes": similar_ticket.resolution_notes
        } if similar_ticket else None,
        "similarity_score": similarity_score_val,
    }


@app.get("/complaints")
def get_complaints(db: Session = Depends(get_db)):

    complaints = db.query(models.Complaint).all()

    result = []

    for c in complaints:
        duplicate_count = db.query(models.Complaint).filter(
            models.Complaint.merged_into == c.id
        ).count()

        result.append({
            "id": c.id,
            "customer_id": c.customer_id,
            "complaint_text": c.complaint_text,
            "category": c.category,
            "priority": c.priority,
            "department": c.department,
            "status": c.status,
            "merged_into": c.merged_into,
            "duplicate_count": duplicate_count,
            "sentiment_score": c.sentiment_score,
            "sentiment_label": c.sentiment_label,
            "resolution_notes": c.resolution_notes
        })

    return result


@app.patch("/complaints/{complaint_id}/status")
def update_status(complaint_id: int, status: str, db: Session = Depends(get_db)):
    complaint = db.query(models.Complaint).filter(
        models.Complaint.id == complaint_id
    ).first()

    if not complaint:
        return {"error": "Not found"}

    complaint.status = status

    # Cascade: if resolved, resolve all linked (merged) tickets too
    if status == "RESOLVED":
        linked = db.query(models.Complaint).filter(
            models.Complaint.merged_into == complaint_id
        ).all()
        for ticket in linked:
            ticket.status = "RESOLVED"

    db.commit()

    return {"message": "Updated"}


@app.patch("/complaints/{complaint_id}/resolve")
def resolve_complaint(complaint_id: int, resolution_notes: str, db: Session = Depends(get_db)):
    complaint = db.query(models.Complaint).filter(
        models.Complaint.id == complaint_id
    ).first()

    if not complaint:
        return {"error": "Not found"}

    complaint.status = "RESOLVED"
    complaint.resolution_notes = resolution_notes

    # Cascade: resolve all linked tickets
    linked = db.query(models.Complaint).filter(
        models.Complaint.merged_into == complaint_id
    ).all()
    for ticket in linked:
        ticket.status = "RESOLVED"

    db.commit()

    return {"message": "Resolved", "resolution_notes": resolution_notes}


@app.post("/complaints/{new_id}/merge/{target_id}")
def merge_complaints(new_id: int, target_id: int, db: Session = Depends(get_db)):
    new_ticket = db.query(models.Complaint).filter(models.Complaint.id == new_id).first()
    
    if not new_ticket:
        return {"error": "Ticket not found"}

    new_ticket.status = "MERGED"
    new_ticket.merged_into = target_id

    db.commit()

    return {"message": f"Merged into ticket {target_id}"}
