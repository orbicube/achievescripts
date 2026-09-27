from pycheevos.core.helpers import *
from pycheevos.core.constants import *
from pycheevos.models.achievement import Achievement
from pycheevos.models.set import AchievementSet
from pycheevos.models.leaderboard import Leaderboard
from enum import IntEnum, Enum

ach_set = AchievementSet(game_id = 285, title = "OutTrigger")

from memory import Memory
mem = Memory()

TIER_MAP = {
	"Arcade": ["Preparatory", "Novice", "Intermediate", "Advanced"],
	"Mission": ["Novice", "Intermediate", "Advanced"]
}

class Mode(IntEnum):
	ARCADE = 0
	VS = 1
	NETWORK = 2
	MISSION = 3


#####################
# Mission Completion
ach_missions = [ # ID, Badge, Points, Type, Tier, Missions
	(0, 0, "Mission - Novice 1-5", 2,
		AchievementType.PROGRESSION, 0, range(0,5)),
	(0, 0, "Mission - Novice 6-10", 3,
		AchievementType.PROGRESSION, 0, range(5,10)),
	(0, 0, "Mission - Novice 11-15", 5,
		AchievementType.PROGRESSION, 0, range(10,15)),
	(0, 0, "Mission - Intermediate 1-5", 5,
		AchievementType.PROGRESSION, 1, range(0,5)),
	(0, 0, "Mission - Intermediate 6-10", 5,
		AchievementType.PROGRESSION, 1, range(5,10)),
	(0, 0, "Mission - Intermediate 11-15", 10,
		AchievementType.PROGRESSION, 1, range(10,15)),
	(0, 0, "Mission - Advanced 1-5", 10,
		AchievementType.PROGRESSION, 2, range(0,5)),
	(0, 0, "Mission - Advanced 6-10", 10,
		AchievementType.PROGRESSION, 2, range(5,10)),
	(0, 0, "Mission - Advanced 11-15", 25,
		AchievementType.PROGRESSION, 2, range(10,15))
]
for id, badge, title, points, ach_type, tier, missions in ach_missions:
	ach = Achievement(id=id, badge=badge, title=title,
		description=(f"Complete {TIER_MAP['Mission'][tier]} missions "
			f"{missions[0]+1}-{missions[-1]+1} in Mission mode"),
		points=points, type=ach_type)

	ach.add_core([
		mem.mode == value(Mode.MISSION),
		mem.missions.selected.tier == value(tier),
	])

	mission_delta = []
	mission_completion = []
	for mission in missions:
		bit_obj = mem.missions[tier][mission].completed

		mission_delta.append(
			add_source(delta(bit_obj)))
		mission_completion.append(
			add_source(bit_obj))

	mission_delta[-1] = (delta(bit_obj) == 4)
	mission_completion[-1] = (bit_obj == 5)

	ach.add_core(mission_delta)
	ach.add_core(mission_completion)
	ach.add_core([
		delta(mem.game_state) == value(0x30),
		mem.game_state == value(0x31)
	])

	ach_set.add_achievement(ach)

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
	lb = Leaderboard(id=id, title=f"Mission Mode - {TIER_MAP['Mission'][tier]} {number}",
		description=f"Get the highest score on {TIER_MAP['Mission'][tier]} {number} in Mission mode")
	lb.set_start([
		mem.mode == value(Mode.MISSION),
		mem.missions.selected.tier == value(tier),
		mem.missions.selected.number == value((number-1)),
		delta(mem.game_state) == value(0x31),
		mem.game_state == value(0x32)
	])
	lb.set_cancel(always_false())
	lb.set_submit(always_true())
	lb.set_value(measured(mem.total_score))
	ach_set.add_leaderboard(lb)

ach_set.save(path="D:\\Games\\Emulation\\Emulators\\RALibertro\\RACache\\Data")