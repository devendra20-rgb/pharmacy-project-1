import jwt from "jsonwebtoken";
import User from "../models/User.js";

// JWT generator
const generateToken = (id) => {
  return jwt.sign({ id }, process.env.JWT_SECRET, { expiresIn: "30d" });
};



// Register
export const registerUser = async (req, res) => {
  try {
    const { username, email, password, team ,role} = req.body;

    const exists = await User.findOne({ email });
    if (exists) return res.status(400).json({ message: "User already exists" });

    const user = await User.create({ username, email, password, role,team });

    res.status(201).json({
      _id: user._id,
      username: user.username,
      email: user.email,
      team: user.team,
      role: user.role,
      token: generateToken(user._id)
    });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// Login
export const loginUser = async (req, res) => {
  try {
    const { email, password } = req.body;

    const user = await User.findOne({ email });
    if (user && (await user.matchPassword(password))) {
      res.json({
        _id: user._id,
        username: user.username,
        email: user.email,
        role: user.role,
        team: user.team,
        token: generateToken(user._id)
      });
    } else {
      res.status(401).json({ message: "Invalid email or password" });
    }
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};

// controllers/authController.j

export const saveFcmToken = async (req, res) => {
  try {
    const { fcmToken } = req.body;
    if (!fcmToken) {
      return res.status(400).json({ message: "FCM token required" });
    }

    req.user.fcmToken = fcmToken;
    await req.user.save();

    res.json({ message: "FCM token saved" });
  } catch (err) {
    console.error("❌ saveFcmToken error:", err);
    res.status(500).json({ message: "Server error" });
  }
};
