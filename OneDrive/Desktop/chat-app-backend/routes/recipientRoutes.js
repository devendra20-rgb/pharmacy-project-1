import express from "express";
import { addRecipient, getRecipients, updateRecipientStatus, recipientAction } from "../controllers/recipientController.js";
import { protect } from "../middlewares/authMiddleware.js";
import transporter from "../utils/mailer.js";

const router = express.Router();

router.post("/", protect, addRecipient);
router.get("/:campaign_id", protect, getRecipients);
router.put("/:id/status", protect, updateRecipientStatus);
router.post("/:id/action", protect, recipientAction);

export default router;
