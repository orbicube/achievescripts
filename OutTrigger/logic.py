from pycheevos.core.helpers import *
from pycheevos.core.constants import *
from pycheevos.models.achievement import Achievement
from pycheevos.models.set import AchievementSet
from pycheevos.models.leaderboard import Leaderboard
from enum import IntEnum, Enum

from typing import Optional

ach_set = AchievementSet(game_id = 285, title = "OutTrigger")

from memory import Memory
mem = Memory()

class Mode(IntEnum):
	ARCADE = 0
	VS = 1
	NETWORK = 2
	MISSION = 3

class Size(Enum):
	BYTE = 0
	WORD = 1
	DWORD = 2
	FLOAT = 3

def size_func(size: Size, base: int, offset: int):
	match size:
		case Size.BYTE:
			return byte(base + offset)
		case Size.WORD:
			return word(base + offset)
		case Size.DWORD:
			return dword(base + offset)
		case Size.FLOAT:
			return float32(base + offset)


def player_char_data(offset: int, size: Size = Size.WORD):
	return mem.primary_port * mem.offsets["Character"] >> size_func(
		size, mem.base["Character"], offset)

def player_weapon_data(offset: int, size: Size = Size.DWORD):
	return mem.primary_port * mem.offsets["Weapon"] >> size_func(
		size, mem.base["Weapon"], offset)

def player_pos_data(axis: str):
	return mem.primary_port * mem.offsets["Character"] >> float32(
	mem.base["Character"] + mem.offsets[axis])

MAPS = {
	"Observatory": 0x2,
	"Quiet Station": 0x3,
	"Colosseum": 0x4,
	"White Base": 0x5,
	"Asian Ruins": 0x6,
	"Library": 0x7,
	"Old Castle": 0x8,
	"Busy Station": 0x9,
	"Blast Furnace": 0xa,
	"Art Museum": 0xb,
	"Water Sanctuary": 0xc,
	"Oedo": 0xe,
	"Building": 0xf,
	"Dark Castle": 0x14
}


##############
# Arcade Mode
ARCADE_COURSE = ["Preparatory", "Novice", "Intermediate", "Advanced"]
ARCADE_FINAL = [0xb, 0x11, 0x17, 0x1d]
DIFFICULTY = ["Easy", "Normal", "Hard", "Very Hard"]

ARCADE_COMPLETE = [
	delta(mem.game_state) == value(0x2b), 
	mem.game_state == value(0x49)
]

# Arcade completion
ach_arcade = [ # ID, Badge, Name, Points, Course
	(654080, 751064, "Counter-Terrorism 101", 3, 0),
	(654081, 751066, "Practical Exam", 4, 1),
	(654082, 751068, "Live Fire Legwork", 5, 2),
	(654083, 751070, "Ready for the Real World", 10, 3)
]
for id, badge, title, points, course in ach_arcade:
	ach = Achievement(id=id, badge=badge, title=title,
		description=(f"Complete the {ARCADE_COURSE[course]}"
			" course in Arcade mode"),
		points=points, type=AchievementType.PROGRESSION)

	ach.add_core([
		mem.mode == value(Mode.ARCADE),
		mem.arcade.course == value(course),
		mem.arcade.level == value(ARCADE_FINAL[course]),
		ARCADE_COMPLETE
	])

	ach_set.add_achievement(ach)

# Arcade challenges
challenge_arcade_prep = Achievement(id=654084, badge=751063, points=5, type=None,
	title="Cram Sesssion",
	description=("Complete the Preparatory course in Arcade mode in less than"
		" 1 minute 40 seconds on Normal difficulty or higher"))
challenge_arcade_prep.add_core([
	mem.mode == value(Mode.ARCADE),
	mem.arcade.course == value(0),
	mem.arcade.difficulty >= value(1),
	mem.arcade.level == value(ARCADE_FINAL[0]),
	ARCADE_COMPLETE,
	mem.total_time < value(6000)
])
ach_set.add_achievement(challenge_arcade_prep)

challenge_arcade_novice = Achievement(id=654085, badge=751065, points=10, type=None,
	title="Marksmanship",
	description=("Complete the Novice course in Arcade mode while "
		"firing no more than 80 shots on Normal difficulty or higher"))
challenge_arcade_novice.add_core([
	mem.mode == value(Mode.ARCADE),
	mem.arcade.course == value(1),
	mem.arcade.difficulty >= value(1)
])
challenge_arcade_novice.add_alt([
	(mem.game_state == value(0x22)).with_hits(1),
	trigger(mem.arcade.level == value(ARCADE_FINAL[1])),
	trigger(delta(mem.game_state) == value(0x2b)), 
	trigger(mem.game_state == value(0x49)),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Primary"]))),
	add_hits(player_weapon_data(mem.offsets["Shots"]["Primary"]) > recall()),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Grenade"]))),
	add_hits(player_weapon_data(mem.offsets["Shots"]["Grenade"]) > recall()),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Rocket"]))),
	add_hits(player_weapon_data(mem.offsets["Shots"]["Rocket"]) > recall()),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Special"]))),
	add_hits(player_weapon_data(mem.offsets["Shots"]["Special"]) > recall()),
	pause_if(always_false()).with_hits(81)
])
challenge_arcade_novice.add_alt([
	and_next(mem.mode == value(Mode.ARCADE)),
	and_next(mem.arcade.course == value(1)),
	and_next(mem.arcade.difficulty >= value(1)),
	and_next(mem.game_state == value(0x2b)),
	measured_if(always_true()).with_hits(80),
	add_hits(always_true()).with_hits(80),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Primary"]))),
	sub_hits(player_weapon_data(mem.offsets["Shots"]["Primary"]) > recall()),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Grenade"]))),
	sub_hits(player_weapon_data(mem.offsets["Shots"]["Grenade"]) > recall()),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Rocket"]))),
	sub_hits(player_weapon_data(mem.offsets["Shots"]["Rocket"]) > recall()),
	remember(delta(player_weapon_data(mem.offsets["Shots"]["Special"]))),
	sub_hits(player_weapon_data(mem.offsets["Shots"]["Special"]) > recall()),
	measured(always_false()).with_hits(80),
	mem.game_state == value(0x49)
])
challenge_arcade_novice.add_alt([
	always_false(),
	reset_if(mem.game_state < value(0x22))
])
ach_set.add_achievement(challenge_arcade_novice)

challenge_arcade_intermediate = Achievement(id=654086, badge=751067, points=10, type=None,
	title="Hazing Ritual",
	description=("Complete the Intermediate course in Arcade mode without "
		"dying or using a continue on Normal difficulty or higher"))
challenge_arcade_intermediate.add_core([
	mem.mode == value(Mode.ARCADE),
	mem.arcade.course == value(2),
	mem.arcade.difficulty >= value(1),
	(mem.game_state == value(0x24)).with_hits(1),
	trigger(mem.arcade.level == value(ARCADE_FINAL[2])),
	trigger(delta(mem.game_state) == value(0x2b)), 
	trigger(mem.game_state == value(0x49)),
	reset_if(player_char_data(mem.offsets["HP"]) == value(0)),
	reset_if(mem.game_state == value(0x3f)),
	reset_if(mem.game_state == value(0x3d))
])
ach_set.add_achievement(challenge_arcade_intermediate)

challenge_arcade_advanced = Achievement(id=654087, badge=751069, points=25, type=None,
	title="Graduating with Honors",
	description=("Complete the Advanced course in Arcade mode with "
		"a score of 400,000 or higher on Normal difficulty or higher"))
challenge_arcade_advanced.add_core([
	mem.mode == value(Mode.ARCADE),
	mem.arcade.course == value(3), 
	mem.arcade.difficulty >= value(1),
	mem.arcade.level == value(ARCADE_FINAL[3]),
	ARCADE_COMPLETE,
	mem.total_score >= value(400000)
])
ach_set.add_achievement(challenge_arcade_advanced)

#####################
# Mission Completion
MISSION_TIER = ["Novice", "Intermediate", "Advanced"]

def mission_complete(tier: Optional[int],
	mission: Optional[int] = None,
	use_trigger: bool = False):
	
	logic = [mem.mode == value(Mode.MISSION)]

	if isinstance(tier, int):
		logic.extend([mem.missions.selected.tier == value(tier)])

	if isinstance(mission, int):
		logic.extend([mem.missions.selected.number == value(mission)])

	if use_trigger:
		logic.extend([
			(mem.game_state == value(0x2a)).with_hits(1),
			trigger(delta(mem.game_state) == value(0x30)), 
			trigger(mem.game_state == value(0x31)),
			reset_if(mem.game_state == value(0x4e))
		])
	else:
		logic.extend([
			delta(mem.game_state) == value(0x30),
			mem.game_state == value(0x31)
		])		

	return logic

ach_missions = [ # ID, Badge, Name, Points, Type, Tier, Missions
	(654088, 751072, "Fundamental Functions", 3, 0, range(0,5)),
	(654089, 751075, "Warming Up", 3, 0, range(5,10)),
	(654090, 751077, "Earn Your Promotion", 4, 0, range(10,15)),
	(654091, 751079, "Extra Responsibilities", 4, 1, range(0,5)),
	(654092, 751082, "Trouble in Terrorist Territory", 5, 1, range(5,10)),
	(654093, 751085, "Impeccable Intermediary", 5, 1, range(10,15)),
	(654094, 751087, "Into the Big Leagues", 5, 2, range(0,5)),
	(654095, 751090, "Advanced Ascension", 10, 2, range(5,10)),
	(654117, 751096, "A Safer World, Thanks to You", 10, 2, range(10,15))
]
for id, badge, title, points, tier, missions in ach_missions:
	ach = Achievement(id=id, badge=badge, title=title,
		description=(f"Complete {MISSION_TIER[tier]} missions "
			f"{missions[0]+1}-{missions[-1]+1} in Mission mode"),
		points=points, type=AchievementType.PROGRESSION)

	ach.add_core(mission_complete(tier))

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

	ach_set.add_achievement(ach)

# Mission Challenges
ach_mission_novice4 = Achievement(id=654096, badge=751071, points=5,
	title="Daredevil's Display",
	description="Complete Novice Mission 4 with a score of 25,000 or higher")
ach_mission_novice4.add_core(mission_complete(0, 3))
ach_mission_novice4.add_core([
	mem.total_score >= value(25000)
])
ach_set.add_achievement(ach_mission_novice4)

ach_mission_novice6 = Achievement(id=654097, badge=751073, points=4,
	title="Going for Gold",
	description="Complete Novice Mission 6 in less than 12 seconds")
ach_mission_novice6.add_core(mission_complete(0, 5))
ach_mission_novice6.add_core([
	mem.current_time < value(720)
])
ach_set.add_achievement(ach_mission_novice6)

ach_mission_novice10 = Achievement(id=654098, badge=751074, points=4,
	title="Stoking the Flames",
	description="Complete Novice Mission 10 with a 10x combo")
ach_mission_novice10.add_core(mission_complete(0, 9))
ach_mission_novice10.add_core([
	player_char_data(mem.offsets["Combo"], Size.DWORD) == value(10)
])
ach_set.add_achievement(ach_mission_novice10)

ach_mission_novice13 = Achievement(id=654099, badge=751076, points=5,
	title="Pubstomping",
	description="Complete Novice Mission 13 with your team at 60 points or more")
ach_mission_novice13.add_core(mission_complete(0, 12))
ach_mission_novice13.add_core([
	mem.match.scores_slot[0] >= value(60)
])
ach_set.add_achievement(ach_mission_novice13)

ach_mission_inter4 = Achievement(id=654100, badge=751078, points=10,
	title="Putting Your Body on the Line",
	description="Complete Intermediate Mission 4 without firing a weapon")
ach_mission_inter4.add_core(mission_complete(1, 3, True))
ach_mission_inter4.add_core([
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(0)),
	reset_if(player_char_data(mem.offsets["HP"]) == value(0))
])
ach_set.add_achievement(ach_mission_inter4)

# ach_mission_inter6 = Achievement(id=654935, badge=0, points=5,
# 	title="Freighthopping",
# 	description="Complete Intermediate mission 6 while only scoring points on top of or above the trains")
# ach_mission_inter6.add_core(mission_complete(1, 5, True))
# ach_mission_inter6.add_core([
# 		remember(delta(player_char_data(mem.offsets["Score"]))),
# 		and_next(player_pos_data("Y") < value(4.5)),
# 		reset_if(player_char_data(mem.offsets["Score"]) > recall())
# ])
# ach_set.add_achievement(ach_mission_inter6)

ach_mission_inter7 = Achievement(id=654101, badge=751080, points=5,
	title="Litterbug",
	description="Complete Intermediate Mission 7 while using only grenades")
ach_mission_inter7.add_core(mission_complete(1, 6, True))
ach_mission_inter7.add_core([
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Rocket"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Special"]) > value(0))
])
ach_set.add_achievement(ach_mission_inter7)

ach_mission_inter10 = Achievement(id=654102, badge=751081, points=5,
	title="Tight Deadline",
	description="Complete Intermediate Mission 10 while collecting 5 or fewer time extensions")
ach_mission_inter10.add_core(mission_complete(1, 9, True))
ach_mission_inter10.add_core([
	reset_next_if(mem.game_state == value(0x2a)),
	add_hits(mem.time_remaining > delta(mem.time_remaining)),
	reset_if(always_false().with_hits(6)),
	reset_if(player_char_data(mem.offsets["HP"]) == value(0))
])
ach_set.add_achievement(ach_mission_inter10)

ach_mission_inter12 = Achievement(id=654103, badge=751083, points=5,
	title="Rush Hour",
	description="Complete Intermediate Mission 12 without taking damage in less than 20 seconds")
ach_mission_inter12.add_core(mission_complete(1, 11, True))
ach_mission_inter12.add_core([
	reset_if(mem.current_time >= value(1200)),
	remember(delta(player_char_data(mem.offsets["HP"]))),
	reset_if(player_char_data(mem.offsets["HP"]) < recall())
])
ach_set.add_achievement(ach_mission_inter12)

ach_mission_inter15 = Achievement(id=654104, badge=751084, points=10,
	title="Aim Trainer",
	description="Complete Intermediate Mission 15 with a score of 25,000 or higher")
ach_mission_inter15.add_core(mission_complete(1, 14))
ach_mission_inter15.add_core([
	mem.total_score >= value(25000)
])
ach_set.add_achievement(ach_mission_inter15)

ach_mission_advanced3 = Achievement(id=654105, badge=751086, points=10,
	title="Immortal Samurai",
	description="Complete Advanced Mission 3 with more than 25 points without dying")
ach_mission_advanced3.add_core(mission_complete(2, 2, True))
ach_mission_advanced3.add_core([
	player_char_data(mem.offsets["Score"]) > value(25),
	reset_if(player_char_data(mem.offsets["HP"], Size.WORD) == value(0))
])
ach_set.add_achievement(ach_mission_advanced3)

ach_mission_advanced7 = Achievement(id=654106, badge=751088, points=3,
	title="Very Important Patron",
	description="Complete Advanced Mission 7 without the hostage taking damage")
ach_mission_advanced7.add_core(mission_complete(2, 6, True))
ach_mission_advanced7.add_core([
	reset_if(delta(mem.time_remaining) - mem.time_remaining == value(301))
])
ach_set.add_achievement(ach_mission_advanced7)

ach_mission_advanced9 = Achievement(id=654107, badge=751089, points=10,
	title="Unsafe Working Conditions",
	description="Complete Advanced Mission 9 in under 45 seconds without firing a weapon")
ach_mission_advanced9.add_core(mission_complete(2, 8, True))
ach_mission_advanced9.add_core([
	reset_if(mem.current_time >= value(2700)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Grenade"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Rocket"]) > value(0))
])
ach_set.add_achievement(ach_mission_advanced9)

ach_mission_advanced11 = Achievement(id=654108, badge=751091, points=10,
	title="Nocturnal Predator",
	description="Complete Advanced Mission 11 without acquiring Noctovision")
ach_mission_advanced11.add_core(mission_complete(2, 10, True))
ach_mission_advanced11.add_core([
	reset_if(mem.goggles["Nocto"] == value(1))
])
ach_set.add_achievement(ach_mission_advanced11)

ach_mission_advanced12 = Achievement(id=654840, badge=751092, points=10,
	title="Ancient Angles",
	description="Complete Advanced Mission 12 without taking damage and firing no more than 4 shots")
ach_mission_advanced12.add_core(mission_complete(2, 11, True))
ach_mission_advanced12.add_core([
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(4)),
	remember(delta(player_char_data(mem.offsets["HP"]))),
	reset_if(player_char_data(mem.offsets["HP"]) < recall())
])
ach_set.add_achievement(ach_mission_advanced12)

ach_mission_advanced13 = Achievement(id=654109, badge=751093, points=10,
	title="Kill Unconfirmed",
	description="Complete Advanced Mission 13 while only gaining points from kills")
ach_mission_advanced13.add_core(mission_complete(2, 12, True))
ach_mission_advanced13.add_core([
	remember(player_char_data(mem.offsets["Score"])),
	reset_if(player_char_data(mem.offsets["Kills"]) < recall())
])
ach_set.add_achievement(ach_mission_advanced13)

ach_mission_advanced14 = Achievement(id=654936, badge=751094, points=10,
	title="The Architect",
	description="Complete Advanced Mission 14 without dropping a combo")
ach_mission_advanced14.add_core(mission_complete(2, 13, True))
ach_mission_advanced14.add_core([
	remember(delta(player_char_data(mem.offsets["Combo Timer"]))),
	and_next(recall() > value(0)),
	reset_if(player_char_data(mem.offsets["Combo Timer"]) == value(0))
])
ach_set.add_achievement(ach_mission_advanced14)

ach_mission_advanced15 = Achievement(id=654110, badge=751095, points=25,
	title="The Ultimate Weapon: Yourself",
	description="Complete Advanced Mission 15 with a score of 50,000 or higher")
ach_mission_advanced15.add_core(mission_complete(2, 14))
ach_mission_advanced15.add_core([
	mem.total_score >= value(50000)
])
ach_set.add_achievement(ach_mission_advanced15)


############
# Vs. Mode

VS_MODE_BASE = [
	mem.mode == value(1),
	mem.number_players == value(1)
]

def vs_mode_finish(map_val: Optional[int] = None, use_trigger: bool = False):

	logic = [VS_MODE_BASE]

	if isinstance(map_val, int):
		logic.extend([mem.current_map == value(map_val)])

	if use_trigger:
		logic.extend([
			(mem.game_state == value(0x2a)).with_hits(1),
			trigger(delta(mem.game_state) == value(0x47)),
			trigger(mem.game_state == value(0x48)),
			reset_if(mem.game_state == value(0x4e))
		])
	else:
		logic.extend([
			delta(mem.game_state) == value(0x47),
			mem.game_state == value(0x48)
		])

	return logic

DIFF_MAP = {1: 0, 2: 3, 3: 7}
def vs_mode_slots(slot: int, cpus: int = 3,
	level: Optional[int] = None, use_trigger: bool = False,
	non_team: bool = True):
	logic = []

	rem_slots = [0, 1, 2, 3]
	rem_slots.pop(slot)

	logic.extend([mem.ports[slot] != value(0xff)]),

	#if use_trigger:
	#	logic.extend([trigger(mem.match.position[0] == value(slot))])
	#else:
	#	logic.extend([mem.match.position[0] == value(slot)])

	for i in rem_slots:
		if cpus < 3:
			logic.extend([add_source(mem.vs.players["CPU"][i].cpu)])
		else:
			if isinstance(level, int):
				logic.extend([
					mem.vs.players["CPU"][i].difficulty == value(DIFF_MAP[level])
				])
			logic.extend([mem.vs.players["CPU"][i].cpu == value(1)])

	if cpus < 3:
		logic.extend([value(0) == value(cpus)])

		if isinstance(level, int):
			for i in rem_slots:
				logic.extend([
					and_next(mem.vs.players["CPU"][i].cpu == value(1)),
					add_source(mem.vs.players["CPU"][i].difficulty / value(DIFF_MAP[level])),
					add_hits(value(0) == value(1))
				])
					
			logic.extend([(value(0) == value(1)).with_hits(cpus)])

	if non_team:
		for i in rem_slots:
			logic.extend([
				mem.vs.players["Human"][slot].team != mem.vs.players["CPU"][i].team
			])

	return logic

ach_vs_1v1 = Achievement(id=654111, badge=751097, points=5,
	title="Totally Accurate Gladiatorial Simulator",
	description=("Win a match in Vs. mode on Colosseum against a single "
		"Level 3 CPU opponent using only your primary weapon"))
ach_vs_1v1.add_core([
	vs_mode_finish(map_val=MAPS["Colosseum"], use_trigger=True)
])
for i in range(4):
	ach_vs_1v1.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=1),
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Grenade"]["Shots"] > value(0)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Rocket"]["Shots"] > value(0)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Special"]["Shots"] > value(0))
	])
ach_set.add_achievement(ach_vs_1v1)

ach_vs_vulture = Achievement(id=654112, badge=751102, points=10,
	title="Just an Innocent Tourist",
	description=("Win a match in Vs. mode on Asian Ruins "
		"against three Level 3 CPU opponents without killing"))
ach_vs_vulture.add_core([
	vs_mode_finish(map_val=MAPS["Asian Ruins"], use_trigger=True)
])
for i in range(4):
	ach_vs_vulture.add_alt([
		vs_mode_slots(slot=i, level=3),
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].kills > delta(mem.characters[i].kills))
	])
ach_set.add_achievement(ach_vs_vulture)

ach_vs_domination = Achievement(id=654113, badge=751098, points=5,
	title="One for the History Books",
	description=("Score 45 points in less than 5 minutes in Vs. mode on "
		"Library against a single Level 3 CPU opponent"))
ach_vs_domination.add_core([
	VS_MODE_BASE,
	mem.current_map == value(MAPS["Library"]),
	and_next(mem.vs.mode == value(0x1)),
	pause_if(mem.vs.point_limit < value(45)),
	(mem.game_state == value(0x2a)).with_hits(1),
	reset_if(mem.current_time >= value(18000)),
	reset_if(mem.game_state == value(0x4e))
])
for i in range(4):
	ach_vs_domination.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=1),
		or_next(delta(mem.match.scores_slot[i]) == value(43)),
		trigger(delta(mem.match.scores_slot[i]) == value(44)),
		trigger(mem.match.scores_slot[i] >= value(45))
	])
ach_set.add_achievement(ach_vs_domination)

ach_vs_photon = Achievement(id=654114, badge=751101, points=5,
	title="Priceless Canvas Trampolines",
	description=("Win a match in Vs. mode on Art Museum using only "
		"the Photon Torpedo against three Level 3 CPU opponents "
		"also equipped with the Photon Torpedo"))
ach_vs_photon.add_core([
	vs_mode_finish(map_val=MAPS["Art Museum"], use_trigger=True)
])

for i in range(4):
	rem_slots = [0, 1, 2, 3]
	rem_slots.pop(i)

	cpu_weapon_check = [
		(mem.vs.players["CPU"][i].rocket == value(0xa))
		for i in rem_slots]

	ach_vs_photon.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3),
		mem.vs.players["Human"][i].rocket == value(0xa),
		cpu_weapon_check,
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Primary"]["Shots"] > value(0)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Grenade"]["Shots"] > value(0))
	])
ach_set.add_achievement(ach_vs_photon)

ach_vs_1v3 = Achievement(id=654115, badge=751103, points=10,
	title="Castle Siege",
	description=("Win a match in Vs. mode on Old Castle against three "
		"Level 3 CPU opponents who are on the same team"))
ach_vs_1v3.add_core([
	vs_mode_finish(map_val=MAPS["Old Castle"]),
	mem.vs.team_battle == value(1)
])
for i in range(4):
	rem_slots = [0, 1, 2, 3]
	rem_slots.pop(i)

	ach_vs_1v3.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3, non_team=False),
		mem.vs.players["Human"][i].team != mem.vs.players["CPU"][rem_slots[0]].team,
		mem.vs.players["CPU"][rem_slots[0]].team == mem.vs.players["CPU"][rem_slots[1]].team,
		mem.vs.players["CPU"][rem_slots[1]].team == mem.vs.players["CPU"][rem_slots[2]].team,
		trigger(mem.match.position[0] == value(i))
	])
ach_set.add_achievement(ach_vs_1v3)

ach_vs_powerup = Achievement(id=654116, badge=751099, points=5,
	title="M-M-M-Monster Kill!",
	description=("In a Vs. mode match against three Level 3 CPU opponents, "
		"get 5 kills while under the effects of a single Power Up"))
ach_vs_powerup.add_core([
	VS_MODE_BASE
])
for i in range(4):
	ach_vs_powerup.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3),
		and_next(mem.ports[i] != value(0xff)),
		reset_next_if(mem.characters[i].powerup == value(0)),
		and_next(mem.ports[i] != value(0xff)),
		(mem.characters[i].kills > delta(mem.characters[i].kills)).with_hits(5),
	])
ach_set.add_achievement(ach_vs_powerup)

ach_vs_melee = Achievement(id=656361, badge=751100, points=5,
	title="Holding On to Tradition",
	description=("Win a match in Vs. mode on Oedo using only the Enemy's Bat "
		"against three Level 3 CPU opponents"))
ach_vs_melee.add_core([
	vs_mode_finish(map_val=MAPS["Oedo"], use_trigger=True)
])
for i in range(4):
	ach_vs_melee.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3),
		mem.vs.players["Human"][i].primary == value(0x4),
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Grenade"]["Shots"] > value(0)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Rocket"]["Shots"] > value(0)),
		and_next(mem.ports[i] != value(0xff)),
		reset_if(mem.characters[i].weapon["Special"]["Shots"] > value(0))
	])
ach_set.add_achievement(ach_vs_melee)


###########
# Misc

ach_misc_rocketjump = Achievement(id=656572, badge=751104, points=1,
	title="Everyone Jumps Faster with a Rocket",
	description="Perform a rocket jump")
ach_misc_rocketjump.add_core([
	mem.game_state == value(0x2b),
	delta(mem.primary_port * mem.offsets["Character"] >> bit2(mem.base["Character"] + 0x4d0)) == value(0),
	mem.primary_port * mem.offsets["Character"] >> bit2(mem.base["Character"] + 0x4d0) == value(1)
])
ach_set.add_achievement(ach_misc_rocketjump)

###############
# Leaderboards

# Arcade leaderboards
lb_arcade_score = [ # ID, Course, Difficulty
	(179626, 0, 1),
	(179627, 0, 3),
	(179628, 1, 1),
	(179629, 1, 3),
	(179630, 2, 1),
	(179631, 2, 3),
	(179632, 3, 1),
	(179633, 3, 3)
]
for id, course, difficulty in lb_arcade_score:
	lb = Leaderboard(id=id,
		title=(f"Arcade Score - {ARCADE_COURSE[course]} "
			f"({DIFFICULTY[difficulty]})"),
		description=(f"Get the highest score on the {ARCADE_COURSE[course]} "
			f"course on {DIFFICULTY[difficulty]} difficulty"))
	lb.set_start(
		[ # Core
			mem.mode == value(Mode.ARCADE),
			mem.arcade.course == value(course),
			mem.arcade.difficulty == value(difficulty),
			mem.total_score > value(0),
		], [ # Alt1 - Finished
			mem.arcade.level == value(ARCADE_FINAL[course]),
			ARCADE_COMPLETE
		], [ # Alt2 - Time Up
			delta(mem.game_state) == value(0x2b),
			mem.game_state == value(0x3e)
		])
	lb.set_cancel(always_false())
	lb.set_submit(always_true())
	lb.set_value(measured(mem.total_score))

	ach_set.add_leaderboard(lb)

lb_arcade_speed = [ # ID, Course, Difficulty
	(179634, 0, 1),
	(179635, 0, 3),
	(179636, 1, 1),
	(179637, 1, 3),
	(179638, 2, 1),
	(179639, 2, 3),
	(179640, 3, 1),
	(179641, 3, 3)
]
for id, course, difficulty in lb_arcade_speed:
	lb = Leaderboard(id=id, format=LeaderboardFormat.FRAMES,
		lower_is_better=True,
		title=(f"Arcade Speedrun - {ARCADE_COURSE[course]} "
			f"({DIFFICULTY[difficulty]})"),
		description=(f"Complete the {ARCADE_COURSE[course]} course "
			f"on {DIFFICULTY[difficulty]} difficulty in the fastest time"))
	lb.set_start([
		mem.mode == value(Mode.ARCADE),
		mem.arcade.course == value(course),
		mem.arcade.difficulty == value(difficulty),
		mem.arcade.level == value(ARCADE_FINAL[course]),
		ARCADE_COMPLETE
	])
	lb.set_cancel(always_false())
	lb.set_submit(always_true())
	lb.set_value(measured(mem.total_time))

	ach_set.add_leaderboard(lb)

# Mission leaderboards
lb_missions = [ # ID, Tier, Mission
	(179642, 0, 1),
	(179643, 0, 2),
	(179644, 0, 3),
	(179645, 0, 4),
	(179646, 0, 5),
	(179647, 0, 6),
	(179648, 0, 7),
	(179649, 0, 8),
	(179650, 0, 9),
	(179651, 0, 10),
	(179652, 0, 11),
	(179653, 0, 12),
	(179654, 0, 13),
	(179655, 0, 14),
	(179656, 0, 15),
	(179657, 1, 1),
	(179658, 1, 2),
	(179659, 1, 3),
	(179660, 1, 4),
	(179661, 1, 5),
	(179662, 1, 6),
	(179663, 1, 7),
	(179664, 1, 8),
	(179665, 1, 9),
	(179666, 1, 10),
	(179667, 1, 11),
	(179668, 1, 12),
	(179669, 1, 13),
	(179670, 1, 14),
	(179671, 1, 15),
	(179672, 2, 1),
	(179673, 2, 2),
	(179674, 2, 3),
	(179675, 2, 4),
	(179676, 2, 5),
	(179677, 2, 6),
	(179678, 2, 7),
	(179679, 2, 8),
	(179680, 2, 9),
	(179681, 2, 10),
	(179682, 2, 11),
	(179683, 2, 12),
	(179684, 2, 13),
	(179685, 2, 14),
	(180695, 2, 15)
]

for id, tier, number in lb_missions:
	lb = Leaderboard(id=id, title=f"Mission - {MISSION_TIER[tier]} {number}",
		description=(f"Get the highest score on {MISSION_TIER[tier]} {number}"
		" in Mission mode"))
	lb.set_start([
		mem.mode == value(Mode.MISSION),
		mem.missions.selected.tier == value(tier),
		mem.missions.selected.number == value((number-1)),
		mem.total_score > value(0),
		delta(mem.game_state) == value(0x31),
		mem.game_state == value(0x32)
	])
	lb.set_cancel(always_false())
	lb.set_submit(always_true())
	lb.set_value(measured(mem.total_score))
	ach_set.add_leaderboard(lb)

ach_set.save(path="D:\\Games\\Emulation\\Emulators\\RALibertro\\RACache\\Data")