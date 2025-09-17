import mongoose from "mongoose";
import bcrypt from "bcryptjs";

const userSchema = new mongoose.Schema({
  username: { type: String, required: true, unique: true },
  email:    { type: String, required: true, unique: true },
  password: { type: String, required: true },
  fcmToken: { type: String, default: null },
  role:     { type: String, enum: ["user", "admin"], default: "user" },
  team: {
    type: mongoose.Schema.Types.ObjectId,
    ref: "Team", // relation with Team
    required: function () {
      return this.role !== "admin"; // Admin ke liye zaroori nahi
    },
  },

}, { timestamps: true });

// Password hash before save
userSchema.pre("save", async function(next) {
  if (!this.isModified("password")) return next();
  this.password = await bcrypt.hash(this.password, 10);
  next();
});

// Compare password
userSchema.methods.matchPassword = async function(password) {
  return await bcrypt.compare(password, this.password);
};

export default mongoose.model("User", userSchema);
