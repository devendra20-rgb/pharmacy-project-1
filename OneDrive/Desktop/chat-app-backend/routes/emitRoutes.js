import express from "express";
import { emitEvent } from "../controllers/emitController.js";
import { protect } from "../middlewares/authMiddleware.js";

const router = express.Router();

router.post("/", protect, emitEvent);

export default router;
