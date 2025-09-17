import { io } from "socket.io-client";
import notifier from "node-notifier";

const socket = io("http://localhost:5000", { transports: ["websocket"] });

socket.on("connect", () => {
  console.log("✅ Connected to server:", socket.id);
});

socket.on("notification", (data) => {
  console.log("📩 Notification received:", data);

  notifier.notify({
    title: "New Campaign Notification",
    message: data.payload?.title || "You have a new alert!",
    sound: true,
    wait: false
  }, (err, response, metadata) => {
    if (err) console.error("Notifier error:", err);
    else console.log("Notifier response:", response, metadata);
  });
});
