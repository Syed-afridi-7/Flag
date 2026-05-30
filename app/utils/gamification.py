"""
app/utils/gamification.py — XP calculation, leveling, rank titles, and achievement logic.
"""
import math

# ------------------------------------------------------------------ #
# Level thresholds (exponential curve)                                 #
# ------------------------------------------------------------------ #

def xp_for_level(level: int) -> int:
    """Return the total XP required to reach a given level."""
    if level <= 1:
        return 0
    return int(50 * (level ** 2.2))


# ------------------------------------------------------------------ #
# Difficulty multipliers                                               #
# ------------------------------------------------------------------ #

DIFFICULTY_XP_MULTIPLIER = {
    "easy": 1.0,
    "medium": 1.5,
    "hard": 2.0,
    "insane": 3.0,
}


def calculate_xp(
    base_points: int,
    difficulty: str,
    is_first_blood: bool = False,
    hints_used: int = 0,
    streak_days: int = 0,
) -> int:
    """Calculate XP earned for solving a challenge."""
    multiplier = DIFFICULTY_XP_MULTIPLIER.get(difficulty, 1.0)
    xp = base_points * multiplier

    # First blood bonus: +50%
    if is_first_blood:
        xp *= 1.5

    # Hint penalty: -25% per hint
    if hints_used > 0:
        xp *= max(0.25, 1.0 - (0.25 * hints_used))

    # Streak bonus: +10% per day, max +50%
    if streak_days > 1:
        streak_bonus = min(0.5, 0.1 * (streak_days - 1))
        xp *= (1.0 + streak_bonus)

    return max(1, int(xp))


# ------------------------------------------------------------------ #
# Rank titles                                                          #
# ------------------------------------------------------------------ #

RANK_TIERS = [
    (1, "Script Kiddie", "👶"),
    (3, "Apprentice", "🎓"),
    (6, "Hacker", "💻"),
    (10, "Elite Hacker", "🔥"),
    (15, "Cyber Ninja", "🥷"),
    (20, "Shadow Architect", "👁️"),
    (25, "Phantom", "👻"),
    (30, "Legend", "⚡"),
]


def get_rank_title(level: int) -> str:
    """Return the rank title for a given level."""
    title = "Script Kiddie"
    for threshold, name, _ in RANK_TIERS:
        if level >= threshold:
            title = name
    return title


def get_rank_icon(level: int) -> str:
    """Return the rank icon for a given level."""
    icon = "👶"
    for threshold, _, rank_icon in RANK_TIERS:
        if level >= threshold:
            icon = rank_icon
    return icon


# ------------------------------------------------------------------ #
# Achievement definitions                                              #
# ------------------------------------------------------------------ #

ACHIEVEMENT_DEFINITIONS = [
    {
        "code": "first_blood",
        "name": "First Blood",
        "description": "Be the first to solve any challenge",
        "icon": "🩸",
        "xp_reward": 100,
        "category": "special",
    },
    {
        "code": "first_solve",
        "name": "Initiation",
        "description": "Solve your first challenge",
        "icon": "🎯",
        "xp_reward": 50,
        "category": "progress",
    },
    {
        "code": "ten_solves",
        "name": "Double Digits",
        "description": "Solve 10 challenges",
        "icon": "🔟",
        "xp_reward": 150,
        "category": "progress",
    },
    {
        "code": "crypto_master",
        "name": "Crypto Master",
        "description": "Solve all cryptography challenges",
        "icon": "🔐",
        "xp_reward": 200,
        "category": "mastery",
    },
    {
        "code": "web_warrior",
        "name": "Web Warrior",
        "description": "Solve all web exploitation challenges",
        "icon": "🌐",
        "xp_reward": 200,
        "category": "mastery",
    },
    {
        "code": "forensics_expert",
        "name": "Forensics Expert",
        "description": "Solve all forensics challenges",
        "icon": "🔍",
        "xp_reward": 200,
        "category": "mastery",
    },
    {
        "code": "pwn_lord",
        "name": "Pwn Lord",
        "description": "Solve all binary exploitation challenges",
        "icon": "💣",
        "xp_reward": 300,
        "category": "mastery",
    },
    {
        "code": "perfectionist",
        "name": "Perfectionist",
        "description": "Solve a challenge without using any hints",
        "icon": "💎",
        "xp_reward": 75,
        "category": "style",
    },
    {
        "code": "streak_3",
        "name": "On Fire",
        "description": "Maintain a 3-day solve streak",
        "icon": "🔥",
        "xp_reward": 100,
        "category": "dedication",
    },
    {
        "code": "streak_7",
        "name": "Streak Master",
        "description": "Maintain a 7-day solve streak",
        "icon": "🔥",
        "xp_reward": 250,
        "category": "dedication",
    },
    {
        "code": "night_owl",
        "name": "Night Owl",
        "description": "Solve a challenge between midnight and 5 AM",
        "icon": "🦉",
        "xp_reward": 50,
        "category": "style",
    },
    {
        "code": "top_10",
        "name": "Elite",
        "description": "Reach the top 10 on the leaderboard",
        "icon": "🏆",
        "xp_reward": 200,
        "category": "competitive",
    },
    {
        "code": "all_categories",
        "name": "Renaissance Hacker",
        "description": "Solve at least one challenge in every category",
        "icon": "🌈",
        "xp_reward": 300,
        "category": "mastery",
    },
    {
        "code": "speed_demon",
        "name": "Speed Demon",
        "description": "Solve a challenge within 5 minutes of first viewing it",
        "icon": "⚡",
        "xp_reward": 100,
        "category": "style",
    },
    {
        "code": "team_player",
        "name": "Team Player",
        "description": "Join a team",
        "icon": "🤝",
        "xp_reward": 50,
        "category": "social",
    },
]
