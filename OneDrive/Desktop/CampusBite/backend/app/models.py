from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List, Optional, Dict
from datetime import datetime, timezone

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: EmailStr
    name: str
    role: str
    phone: Optional[str] = None
    loyalty_points: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str
    phone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Vendor(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    cafeteria_name: str
    description: Optional[str] = None
    operating_hours: str = "9:00 AM - 9:00 PM"
    rating: float = 0.0
    total_orders: int = 0
    image_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class VendorCreate(BaseModel):
    cafeteria_name: str
    description: Optional[str] = None
    operating_hours: str = "9:00 AM - 9:00 PM"
    image_url: Optional[str] = None

class MenuItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    vendor_id: str
    name: str
    description: str
    price: float
    category: str # breakfast, lunch, dinner, snacks, beverages
    image_url: Optional[str] = None
    is_available: bool = True
    preparation_time: int = 10
    tags: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MenuItemCreate(BaseModel):
    name: str
    description: str
    price: float
    category: str
    image_url: Optional[str] = None
    is_available: bool = True
    preparation_time: int = 10
    tags: List[str] = []

class Order(BaseModel):
    model_config = ConfigDict(extra="ignore")
    student_id: str
    vendor_id: str
    items: List[Dict] # [{menu_item_id, name, quantity, price}]
    total_amount: float
    status: str = "pending" # pending, accepted, preparing, ready, completed, cancelled
    token_number: Optional[int] = None
    special_instructions: Optional[str] = None
    order_type: str = "pickup"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class OrderCreate(BaseModel):
    vendor_id: str
    items: List[Dict]
    special_instructions: Optional[str] = None
    order_type: str = "pickup"

class Feedback(BaseModel):
    model_config = ConfigDict(extra="ignore")
    order_id: str
    student_id: str
    vendor_id: str
    rating: int
    comment: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class FeedbackCreate(BaseModel):
    order_id: str
    vendor_id: str
    rating: int
    comment: Optional[str] = None

class LoyaltyTransaction(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    points: int
    type: str
    description: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
