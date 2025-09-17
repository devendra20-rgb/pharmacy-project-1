import express from "express";
import dotenv from "dotenv";
import mongoose from "mongoose";
import http from "http";
import { Server } from "socket.io";
import 'dotenv/config'; 
import cors from 'cors';

import authRoutes from "./routes/authRoutes.js";
import adminRoutes from "./routes/adminRoutes.js";
import campaignRoutes from "./routes/campaignRoutes.js";
import recipientRoutes from "./routes/recipientRoutes.js";
import notificationRoutes from "./routes/notificationRoutes.js";
import emitRoutes from "./routes/emitRoutes.js";
import messageRoutes from "./routes/messageRoutes.js";
import testRoutes from "./routes/test.js";
import teamRoutes from "./routes/teamRoutes.js";

dotenv.config();
const app = express();
app.use(express.json());
app.use(cors());

// MongoDB connect
mongoose.connect(process.env.MONGO_URI)
  .then(() => console.log("✅ MongoDB Connected"))
  .catch(err => console.error(err));

// HTTP + Socket.io
const server = http.createServer(app);
const io = new Server(server, { cors: { origin: "*" } });
app.set("io", io);

io.on("connection", (socket) => {
  console.log("🟢 New client connected:", socket.id);

  // Agar user login ke baad apna userId bheje
  socket.on("joinUser", (userId) => {
    socket.join(userId); // user-specific room
    console.log(`👤 User ${userId} joined room`);
  });

  socket.on("disconnect", () => {
    console.log("🔴 Client disconnected:", socket.id);
  });
});


// Routes
app.use("/api/auth", authRoutes);
app.use("/api/admin", adminRoutes);
app.use("/api/campaigns", campaignRoutes);
app.use("/api/recipients", recipientRoutes);
app.use("/api/notifications", notificationRoutes);
app.use("/api/emit", emitRoutes);
app.use("/api/messages", messageRoutes);
app.use("/api/teams", teamRoutes);
app.use("/api", testRoutes);

// Root check
app.get("/", (req, res) => res.send("API running..."));

const PORT = process.env.PORT || 5000;
server.listen(PORT, () => console.log(`🚀 Server running on port ${PORT}`));
