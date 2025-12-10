from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.database import db
from app.models import Vendor, VendorCreate
from app.utils import get_current_user
from datetime import datetime

router = APIRouter(prefix="/vendors")

@router.post("", response_model=Vendor)
async def create_vendor(vendor_data: VendorCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] not in ['vendor', 'admin']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    vendor = Vendor(user_id=current_user['user_id'], **vendor_data.model_dump())
    doc = vendor.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.vendors.insert_one(doc)
    return vendor

@router.get("", response_model=List[Vendor])
async def get_vendors():
    vendors = await db.vendors.find({}, {"_id": 0}).to_list(1000)
    for v in vendors:
        if isinstance(v['created_at'], str):
            v['created_at'] = datetime.fromisoformat(v['created_at'])
    return vendors

@router.get("/my-vendor")
async def get_my_vendor(current_user: dict = Depends(get_current_user)):
    vendor = await db.vendors.find_one({"user_id": current_user['user_id']}, {"_id": 0})
    if not vendor:
        return None
    if isinstance(vendor['created_at'], str):
        vendor['created_at'] = datetime.fromisoformat(vendor['created_at'])
    return Vendor(**vendor)
