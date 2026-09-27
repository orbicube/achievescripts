from pycheevos.core.helpers import *
from pycheevos.core.constants import *
from pycheevos.models.achievement import Achievement
from pycheevos.models.set import AchievementSet
from pycheevos.models.leaderboard import Leaderboard
from enum import Enum

ach_set = AchievementSet(game_id = 285, title = "OutTrigger")

from memory import Memory
mem = Memory()

TIER_MAP = {
	"Arcade": ["Preparatory", "Novice", "Intermediate", "Advanced"],
	"Mission": ["Novice", "Intermediate", "Advanced"]
}

class Mode(Enum):
	ARCADE = 0
	VS = 1
	NETWORK = 2
	MISSION = 3

###############
# Leaderboards
lb_missions = [ # ID, Tier, Mission
	(0, 0, 1),
	(0, 0, 2),
	(0, 0, 3),
	(0, 0, 4),
	(0, 0, 5),
	(0, 0, 6),
	(0, 0, 7),
	(0, 0, 8),
	(0, 0, 9),
	(0, 0, 10),
	(0, 0, 11),
	(0, 0, 12),
	(0, 0, 13),
	(0, 0, 14),
	(0, 0, 15),
	(0, 1, 1),
	(0, 1, 2),
	(0, 1, 3),
	(0, 1, 4),
	(0, 1, 5),
	(0, 1, 6),
	(0, 1, 7),
	(0, 1, 8),
	(0, 1, 9),
	(0, 1, 10),
	(0, 1, 11),
	(0, 1, 12),
	(0, 1, 13),
	(0, 1, 14),
	(0, 1, 15),
	(0, 2, 1),
	(0, 2, 2),
	(0, 2, 3),
	(0, 2, 4),
	(0, 2, 5),
	(0, 2, 6),
	(0, 2, 7),
	(0, 2, 8),
	(0, 2, 9),
	(0, 2, 10),
	(0, 2, 11),
	(0, 2, 12),
	(0, 2, 13),
	(0, 2, 14),
	(0, 2, 15)
]
for id, tier, number in lb_missions:
	lb = Leaderboard(id=id, title=f"Mission Mode - {TIER_MAP['Mission'][tier]} {mission}",
		description=f"Get the highest score on {TIER_MAP['Mission'][tier]} {mission} in Mission mode")
	lb.set_start([
		mem.mode == value(Mode.MISSION),
		mem.missions.selected.tier == value(tier),
		mem.missions.selected.number == value(number),
		delta(mem.game_state) == value(0x31),
		mem.game_state == value(0x32)
	])
	lb.set_cancel(always_false())
	lb.set_submit(always_true())
	lb.set_value(measured(mem.total_score))
	ach_set.add_leaderboard(lb)

ach_set.save(path="D:\\Games\\Emulation\\Emulators\\RALibertro\\RACache\\Data")