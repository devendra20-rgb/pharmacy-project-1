from fastapi import APIRouter, HTTPException, Depends
from app.database import db
from app.utils import get_current_user

router = APIRouter(prefix="/analytics")

@router.get("/vendor-dashboard")
async def vendor_dashboard(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'vendor':
        raise HTTPException(status_code=403, detail="Vendor access only")
    
    vendor = await db.vendors.find_one({"user_id": current_user['user_id']})
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    orders = await db.orders.find({"vendor_id": vendor['id']}, {"_id": 0}).to_list(1000)
    total_orders = len(orders)
    total_revenue = sum(o.get('total_amount', 0) for o in orders)
    completed_orders = len([o for o in orders if o.get('status') == 'completed'])
    
    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "completed_orders": completed_orders,
        "pending_orders": len([o for o in orders if o.get('status') in ['pending', 'accepted', 'preparing']]),
        "rating": vendor.get('rating', 0.0)
    }

@router.get("/admin-dashboard")
async def admin_dashboard(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Admin access only")
    
    total_vendors = await db.vendors.count_documents({})
    total_students = await db.users.count_documents({"role": "student"})
    total_orders = await db.orders.count_documents({})
    orders = await db.orders.find({}, {"_id": 0}).to_list(10000)
    total_revenue = sum(o.get('total_amount', 0) for o in orders)
    
    return {
        "total_vendors": total_vendors,
        "total_students": total_students,
        "total_orders": total_orders,
        "total_revenue": total_revenue
    }
