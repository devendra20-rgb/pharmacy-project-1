// controllers/campaignController.js
import Campaign from "../models/Campaign.js";
import CampaignRecipient from "../models/CampaignRecipient.js";
import { sendQueue } from '../worker/worker.js';
import User from '../models/User.js';

export const createCampaign = async (req, res) => {
  try {
    const { title, description, recipients, priority, team } = req.body;

    // Frontend se aane waali priority string ko Bull ke liye number mein badlo
    let jobPriority = 2; // Default: normal
    if (priority === 'high') { jobPriority = 1; }
    else if (priority === 'low') { jobPriority = 3; }

    // 1. Campaign create karo
    const campaign = await Campaign.create({
      title,
      description,
      createdBy: req.user._id,
      // Admin ke liye team `req.body` se lo, normal user ke liye uski apni team
      team: req.user.role === "admin" ? team : req.user.team, 
    });
    
    // 2. Recipients create karo, user_id se link karke
    const recipientDocs = await Promise.all(recipients.map(async (r) => {
      const user = await User.findOne({ email: r.email });
      return {
        ...r,
        campaign_id: campaign._id,
        user_id: user ? user._id : null,
      };
    }));
    
    const createdRecipients = await CampaignRecipient.insertMany(recipientDocs);

    // 3. Campaign mein recipients ki IDs save karo
    campaign.recipients = createdRecipients.map(r => r._id);
    await campaign.save();

    // 4. `send_campaign` job ko queue karo
    await sendQueue.add('send_campaign', { campaign_id: campaign._id }, {
      priority: jobPriority
    });

    res.json({ message: 'Campaign created and queued for sending', campaign });
    
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: "Server error" });
  }
};

export const getCampaigns = async (req, res) => {
  try {
    let campaigns;
    if (req.user.role === "admin") {
      campaigns = await Campaign.find().populate("createdBy", "username email").populate("team");
    } else {
      campaigns = await Campaign.find({ team: req.user.team }).populate("createdBy", "username email").populate("team");
    }
    res.json(campaigns);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

export const getCampaignRecipients = async (req, res) => {
  try {
    const recipients = await CampaignRecipient.find({
      campaign_id: req.params.id,
    }).populate("user_id", "username email");
    res.json(recipients);
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

export const sendCampaign = async (req, res) => {
  try {
    const campaignId = req.params.id;
    await sendQueue.add('send_campaign', { campaign_id: campaignId });
    res.json({ message: 'Campaign queued for sending' });
  } catch (e) {
    res.status(500).json({ message: 'Failed to queue campaign' });
  }
};
