import express from "express";
import { createCampaign, getCampaigns, getCampaignRecipients, sendCampaign } from "../controllers/campaignController.js";
import { protect } from "../middlewares/authMiddleware.js";

const router = express.Router();

router.post("/", protect, createCampaign);
router.get("/", protect,  getCampaigns);
router.get("/:id/recipients", protect, getCampaignRecipients);
router.post("/:id/send", protect, sendCampaign);
export default router;
