import Notification from "../models/Notification.js";
import CampaignRecipient from "../models/CampaignRecipient.js";
// import nodemailer from "nodemailer";
import transporter from "../utils/mailer.js";


// POST /api/notifications
export const createNotification = async (req, res) => {
  try {
    const { campaign_recipient_id, campaign_id, title, description } = req.body;

    const notification = await Notification.create({
      campaign_recipient_id,
      campaign_id,
      payload: { title, description },
      status: "sent",
      delivery_channel: "push"
    });

    // ✅ Broadcast to ALL clients (for testing)
    const io = req.app.get("io");
    io.emit("notification", notification);

    res.status(201).json(notification);
  } catch (err) {
    console.error("❌ createNotification error:", err);
    res.status(500).json({ message: "Server error" });
  }
};

// GET /api/notifications/my
export const getMyNotifications = async (req, res) => {
  try {
    const notifications = await Notification.find({
      campaign_recipient_id: req.user._id, // adjust if you store differently
    }).sort({ createdAt: -1 });
    res.json(notifications);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// PUT /api/notifications/:id/read
export const markAsRead = async (req, res) => {
  try {
    const notification = await Notification.findById(req.params.id);
    if (!notification)
      return res.status(404).json({ message: "Notification not found" });

    notification.read_at = new Date();
    await notification.save();
    res.json({ message: "Marked as read" });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};
