// Worker with OS -> Email fallback, plus auto-release of holds
import Bull from "bull";
import mongoose from "mongoose";
import dotenv from "dotenv";
import connectDB from "../config/db.js";
import Campaign from "../models/Campaign.js";
import CampaignRecipient from "../models/CampaignRecipient.js";
import Notification from "../models/Notification.js";
import fetch from "node-fetch";
import notifier from "node-notifier";
import nodemailer from "nodemailer";
import admin from "firebase-admin";
import fs from "fs";
dotenv.config();
connectDB();

// FCM service account setup
const serviceAccountPath = process.env.FCM_SERVICE_ACCOUNT;
if (!serviceAccountPath) {
  throw new Error("❌ FCM_SERVICE_ACCOUNT env variable not set. Check your .env file");
}
if (!fs.existsSync(serviceAccountPath)) {
  throw new Error(`❌ FCM service account file not found at path: ${serviceAccountPath}`);
}
const serviceAccount = JSON.parse(fs.readFileSync(serviceAccountPath, "utf-8"));
if (!admin.apps.length) {
  admin.initializeApp({
    credential: admin.credential.cert(serviceAccount),
  });
}
export const sendToToken = async (token, payload) => {
  const message = {
    token,
    notification: { title: payload.title, body: payload.body },
    data: payload.data || {},
  };
  return admin.messaging().send(message);
};


const REDIS_URL = process.env.REDIS_URL || "redis://127.0.0.1:6379";
const API_URL = process.env.API_URL || "http://localhost:5000";
const FRONTEND_URL = process.env.FRONTEND_URL || "http://localhost:3000";
const RELEASE_INTERVAL_MIN = parseInt(
  process.env.RELEASE_INTERVAL_MIN || "5",
  10
);

export const sendQueue = new Bull(REDIS_URL, {
  redis: { maxRetriesPerRequest: null },
});

// Create nodemailer transporter (fallback to console transport if SMTP not configured)
function createTransporter() {
  if (process.env.SMTP_HOST && process.env.SMTP_USER && process.env.SMTP_PASS) {
    return nodemailer.createTransport({
      host: process.env.SMTP_HOST,
      port: parseInt(process.env.SMTP_PORT || "587", 10),
      secure: process.env.SMTP_SECURE === "true",
      auth: {
        user: process.env.SMTP_USER,
        pass: process.env.SMTP_PASS,
      },
    });
  } else {
    // streamTransport will output the message to console for dev
    return nodemailer.createTransport({
      streamTransport: true,
      newline: "unix",
    });
  }
}

async function sendEmailNotification(toEmail, subject, html) {
  const transporter = createTransporter();
  const info = await transporter.sendMail({
    from: process.env.FROM_EMAIL || "no-reply@example.com",
    to: toEmail,
    subject,
    html,
  });
  console.log(
    "[worker] email send result:",
    info && info.messageId ? info.messageId : "(stream)"
  );
  return info;
}

function emailTemplate(notificationId, title, message) {
  const acceptUrl = `${FRONTEND_URL}/recipient/notification/${notificationId}?action=accept`;
  const rejectUrl = `${FRONTEND_URL}/recipient/notification/${notificationId}?action=reject`;
  const holdUrl = `${FRONTEND_URL}/recipient/notification/${notificationId}?action=hold`;
  return `
    <p><strong>${title}</strong></p>
    <p>${message}</p>
    <p>
      <a href="${acceptUrl}" style="display:inline-block;padding:10px 14px;border-radius:6px;text-decoration:none;border:1px solid #1f2937;">Accept</a>
      &nbsp;
      <a href="${rejectUrl}" style="display:inline-block;padding:10px 14px;border-radius:6px;text-decoration:none;border:1px solid #ef4444;color:#ef4444;">Reject</a>
      &nbsp;
      <a href="${holdUrl}" style="display:inline-block;padding:10px 14px;border-radius:6px;text-decoration:none;border:1px solid #f59e0b;color:#f59e0b;">Hold</a>
    </p>
    <p>If the buttons don't work, open the app and respond to the notification.</p>
  `;
}

// Helper: POST to API emit route to ask server to emit to socket room
async function emitToServer(userId, payload) {
  try {
    const url = `${API_URL}/api/emit/notification`;
    await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_id: userId, payload }),
    });
    console.log("[worker] requested server emit for user", userId);
  } catch (err) {
    console.error("[worker] failed to call emit endpoint", err);
  }
}

sendQueue.process("send_campaign", async (job) => {
  const { campaign_id } = job.data;
  console.log("[worker] processing send_campaign", campaign_id);
  const recipients = await CampaignRecipient.find({ campaign_id }).populate(
    "user_id", "username email fcmToken"
  );
  for (const r of recipients) {
    if (r.user_id && r.user_id.fcmToken) {
      const notif = new Notification({
        campaign_recipient_id: r._id, campaign_id, payload: { title: "Campaign", message: "Please respond" }, status: "queued", delivery_channel: "push"
      });
      await notif.save();
      await sendQueue.add("send_notification", { notification_id: notif._id.toString() });
    } else if (r.email) {
      const notif = new Notification({
        campaign_recipient_id: r._id, campaign_id, payload: { title: "Campaign", message: "Please respond" }, status: "queued", delivery_channel: "email"
      });
      await notif.save();
      await sendQueue.add("send_notification", { notification_id: notif._id.toString() });
    }
  }
  await Campaign.findByIdAndUpdate(campaign_id, { status: "sent" });
  return Promise.resolve();
});

sendQueue.process("send_notification", async (job) => {
  const { notification_id, recipient_id } = job.data;
  console.log(
    "[worker] processing send_notification",
    notification_id,
    recipient_id
  );
  const notif = await Notification.findById(notification_id);
  if (!notif) return;
  const rec = await CampaignRecipient.findById(
    notif.campaign_recipient_id || recipient_id
  );
  if (!rec) return;

  // Try OS notification first (node-notifier) - this works if worker runs where user's OS session exists
  let osDelivered = false;
  try {
    await new Promise((resolve, reject) => {
      notifier.notify(
        {
          title: notif.payload.title || "Notification",
          message: notif.payload.message || "You have a new notification",
          wait: false,
          timeout: 5,
        },
        function (err, response, metadata) {
          if (err) return reject(err);
          // node-notifier doesn't guarantee delivery across remote systems; treat as 'sent' when no error
          return resolve(response);
        }
      );
    });
    osDelivered = true;
    console.log("[worker] OS notification attempted for recipient", rec._id);
  } catch (err) {
    console.warn(
      "[worker] OS notification failed or not available:",
      err && err.message ? err.message : err
    );
    osDelivered = false;
  }

  // Always create / update notification record
  notif.status = osDelivered ? "sent" : "queued";
  notif.delivered_at = osDelivered ? new Date() : null;
  await notif.save();

  // Emit to server (so connected clients via socket can receive real-time event)
  try {
    await emitToServer(rec.user_id, {
      notification_id: notif._id,
      campaign_recipient_id: rec._id,
      payload: notif.payload,
    });
  } catch (err) {
    /* ignore */
  }

  // If OS not delivered, fallback to email
  if (!osDelivered) {
    if (rec.email) {
      const html = emailTemplate(
        notif._id,
        notif.payload.title || "Campaign",
        notif.payload.message || ""
      );
      try {
        await sendEmailNotification(
          rec.email,
          `Notification: ${notif.payload.title || "Campaign"}`,
          html
        );
        notif.status = "sent";
        notif.delivered_at = new Date();
        await notif.save();
        console.log("[worker] email fallback sent to", rec.email);
      } catch (err) {
        console.error("[worker] email send failed", err);
        notif.status = "failed";
        await notif.save();
      }
    } else {
      // No email available -> mark failed
      notif.status = "failed";
      await notif.save();
    }
  }

  // Update recipient status if needed
  rec.status = notif.status === "sent" ? "sent" : rec.status;
  await rec.save();

  return Promise.resolve();
});

// Periodic job: release holds whose hold_until has passed
async function releaseHolds() {
  try {
    const now = new Date();
    const held = await CampaignRecipient.find({
      status: "on_hold",
      hold_until: { $lte: now },
    });
    for (const r of held) {
      console.log("[worker] releasing hold for recipient", r._id);
      r.status = "pending";
      r.hold_until = null;
      await r.save();
      // create a notification for re-notify
      const notif = new Notification({
        campaign_recipient_id: r._id,
        campaign_id: r.campaign_id,
        payload: {
          title: "Campaign (retry)",
          message: "Previous hold released — please respond",
        },
        status: "queued",
        delivery_channel: "pending",
      });
      await notif.save();
      await sendQueue.add("send_notification", {
        notification_id: notif._id.toString(),
        recipient_id: r._id.toString(),
      });
    }
  } catch (err) {
    console.error("[worker] releaseHolds error", err);
  }
}

// start interval
setInterval(() => {
  releaseHolds();
}, RELEASE_INTERVAL_MIN * 60 * 1000);

console.log("Worker started, listening for jobs...");
