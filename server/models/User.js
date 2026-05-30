const mongoose = require('mongoose');

const userSchema = new mongoose.Schema({
  username: { type: String, required: true, unique: true },
  password: { type: String, required: true },
  xp: { type: Number, default: 0 },
  level: { type: String, default: 'Script Kiddie' },
  completedMissions: [{ type: mongoose.Schema.Types.ObjectId, ref: 'Mission' }]
}, { timestamps: true });

// Function to calculate level based on XP
userSchema.methods.updateLevel = function() {
  if (this.xp >= 25000) this.level = '0-Day Architect';
  else if (this.xp >= 5000) this.level = 'Vulnerability Researcher';
  else if (this.xp >= 1000) this.level = 'Cyber Initiate';
  else this.level = 'Script Kiddie';
};

module.exports = mongoose.model('User', userSchema);
