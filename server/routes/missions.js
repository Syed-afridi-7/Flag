const express = require('express');
const router = express.Router();
const missionController = require('../controllers/missionController');
const auth = require('../middleware/auth');

// @route   GET api/missions
// @desc    Get all active missions
// @access  Private
router.get('/', auth, missionController.getMissions);

// @route   GET api/missions/:id
// @desc    Get specific mission details
// @access  Private
router.get('/:id', auth, missionController.getMissionById);

// @route   POST api/missions/submit
// @desc    Submit flagged artifact
// @access  Private
router.post('/submit', auth, missionController.submitArtifact);

module.exports = router;
