from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.database import db
from app.models import Feedback, FeedbackCreate
from app.utils import get_current_user
from datetime import datetime
from bson import ObjectId

router = APIRouter(prefix="/feedback")

@router.post("", response_model=Feedback)
async def submit_feedback(feedback_data: FeedbackCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Only students can submit feedback")

    feedback = Feedback(student_id=current_user["user_id"], **feedback_data.model_dump())
    doc = feedback.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()

    await db.feedback.insert_one(doc)

    feedbacks = await db.feedback.find({"vendor_id": feedback_data.vendor_id}, {"_id": 0}).to_list(1000)
    avg_rating = sum(f["rating"] for f in feedbacks) / len(feedbacks) if feedbacks else 0.0

    await db.vendors.update_one(
        {"_id": ObjectId(feedback_data.vendor_id)},
        {"$set": {"rating": avg_rating}},
    )

    return feedback


@router.get("/vendor/{vendor_id}", response_model=List[Feedback])
async def get_vendor_feedback(vendor_id: str):
    feedbacks = await db.feedback.find({"vendor_id": vendor_id}, {"_id": 0}).to_list(1000)
    for f in feedbacks:
        if isinstance(f["created_at"], str):
            f["created_at"] = datetime.fromisoformat(f["created_at"])
    return feedbacks
