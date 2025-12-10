from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from app.database import db
from app.models import MenuItem, MenuItemCreate
from app.utils import get_current_user
from datetime import datetime
from bson import ObjectId

router = APIRouter(prefix="/menu")

@router.post("", response_model=MenuItem)
async def create_menu_item(item_data: MenuItemCreate, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["vendor", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    vendor = await db.vendors.find_one({"user_id": current_user["user_id"]})
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor profile not found")

    # ✅ Convert ObjectId to str before passing to model
    item = MenuItem(vendor_id=str(vendor["_id"]), **item_data.model_dump())
    doc = item.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.menu_items.insert_one(doc)

    return item


@router.get("", response_model=List[MenuItem])
async def get_menu(vendor_id: Optional[str] = None):
    query = {"is_available": True}
    if vendor_id:
        query["vendor_id"] = vendor_id

    items = await db.menu_items.find(query, {"_id": 0}).to_list(1000)
    for item in items:
        if isinstance(item["created_at"], str):
            item["created_at"] = datetime.fromisoformat(item["created_at"])
    return items


@router.get("/vendor/{vendor_id}", response_model=List[MenuItem])
async def get_vendor_menu(vendor_id: str):
    items = await db.menu_items.find({"vendor_id": vendor_id}, {"_id": 0}).to_list(1000)
    for item in items:
        if isinstance(item["created_at"], str):
            item["created_at"] = datetime.fromisoformat(item["created_at"])
    return items


@router.put("/{item_id}")
async def update_menu_item(item_id: str, updates: dict, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["vendor", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    # ✅ Change id → _id
    result = await db.menu_items.update_one({"_id": ObjectId(item_id)}, {"$set": updates})
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Updated successfully"}


@router.delete("/{item_id}")
async def delete_menu_item(item_id: str, current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in ["vendor", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    result = await db.menu_items.delete_one({"_id": ObjectId(item_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Deleted successfully"}
