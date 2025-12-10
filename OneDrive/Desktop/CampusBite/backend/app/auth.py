from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone
from app.database import db
from app.models import UserRegister, UserLogin, User
from app.utils import hash_password, verify_password, create_jwt_token, get_current_user
from bson import ObjectId

router = APIRouter(prefix="/auth")

@router.post("/register")
async def register(user_data: UserRegister):
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = hash_password(user_data.password)
    user_dict = user_data.model_dump(exclude={"password"})
    user_dict["password"] = hashed_pw
    user_dict["created_at"] = datetime.now(timezone.utc).isoformat()

    result = await db.users.insert_one(user_dict)
    token = create_jwt_token(str(result.inserted_id), user_data.email, user_data.role)

    return {
        "token": token,
        "user_id": str(result.inserted_id),
        "message": "Registration successful"
    }


@router.post("/login")
async def login(credentials: UserLogin):
    user_doc = await db.users.find_one({"email": credentials.email})
    if not user_doc or not verify_password(credentials.password, user_doc["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Convert ObjectId to string for JWT
    user_id = str(user_doc["_id"])

    token = create_jwt_token(user_id, user_doc["email"], user_doc["role"])

    # Optionally return user info (except password)
    user_doc["_id"] = user_id  # replace ObjectId with string for frontend compatibility
    user_doc.pop("password", None)

    return {"user": user_doc, "token": token}


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    user_doc = await db.users.find_one({"_id": ObjectId(current_user["user_id"])}, {"password": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")

    # Convert Mongo ObjectId to string before sending
    user_doc["_id"] = str(user_doc["_id"])
    return user_doc


@router.get("/debug/db")
async def debug_db():
    count = await db.users.count_documents({})
    first = await db.users.find_one({}, {"_id": 0})
    return {"db_name": db.name, "total_users": count, "sample_user": first}
