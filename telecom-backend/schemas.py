from pydantic import BaseModel

class ComplaintCreate(BaseModel):
    customer_id: str
    complaint_text: str

class ComplaintResponse(BaseModel):
    id: int
    category: str
    priority: str
    department: str
    status: str
