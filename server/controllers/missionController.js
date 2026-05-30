const Mission = require('../models/Mission');
const User = require('../models/User');

exports.getMissions = async (req, res) => {
  try {
    // Hide the correctFlag from the public endpoint
    const missions = await Mission.find({ isActive: true }).select('-correctFlag');
    res.json(missions);
  } catch (err) {
    console.error(err.message);
    res.status(500).send('Server Error');
  }
};

exports.getMissionById = async (req, res) => {
  try {
    const mission = await Mission.findById(req.params.id).select('-correctFlag');
    if (!mission) return res.status(404).json({ msg: 'Mission not found' });
    res.json(mission);
  } catch (err) {
    console.error(err.message);
    res.status(500).send('Server Error');
  }
};

exports.submitArtifact = async (req, res) => {
  try {
    const { missionId, flag } = req.body;
    const userId = req.user.id; 

    const mission = await Mission.findById(missionId);
    if (!mission) return res.status(404).json({ msg: "Mission not found." });

    if (mission.correctFlag !== flag) {
      return res.status(400).json({ status: 'failed', msg: 'Invalid artifact sequence.' });
    }

    const user = await User.findById(userId);
    if (user.completedMissions.includes(missionId)) {
      return res.status(400).json({ status: 'info', msg: 'Artifact already captured.' });
    }

    let xpGain = mission.baseXP;
    let isFirstBlood = false;

    if (mission.solves === 0) {
      isFirstBlood = true;
      xpGain = Math.floor(xpGain * 1.2); 
    }

    mission.solves += 1;
    user.xp += xpGain;
    
    // Update user level
    if (user.xp >= 25000) user.level = '0-Day Architect';
    else if (user.xp >= 5000) user.level = 'Vulnerability Researcher';
    else if (user.xp >= 1000) user.level = 'Cyber Initiate';

    user.completedMissions.push(missionId);
    
    await mission.save();
    await user.save();

    return res.status(200).json({
      status: 'success',
      msg: 'Mission Accomplished. Systems validated.',
      xpGained: xpGain,
      firstBlood: isFirstBlood,
      newTotalXp: user.xp,
      newLevel: user.level
    });
  } catch (error) {
    console.error(error.message);
    return res.status(500).json({ msg: "Server malfunction." });
  }
};
