import CampaignRecipient from "../models/CampaignRecipient.js";
import ActionLog from "../models/ActionLog.js";
import transporter from "../utils/mailer.js";

// POST /api/recipients
// POST /api/recipients
export const addRecipient = async (req, res) => {
  try {
    const { campaign_id, email, status } = req.body;
    const userIdFromToken = req.user._id; 

    const recipient = await CampaignRecipient.create({
      campaign_id,
      user_id: userIdFromToken, 
      email,
      status: status || "pending",
    });
    res.status(201).json(recipient);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// GET /api/recipients/:campaign_id
export const getRecipients = async (req, res) => {
  try {
    const recipients = await CampaignRecipient.find({
      campaign: req.params.campaign_id,
    }).populate("user_id", "username email");
    res.json(recipients);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// PUT /api/recipients/:id/status
export const updateRecipientStatus = async (req, res) => {
  try {
    const { status, reason } = req.body;
    const recipient = await CampaignRecipient.findById(req.params.id);
    if (!recipient) return res.status(404).json({ message: "Recipient not found" });

    recipient.status = status;
    if (reason) recipient.reason = reason;
    await recipient.save();

    res.json(recipient);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};


export const recipientAction = async (req, res) => {
  try {
    const { action, reason, hold_hours, source_name } = req.body;
    const recipientId = req.params.id;

    const r = await CampaignRecipient.findById(recipientId).populate("campaign");

    if (!r) return res.status(404).json({ message: "Recipient not found" });

    if (action === "hold" && hold_hours) {
      r.hold_until = new Date(Date.now() + hold_hours * 3600 * 1000);
    }

    r.status = action;
    r.last_action_at = new Date();
    await r.save();

    await ActionLog.create({
      campaign_recipient_id: r._id,
      action,
      actor_id: req.user._id,
      reason,
      source_name,
      hold_until: r.hold_until
    });

    // Notify campaign owner via socket
    const io = req.app.get("io");
    io.to(r.campaign.createdBy.toString()).emit("recipientAction", {
      campaign: r.campaign._id,
      recipient: r._id,
      action,
      by: req.user._id
    });

    res.json({ message: "Action saved", recipient: r });
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: "Server error" });
  }
};
