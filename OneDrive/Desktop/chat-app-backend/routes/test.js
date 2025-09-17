import express from "express";
import { sendToToken } from "../utils/fcm.js";

const router = express.Router();

router.post("/test-push", async (req, res) => {
  const { token, title, body } = req.body;
  try {
    const response = await sendToToken(token, { title, body });
    res.json({ success: true, response });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

export default router;
