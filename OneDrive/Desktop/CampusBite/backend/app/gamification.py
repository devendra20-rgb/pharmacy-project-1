from fastapi import APIRouter, Depends
from typing import List
from app.database import db
from app.models import User
from app.utils import get_current_user

router = APIRouter(prefix="/gamification")

@router.get("/leaderboard")
async def get_leaderboard():
    users = await db.users.find({"role": "student"}, {"_id": 0, "password": 0}).sort("loyalty_points", -1).limit(10).to_list(10)
    for u in users:
        if isinstance(u.get('created_at'), str):
            try:
                u['created_at'] = datetime.fromisoformat(u['created_at'])
            except Exception:
                pass
    return users

@router.get("/my-points")
async def get_my_points(current_user: dict = Depends(get_current_user)):
    user = await db.users.find_one({"id": current_user['user_id']}, {"_id": 0})
    transactions = await db.loyalty_transactions.find({"user_id": current_user['user_id']}, {"_id": 0}).to_list(100)
    for t in transactions:
        if isinstance(t.get('created_at'), str):
            try:
                t['created_at'] = datetime.fromisoformat(t['created_at'])
            except Exception:
                pass
    return {
        "points": user.get('loyalty_points', 0),
        "transactions": transactions
    }
