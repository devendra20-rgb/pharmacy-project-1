// routes/teamRoutes.js
import express from "express";
import { createTeam, getTeams } from "../controllers/teamController.js";
import { protect,adminOnly } from "../middlewares/authMiddleware.js";

const router = express.Router();

router.post("/", protect, adminOnly, createTeam);
router.get("/", getTeams);

export default router;
