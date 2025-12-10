# from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from dotenv import load_dotenv
# from starlette.middleware.cors import CORSMiddleware
# from motor.motor_asyncio import AsyncIOMotorClient
# import os
# import logging
# from pathlib import Path
# from pydantic import BaseModel, Field, ConfigDict, EmailStr
# from typing import List, Optional, Dict
# import uuid
# from datetime import datetime, timezone, timedelta
# import bcrypt
# import jwt
# import google.generativeai as genai
# import asyncio

# # Initialize Gemini client (using your API key from .env)
# genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))

# ROOT_DIR = Path(__file__).parent
# load_dotenv(ROOT_DIR / '.env')

# # MongoDB connection
# mongo_url = os.environ['MONGO_URL']
# client = AsyncIOMotorClient(mongo_url)
# db = client[os.environ['DB_NAME']]

# # JWT Configuration
# JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key')
# JWT_ALGORITHM = "HS256"
# JWT_EXPIRATION_HOURS = 72

# # Create the main app
# app = FastAPI()
# api_router = APIRouter(prefix="/api")
# security = HTTPBearer()

# @app.get("/")
# def home():
#     return {"message": "Server is running!"}

# # ==================== MODELS ====================

# class User(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     email: EmailStr
#     name: str
#     role: str  # student, vendor, admin
#     phone: Optional[str] = None
#     loyalty_points: int = 0
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class UserRegister(BaseModel):
#     email: EmailStr
#     password: str
#     name: str
#     role: str
#     phone: Optional[str] = None

# class UserLogin(BaseModel):
#     email: EmailStr
#     password: str

# class MenuItem(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     vendor_id: str
#     name: str
#     description: str
#     price: float
#     category: str  # breakfast, lunch, dinner, snacks, beverages
#     image_url: Optional[str] = None
#     is_available: bool = True
#     preparation_time: int = 10  # minutes
#     tags: List[str] = []
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class MenuItemCreate(BaseModel):
#     name: str
#     description: str
#     price: float
#     category: str
#     image_url: Optional[str] = None
#     is_available: bool = True
#     preparation_time: int = 10
#     tags: List[str] = []

# class Order(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     student_id: str
#     vendor_id: str
#     items: List[Dict]  # [{menu_item_id, name, quantity, price}]
#     total_amount: float
#     status: str = "pending"  # pending, accepted, preparing, ready, completed, cancelled
#     token_number: Optional[int] = None
#     special_instructions: Optional[str] = None
#     order_type: str = "pickup"  # pickup, dine-in
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
#     updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class OrderCreate(BaseModel):
#     vendor_id: str
#     items: List[Dict]
#     special_instructions: Optional[str] = None
#     order_type: str = "pickup"

# class Vendor(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     user_id: str
#     cafeteria_name: str
#     description: Optional[str] = None
#     operating_hours: str = "9:00 AM - 9:00 PM"
#     rating: float = 0.0
#     total_orders: int = 0
#     image_url: Optional[str] = None
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class VendorCreate(BaseModel):
#     cafeteria_name: str
#     description: Optional[str] = None
#     operating_hours: str = "9:00 AM - 9:00 PM"
#     image_url: Optional[str] = None

# class Feedback(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     order_id: str
#     student_id: str
#     vendor_id: str
#     rating: int  # 1-5
#     comment: Optional[str] = None
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# class FeedbackCreate(BaseModel):
#     order_id: str
#     vendor_id: str
#     rating: int
#     comment: Optional[str] = None

# class LoyaltyTransaction(BaseModel):
#     model_config = ConfigDict(extra="ignore")
#     id: str = Field(default_factory=lambda: str(uuid.uuid4()))
#     user_id: str
#     points: int
#     type: str  # earned, redeemed
#     description: str
#     created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# # ==================== HELPER FUNCTIONS ====================

# def hash_password(password: str) -> str:
#     return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

# def verify_password(password: str, hashed: str) -> bool:
#     return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

# def create_jwt_token(user_id: str, email: str, role: str) -> str:
#     expiration = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
#     payload = {
#         "user_id": user_id,
#         "email": email,
#         "role": role,
#         "exp": expiration
#     }
#     return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

# async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
#     try:
#         token = credentials.credentials
#         payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
#         return payload
#     except Exception as e:
#         raise HTTPException(status_code=401, detail="Invalid or expired token")

# async def get_next_token_number(vendor_id: str) -> int:
#     # Get today's orders count for this vendor
#     today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
#     count = await db.orders.count_documents({
#         "vendor_id": vendor_id,
#         "created_at": {"$gte": today_start.isoformat()}
#     })
#     return count + 1

# # ==================== AUTH ROUTES ====================

# @api_router.post("/auth/register")
# async def register(user_data: UserRegister):
#     # Check if user exists
#     existing = await db.users.find_one({"email": user_data.email})
#     if existing:
#         raise HTTPException(status_code=400, detail="Email already registered")
    
#     # Hash password and create user
#     hashed_pw = hash_password(user_data.password)
#     user_dict = user_data.model_dump(exclude={"password"})
#     user = User(**user_dict)
    
#     doc = user.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
#     doc['password'] = hashed_pw
    
#     await db.users.insert_one(doc)
    
#     # Create JWT token
#     token = create_jwt_token(user.id, user.email, user.role)
    
#     return {"user": user, "token": token}

# @api_router.post("/auth/login")
# async def login(credentials: UserLogin):
#     user_doc = await db.users.find_one({"email": credentials.email})
#     if not user_doc or not verify_password(credentials.password, user_doc['password']):
#         raise HTTPException(status_code=401, detail="Invalid credentials")
    
#     # Convert datetime
#     if isinstance(user_doc['created_at'], str):
#         user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
#     user = User(**{k: v for k, v in user_doc.items() if k != 'password'})
#     token = create_jwt_token(user.id, user.email, user.role)
    
#     return {"user": user, "token": token}

# @api_router.get("/auth/me")
# async def get_me(current_user: dict = Depends(get_current_user)):
#     user_doc = await db.users.find_one({"id": current_user['user_id']}, {"_id": 0, "password": 0})
#     if not user_doc:
#         raise HTTPException(status_code=404, detail="User not found")
    
#     if isinstance(user_doc['created_at'], str):
#         user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
#     return User(**user_doc)

# # ==================== VENDOR ROUTES ====================

# @api_router.post("/vendors", response_model=Vendor)
# async def create_vendor(vendor_data: VendorCreate, current_user: dict = Depends(get_current_user)):
#     if current_user['role'] not in ['vendor', 'admin']:
#         raise HTTPException(status_code=403, detail="Not authorized")
    
#     vendor = Vendor(user_id=current_user['user_id'], **vendor_data.model_dump())
#     doc = vendor.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
    
#     await db.vendors.insert_one(doc)
#     return vendor

# @api_router.get("/vendors", response_model=List[Vendor])
# async def get_vendors():
#     vendors = await db.vendors.find({}, {"_id": 0}).to_list(1000)
#     for v in vendors:
#         if isinstance(v['created_at'], str):
#             v['created_at'] = datetime.fromisoformat(v['created_at'])
#     return vendors

# @api_router.get("/vendors/my-vendor")
# async def get_my_vendor(current_user: dict = Depends(get_current_user)):
#     vendor = await db.vendors.find_one({"user_id": current_user['user_id']}, {"_id": 0})
#     if not vendor:
#         return None
#     if isinstance(vendor['created_at'], str):
#         vendor['created_at'] = datetime.fromisoformat(vendor['created_at'])
#     return Vendor(**vendor)

# # ==================== MENU ROUTES ====================

# @api_router.post("/menu", response_model=MenuItem)
# async def create_menu_item(item_data: MenuItemCreate, current_user: dict = Depends(get_current_user)):
#     if current_user['role'] not in ['vendor', 'admin']:
#         raise HTTPException(status_code=403, detail="Not authorized")
    
#     # Get vendor
#     vendor = await db.vendors.find_one({"user_id": current_user['user_id']})
#     if not vendor:
#         raise HTTPException(status_code=404, detail="Vendor profile not found")
    
#     item = MenuItem(vendor_id=vendor['id'], **item_data.model_dump())
#     doc = item.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
    
#     await db.menu_items.insert_one(doc)
#     return item

# @api_router.get("/menu", response_model=List[MenuItem])
# async def get_menu(vendor_id: Optional[str] = None):
#     query = {"is_available": True}
#     if vendor_id:
#         query["vendor_id"] = vendor_id
    
#     items = await db.menu_items.find(query, {"_id": 0}).to_list(1000)
#     for item in items:
#         if isinstance(item['created_at'], str):
#             item['created_at'] = datetime.fromisoformat(item['created_at'])
#     return items

# @api_router.get("/menu/vendor/{vendor_id}", response_model=List[MenuItem])
# async def get_vendor_menu(vendor_id: str):
#     items = await db.menu_items.find({"vendor_id": vendor_id}, {"_id": 0}).to_list(1000)
#     for item in items:
#         if isinstance(item['created_at'], str):
#             item['created_at'] = datetime.fromisoformat(item['created_at'])
#     return items

# @api_router.put("/menu/{item_id}")
# async def update_menu_item(item_id: str, updates: dict, current_user: dict = Depends(get_current_user)):
#     if current_user['role'] not in ['vendor', 'admin']:
#         raise HTTPException(status_code=403, detail="Not authorized")
    
#     result = await db.menu_items.update_one({"id": item_id}, {"$set": updates})
#     if result.modified_count == 0:
#         raise HTTPException(status_code=404, detail="Item not found")
#     return {"message": "Updated successfully"}

# @api_router.delete("/menu/{item_id}")
# async def delete_menu_item(item_id: str, current_user: dict = Depends(get_current_user)):
#     if current_user['role'] not in ['vendor', 'admin']:
#         raise HTTPException(status_code=403, detail="Not authorized")
    
#     result = await db.menu_items.delete_one({"id": item_id})
#     if result.deleted_count == 0:
#         raise HTTPException(status_code=404, detail="Item not found")
#     return {"message": "Deleted successfully"}

# # ==================== ORDER ROUTES ====================

# @api_router.post("/orders", response_model=Order)
# async def create_order(order_data: OrderCreate, current_user: dict = Depends(get_current_user)):
#     if current_user['role'] != 'student':
#         raise HTTPException(status_code=403, detail="Only students can place orders")
    
#     # Calculate total
#     total = sum(item['price'] * item['quantity'] for item in order_data.items)
    
#     # Get token number
#     token_num = await get_next_token_number(order_data.vendor_id)
    
#     order = Order(
#         student_id=current_user['user_id'],
#         vendor_id=order_data.vendor_id,
#         items=order_data.items,
#         total_amount=total,
#         token_number=token_num,
#         special_instructions=order_data.special_instructions,
#         order_type=order_data.order_type
#     )
    
#     doc = order.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
#     doc['updated_at'] = doc['updated_at'].isoformat()
    
#     await db.orders.insert_one(doc)
    
#     # Award loyalty points (1 point per 10 rupees)
#     points = int(total / 10)
#     await db.users.update_one(
#         {"id": current_user['user_id']},
#         {"$inc": {"loyalty_points": points}}
#     )
    
#     # Log loyalty transaction
#     loyalty_trans = LoyaltyTransaction(
#         user_id=current_user['user_id'],
#         points=points,
#         type="earned",
#         description=f"Order #{token_num}"
#     )
#     trans_doc = loyalty_trans.model_dump()
#     trans_doc['created_at'] = trans_doc['created_at'].isoformat()
#     await db.loyalty_transactions.insert_one(trans_doc)
    
#     return order

# @api_router.get("/orders/my-orders", response_model=List[Order])
# async def get_my_orders(current_user: dict = Depends(get_current_user)):
#     query = {}
#     if current_user['role'] == 'student':
#         query['student_id'] = current_user['user_id']
#     elif current_user['role'] == 'vendor':
#         vendor = await db.vendors.find_one({"user_id": current_user['user_id']})
#         if vendor:
#             query['vendor_id'] = vendor['id']
    
#     orders = await db.orders.find(query, {"_id": 0}).sort("created_at", -1).to_list(1000)
#     for order in orders:
#         if isinstance(order['created_at'], str):
#             order['created_at'] = datetime.fromisoformat(order['created_at'])
#         if isinstance(order['updated_at'], str):
#             order['updated_at'] = datetime.fromisoformat(order['updated_at'])
#     return orders

# @api_router.put("/orders/{order_id}/status")
# async def update_order_status(order_id: str, status_update: dict, current_user: dict = Depends(get_current_user)):
#     if current_user['role'] not in ['vendor', 'admin']:
#         raise HTTPException(status_code=403, detail="Not authorized")
    
#     new_status = status_update.get('status')
#     result = await db.orders.update_one(
#         {"id": order_id},
#         {"$set": {"status": new_status, "updated_at": datetime.now(timezone.utc).isoformat()}}
#     )
    
#     if result.modified_count == 0:
#         raise HTTPException(status_code=404, detail="Order not found")
    
#     return {"message": "Order status updated"}

# # ==================== FEEDBACK ROUTES ====================

# @api_router.post("/feedback", response_model=Feedback)
# async def submit_feedback(feedback_data: FeedbackCreate, current_user: dict = Depends(get_current_user)):
#     if current_user['role'] != 'student':
#         raise HTTPException(status_code=403, detail="Only students can submit feedback")
    
#     feedback = Feedback(student_id=current_user['user_id'], **feedback_data.model_dump())
#     doc = feedback.model_dump()
#     doc['created_at'] = doc['created_at'].isoformat()
    
#     await db.feedback.insert_one(doc)
    
#     # Update vendor rating
#     feedbacks = await db.feedback.find({"vendor_id": feedback_data.vendor_id}, {"_id": 0}).to_list(1000)
#     avg_rating = sum(f['rating'] for f in feedbacks) / len(feedbacks)
#     await db.vendors.update_one({"id": feedback_data.vendor_id}, {"$set": {"rating": avg_rating}})
    
#     return feedback

# @api_router.get("/feedback/vendor/{vendor_id}", response_model=List[Feedback])
# async def get_vendor_feedback(vendor_id: str):
#     feedbacks = await db.feedback.find({"vendor_id": vendor_id}, {"_id": 0}).to_list(1000)
#     for f in feedbacks:
#         if isinstance(f['created_at'], str):
#             f['created_at'] = datetime.fromisoformat(f['created_at'])
#     return feedbacks

# # ==================== GAMIFICATION ROUTES ====================

# @api_router.get("/gamification/leaderboard")
# async def get_leaderboard():
#     users = await db.users.find({"role": "student"}, {"_id": 0, "password": 0}).sort("loyalty_points", -1).limit(10).to_list(10)
#     for u in users:
#         if isinstance(u['created_at'], str):
#             u['created_at'] = datetime.fromisoformat(u['created_at'])
#     return users

# @api_router.get("/gamification/my-points")
# async def get_my_points(current_user: dict = Depends(get_current_user)):
#     user = await db.users.find_one({"id": current_user['user_id']}, {"_id": 0})
#     transactions = await db.loyalty_transactions.find({"user_id": current_user['user_id']}, {"_id": 0}).to_list(100)
#     for t in transactions:
#         if isinstance(t['created_at'], str):
#             t['created_at'] = datetime.fromisoformat(t['created_at'])
    
#     return {
#         "points": user.get('loyalty_points', 0),
#         "transactions": transactions
#     }

# # ==================== ANALYTICS ROUTES ====================

# @api_router.get("/analytics/vendor-dashboard")
# async def vendor_dashboard(current_user: dict = Depends(get_current_user)):
#     if current_user['role'] != 'vendor':
#         raise HTTPException(status_code=403, detail="Vendor access only")
    
#     vendor = await db.vendors.find_one({"user_id": current_user['user_id']})
#     if not vendor:
#         raise HTTPException(status_code=404, detail="Vendor not found")
    
#     # Get orders
#     orders = await db.orders.find({"vendor_id": vendor['id']}, {"_id": 0}).to_list(1000)
    
#     total_orders = len(orders)
#     total_revenue = sum(o['total_amount'] for o in orders)
#     completed_orders = len([o for o in orders if o['status'] == 'completed'])
    
#     # Top items
#     item_counts = {}
#     for order in orders:
#         for item in order['items']:
#             item_id = item.get('menu_item_id', item.get('name'))
#             item_counts[item_id] = item_counts.get(item_id, 0) + item['quantity']
    
#     return {
#         "total_orders": total_orders,
#         "total_revenue": total_revenue,
#         "completed_orders": completed_orders,
#         "pending_orders": len([o for o in orders if o['status'] in ['pending', 'accepted', 'preparing']]),
#         "rating": vendor.get('rating', 0.0)
#     }

# @api_router.get("/analytics/admin-dashboard")
# async def admin_dashboard(current_user: dict = Depends(get_current_user)):
#     if current_user['role'] != 'admin':
#         raise HTTPException(status_code=403, detail="Admin access only")
    
#     total_vendors = await db.vendors.count_documents({})
#     total_students = await db.users.count_documents({"role": "student"})
#     total_orders = await db.orders.count_documents({})
    
#     orders = await db.orders.find({}, {"_id": 0}).to_list(10000)
#     total_revenue = sum(o['total_amount'] for o in orders)
    
#     return {
#         "total_vendors": total_vendors,
#         "total_students": total_students,
#         "total_orders": total_orders,
#         "total_revenue": total_revenue
#     }

# # ==================== AI RECOMMENDATIONS ====================

# @api_router.get("/ai/recommendations")
# async def get_ai_recommendations(current_user: dict = Depends(get_current_user)):
#     """
#     Generate personalized food recommendations using Google Gemini
#     based on user's past orders and available menu items.
#     """
#     try:
#         # Fetch user’s past orders and available menu items
#         orders = await db.orders.find({"student_id": current_user["user_id"]}, {"_id": 0}).limit(10).to_list(10)
#         menu_items = await db.menu_items.find({"is_available": True}, {"_id": 0}).to_list(100)

#         # Build context
#         past_orders_text = ", ".join([
#             ", ".join([item["name"] for item in order["items"]])
#             for order in orders[:5]
#         ]) if orders else "No past orders"

#         menu_text = ", ".join([item["name"] for item in menu_items[:20]])

#         # Time-based context
#         current_hour = datetime.now().hour
#         time_context = "breakfast" if current_hour < 11 else "lunch" if current_hour < 16 else "dinner/snacks"

#         # Create prompt
#         prompt = f"""
#         You are a helpful and intelligent campus cafeteria assistant.
#         Recommend 3–4 food items for the user based on the following:
#         - Current time of day: {time_context}
#         - User's previous orders: {past_orders_text}
#         - Available menu: {menu_text}

#         Return only a comma-separated list of food items, nothing else.
#         """

#         # Call Gemini model
#         model = genai.GenerativeModel("gemini-1.5-flash")
#         response = model.generate_content(prompt)

#         ai_text = response.text.strip()
#         recommended_items = [item.strip() for item in ai_text.split(",")]

#         return {
#             "recommendations": recommended_items,
#             "context": time_context
#         }

#     except Exception as e:
#         logging.error(f"Gemini AI recommendation error: {e}")
#         popular_items = await db.menu_items.find({"is_available": True}, {"_id": 0}).limit(4).to_list(4)
#         return {
#             "recommendations": [item["name"] for item in popular_items],
#             "context": "popular"
#         }


# @api_router.get("/ai/weather-recommendations")
# async def weather_recommendations():
#     """
#     Simple simulated weather-based recommendations 
#     (you can replace with a real weather API later)
#     """
#     try:
#         # Simulated weather — replace later with OpenWeatherMap if needed
#         weather_condition = "sunny"

#         weather_map = {
#             "rainy": ["Hot Coffee", "Soup", "Pakoras", "Tea"],
#             "sunny": ["Cold Coffee", "Ice Cream", "Fresh Juice", "Salad"],
#             "cold": ["Hot Chocolate", "Soup", "Noodles", "Tea"]
#         }

#         recommendations = weather_map.get(weather_condition, weather_map["sunny"])

#         return {
#             "weather": weather_condition,
#             "recommendations": recommendations
#         }

#     except Exception as e:
#         logging.error(f"Weather recommendation error: {e}")
#         return {"weather": "unknown", "recommendations": []}
# # ==================== ROOT ====================

# @api_router.get("/")
# async def root():
#     return {"message": "Smart Cafeteria Management System API", "status": "running"}

# # Include router
# app.include_router(api_router)

# app.add_middleware(
#     CORSMiddleware,
#     allow_credentials=True,
#     allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# logging.basicConfig(
#     level=logging.INFO,
#     format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
# )
# logger = logging.getLogger(__name__)

# # @app.on_event("shutdown")
# # async def shutdown_db_client():
# #     client.close()
    
# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
