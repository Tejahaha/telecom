from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from database import Base
from datetime import datetime

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(50))
    complaint_text = Column(Text)
    category = Column(String(255))
    priority = Column(String(20))
    department = Column(String(50))
    status = Column(String(20), default="OPEN")

    embedding = Column(Text, nullable=True)
    merged_into = Column(Integer, nullable=True)

    # NEW FIELDS
    sentiment_score = Column(Float, nullable=True)
    sentiment_label = Column(String(20), nullable=True)
    resolution_notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
