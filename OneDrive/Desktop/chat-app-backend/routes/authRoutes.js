import express from "express";
import { registerUser, loginUser , saveFcmToken} from "../controllers/authController.js";
import { protect, adminOnly } from "../middlewares/authMiddleware.js";


const router = express.Router();

// Public
router.post("/register", registerUser);
router.post("/login", loginUser);
router.put('/fcm', protect, saveFcmToken);
// Example protected (check login)
router.get("/me", protect, (req, res) => {
  res.json(req.user);
});

export default router;
