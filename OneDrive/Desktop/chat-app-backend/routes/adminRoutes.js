import express from "express";
import { getUsers, createUser, deleteUser } from "../controllers/adminController.js";
import { protect } from "../middlewares/authMiddleware.js";

const router = express.Router();

// All admin routes protected
router.get("/users", protect, getUsers);
router.post("/users", protect, createUser);
router.delete("/users/:id", protect, deleteUser);

export default router;
