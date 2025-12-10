from fastapi import APIRouter, Depends
from app.utils import get_current_user
from app.database import db
from app.config import settings
import google.generativeai as genai
import logging
from datetime import datetime

router = APIRouter(prefix="/ai")

# Initialize Gemini client
if settings.GEMINI_API_KEY:
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
    except Exception as e:
        logging.error(f"Gemini configuration error: {e}")

@router.get("/recommendations")
async def get_ai_recommendations(current_user: dict = Depends(get_current_user)):
    try:
        orders = await db.orders.find({"student_id": current_user["user_id"]}, {"_id": 0}).limit(10).to_list(10)
        menu_items = await db.menu_items.find({"is_available": True}, {"_id": 0}).to_list(100)

        past_orders_text = ", ".join([
            ", ".join([item["name"] for item in order["items"]])
            for order in orders[:5]
        ]) if orders else "No past orders"

        menu_text = ", ".join([item["name"] for item in menu_items[:20]])

        current_hour = datetime.now().hour
        time_context = "breakfast" if current_hour < 11 else "lunch" if current_hour < 16 else "dinner/snacks"

        prompt = f"""
        You are a helpful and intelligent campus cafeteria assistant.
        Recommend 3–4 food items for the user based on the following:
        - Current time of day: {time_context}
        - User's previous orders: {past_orders_text}
        - Available menu: {menu_text}

        Return only a comma-separated list of food items, nothing else.
        """

        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        ai_text = response.text.strip()
        recommended_items = [item.strip() for item in ai_text.split(",")]

        return {
            "recommendations": recommended_items,
            "context": time_context
        }

    except Exception as e:
        logging.error(f"Gemini AI recommendation error: {e}")
        popular_items = await db.menu_items.find({"is_available": True}, {"_id": 0}).limit(4).to_list(4)
        return {
            "recommendations": [item["name"] for item in popular_items],
            "context": "popular"
        }

@router.get("/weather-recommendations")
async def weather_recommendations():
    try:
        weather_condition = "sunny"
        weather_map = {
            "rainy": ["Hot Coffee", "Soup", "Pakoras", "Tea"],
            "sunny": ["Cold Coffee", "Ice Cream", "Fresh Juice", "Salad"],
            "cold": ["Hot Chocolate", "Soup", "Noodles", "Tea"]
        }
        recommendations = weather_map.get(weather_condition, weather_map["sunny"])
        return {
            "weather": weather_condition,
            "recommendations": recommendations
        }
    except Exception as e:
        logging.error(f"Weather recommendation error: {e}")
        return {"weather": "unknown", "recommendations": []}
