// models/Team.js
import mongoose from "mongoose";

const teamSchema = new mongoose.Schema({
  name: {
    type: String,
    enum: ["Sales", "Delivery", "Both"], // only allowed values
    required: true,
  },
});

export default mongoose.model("Team", teamSchema);
