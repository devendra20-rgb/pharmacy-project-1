from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.database import db
from app.models import Order, OrderCreate, LoyaltyTransaction
from app.utils import get_current_user, get_next_token_number
from datetime import datetime, timezone
from bson import ObjectId

router = APIRouter(prefix="/orders")

@router.post("", response_model=Order)
async def create_order(order_data: OrderCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "student":
        raise HTTPException(status_code=403, detail="Only students can place orders")

    total = sum(item["price"] * item["quantity"] for item in order_data.items)
    token_num = await get_next_token_number(order_data.vendor_id)

    order = Order(
        student_id=current_user["user_id"],
        vendor_id=order_data.vendor_id,
        items=order_data.items,
        total_amount=total,
        token_number=token_num,
        special_instructions=order_data.special_instructions,
        order_type=order_data.order_type,
    )

    doc = order.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()

    await db.orders.insert_one(doc)

    points = int(total / 10)
    await db.users.update_one(
        {"_id": ObjectId(current_user["user_id"])},
        {"$inc": {"loyalty_points": points}},
    )

    loyalty_trans = LoyaltyTransaction(
        user_id=current_user["user_id"],
        points=points,
        type="earned",
        description=f"Order #{token_num}",
    )
    trans_doc = loyalty_trans.model_dump()
    trans_doc["created_at"] = trans_doc["created_at"].isoformat()
    await db.loyalty_transactions.insert_one(trans_doc)

    return order


@router.get("/my-orders", response_model=List[Order])
async def get_my_orders(current_user: dict = Depends(get_current_user)):
    query = {}
    if current_user["role"] == "student":
        query["student_id"] = current_user["user_id"]
    elif current_user["role"] == "vendor":
        vendor = await db.vendors.find_one({"user_id": current_user["user_id"]})
        if vendor:
            query["vendor_id"] = str(vendor["_id"])

    orders = await db.orders.find(query, {"_id": 0}).sort("created_at", -1).to_list(1000)
    for order in orders:
        if isinstance(order["created_at"], str):
            order["created_at"] = datetime.fromisoformat(order["created_at"])
        if isinstance(order["updated_at"], str):
            order["updated_at"] = datetime.fromisoformat(order["updated_at"])
    return orders


@router.put("/{order_id}/status")
async def update_order_status(order_id: str, status_update: dict, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["vendor", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    new_status = status_update.get("status")
    result = await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {"$set": {"status": new_status, "updated_at": datetime.now(timezone.utc).isoformat()}},
    )

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")

    return {"message": "Order status updated"}
