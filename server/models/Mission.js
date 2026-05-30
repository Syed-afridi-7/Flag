const mongoose = require('mongoose');

const missionSchema = new mongoose.Schema({
  title: { type: String, required: true },
  description: { type: String, required: true },
  objective: { type: String, required: true },
  targetUrl: { type: String },
  category: { type: String, required: true },
  difficulty: { type: String, enum: ['Low', 'Medium', 'High', 'Critical'], default: 'Medium' },
  baseXP: { type: Number, required: true },
  solves: { type: Number, default: 0 },
  correctFlag: { type: String, required: true },
  isActive: { type: Boolean, default: true }
}, { timestamps: true });

module.exports = mongoose.model('Mission', missionSchema);
