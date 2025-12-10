from fastapi import APIRouter
from app import auth, vendors, menu, orders, feedback, gamification, analytics, ai_routes, payments, notifications

api_router = APIRouter(prefix="/api")

api_router.include_router(auth.router)
api_router.include_router(vendors.router)
api_router.include_router(menu.router)
api_router.include_router(orders.router)
api_router.include_router(feedback.router)
api_router.include_router(gamification.router)
api_router.include_router(analytics.router)
api_router.include_router(ai_routes.router)

# placeholders
api_router.include_router(payments.router)
api_router.include_router(notifications.router)
