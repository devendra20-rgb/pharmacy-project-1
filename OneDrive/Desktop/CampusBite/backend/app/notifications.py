from fastapi import APIRouter

router = APIRouter(prefix="/notifications")

@router.post("/send")
async def send_notification(payload: dict):
    """
    Placeholder for push/real-time notifications (FCM / WebSockets).
    """
    return {"message": "Notification endpoint (placeholder)"}
