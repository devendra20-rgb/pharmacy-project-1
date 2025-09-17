// POST /api/emit
export const emitEvent = async (req, res) => {
  try {
    const { channel, data } = req.body;
    const io = req.app.get("io"); // socket.io instance

    if (!io) return res.status(500).json({ message: "Socket.io not initialized" });

    io.emit(channel, data);
    res.json({ message: "Event emitted", channel, data });
  } catch (error) {
    res.status(500).json({ message: error.message });
  }
};
