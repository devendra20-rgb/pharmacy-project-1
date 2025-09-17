import mongoose from "mongoose";

const NotificationSchema = new mongoose.Schema({
  campaign_recipient_id: { type: mongoose.Schema.Types.ObjectId, ref: "CampaignRecipient", required: true },
  campaign_id: { type: mongoose.Schema.Types.ObjectId, ref: "Campaign" },
  user_id: { type: mongoose.Schema.Types.ObjectId, ref: "User" }, // shortcut for direct queries
  payload: { type: Object, default: {} },
  status: { type: String, enum: ["queued","sent","delivered","read","failed"], default: "queued" },
  delivery_channel: { type: String, enum: ["email","push","sms"], default: "pending" },
  priority: { type: String, enum: ["low","normal","high"], default: "normal" },
  delivered_at: { type: Date },
  read_at: { type: Date },
  error_message: { type: String }, // in case of failure
  source_name: { type: String },
  meta: { type: Map, of: String } // flexible key-value for extra info
}, { timestamps: true });

export default mongoose.model("Notification", NotificationSchema);
