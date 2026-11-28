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
	(654080, 0, "Counter-Terrorism 101", 2, 0),
	(654081, 0, "Practical Exam", 3, 1),
	(654082, 0, "Live Fire Legwork", 5, 2),
	(654083, 0, "Ready for the Real World", 10, 3)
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
challenge_arcade_prep = Achievement(id=654084, badge=0, points=5, type=None,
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

challenge_arcade_novice = Achievement(id=654085, badge=0, points=10, type=None,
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

challenge_arcade_intermediate = Achievement(id=654086, badge=0, points=10, type=None,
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

challenge_arcade_advanced = Achievement(id=654087, badge=0, points=25, type=None,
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
	(654088, 0, "Fundamental Functions", 2, 0, range(0,5)),
	(654089, 0, "Warming Up", 3, 0, range(5,10)),
	(654090, 0, "Earn Your Promotion", 4, 0, range(10,15)),
	(654091, 0, "Extra Responsibilities", 4,	1, range(0,5)),
	(654092, 0, "Trouble in Terrorist Territory", 5, 1, range(5,10)),
	(654093, 0, "Impeccable Intermediary", 5, 1, range(10,15)),
	(654094, 0, "Into the Big Leagues", 5, 2, range(0,5)),
	(654095, 0, "Advanced Ascension", 10, 2, range(5,10)),
	(654117, 0, "A Safer World, Thanks to You", 10, 2, range(10,15))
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
ach_mission_novice4 = Achievement(id=654096, badge=0, points=5,
	title="Daredevil's Display",
	description="Complete Novice mission 4 with a score of 25,000 or higher")
ach_mission_novice4.add_core(mission_complete(0, 3))
ach_mission_novice4.add_core([
	mem.total_score >= value(25000)
])
ach_set.add_achievement(ach_mission_novice4)

ach_mission_novice6 = Achievement(id=654097, badge=0, points=4,
	title="Going for Gold",
	description="Complete Novice mission 6 in less than 12 seconds")
ach_mission_novice6.add_core(mission_complete(0, 5))
ach_mission_novice6.add_core([
	mem.current_time < value(720)
])
ach_set.add_achievement(ach_mission_novice6)

ach_mission_novice10 = Achievement(id=654098, badge=0, points=4,
	title="Stoking the Flames",
	description="Complete Novice mission 10 without dropping a combo")
ach_mission_novice10.add_core(mission_complete(0, 9))
ach_mission_novice10.add_core([
	player_char_data(mem.offsets["Combo"], Size.DWORD) == value(10)
])
ach_set.add_achievement(ach_mission_novice10)

ach_mission_novice13 = Achievement(id=654099, badge=0, points=5,
	title="Pubstomping",
	description="Complete Novice mission 13 with your team at 60 points or more")
ach_mission_novice13.add_core(mission_complete(0, 12))
ach_mission_novice13.add_core([
	mem.match.scores_slot[0] >= value(60)
])
ach_set.add_achievement(ach_mission_novice13)

ach_mission_inter4 = Achievement(id=654100, badge=0, points=10,
	title="Putting Your Body on the Line",
	description="Complete Intermediate mission 4 without firing a weapon")
ach_mission_inter4.add_core(mission_complete(1, 3, True))
ach_mission_inter4.add_core([
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(0)),
	reset_if(player_char_data(mem.offsets["HP"]) == value(0))
])
ach_set.add_achievement(ach_mission_inter4)

ach_mission_inter6 = Achievement(id=654935, badge=0, points=5,
	title="Freighthopping",
	description="Complete Intermediate mission 6 while only scoring points on top of or above the trains")
ach_mission_inter6.add_core(mission_complete(1, 5, True))
ach_mission_inter6.add_core([
		remember(delta(player_char_data(mem.offsets["Score"]))),
		and_next(player_pos_data("Y") < value(4.5)),
		reset_if(player_char_data(mem.offsets["Score"]) > recall())
])
ach_set.add_achievement(ach_mission_inter6)

ach_mission_inter7 = Achievement(id=654101, badge=0, points=5,
	title="Litterbug",
	description="Complete Intermediate mission 7 while using only grenades")
ach_mission_inter7.add_core(mission_complete(1, 6, True))
ach_mission_inter7.add_core([
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Rocket"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Special"]) > value(0))
])
ach_set.add_achievement(ach_mission_inter7)

ach_mission_inter10 = Achievement(id=654102, badge=0, points=5,
	title="Tight Deadline",
	description="Complete Intermediate mission 10 while collecting 5 or fewer time extensions")
ach_mission_inter10.add_core(mission_complete(1, 9, True))
ach_mission_inter10.add_core([
	reset_next_if(mem.game_state == value(0x2a)),
	add_hits(mem.time_remaining > delta(mem.time_remaining)),
	reset_if(always_false().with_hits(6)),
	reset_if(player_char_data(mem.offsets["HP"]) == value(0))
])
ach_set.add_achievement(ach_mission_inter10)

ach_mission_inter12 = Achievement(id=654103, badge=0, points=5,
	title="Rush Hour",
	description="Complete Intermediate mission 12 without taking damage in less than 20 seconds")
ach_mission_inter12.add_core(mission_complete(1, 11, True))
ach_mission_inter12.add_core([
	reset_if(mem.current_time >= value(1200)),
	remember(delta(player_char_data(mem.offsets["HP"]))),
	reset_if(player_char_data(mem.offsets["HP"]) < recall())
])
ach_set.add_achievement(ach_mission_inter12)

ach_mission_inter15 = Achievement(id=654104, badge=0, points=5,
	title="Aim Trainer",
	description="Complete Intermediate mission 15 with a score of 25,000 or higher")
ach_mission_inter15.add_core(mission_complete(1, 14))
ach_mission_inter15.add_core([
	mem.total_score >= value(25000)
])
ach_set.add_achievement(ach_mission_inter15)

ach_mission_advanced3 = Achievement(id=654105, badge=0, points=5,
	title="Immortal Samurai",
	description="Complete Advanced mission 3 with more than 25 points without dying")
ach_mission_advanced3.add_core(mission_complete(2, 2, True))
ach_mission_advanced3.add_core([
	player_char_data(mem.offsets["Score"]) > value(25),
	reset_if(player_char_data(mem.offsets["HP"], Size.WORD) == value(0))
])
ach_set.add_achievement(ach_mission_advanced3)

ach_mission_advanced7 = Achievement(id=654106, badge=0, points=3,
	title="Very Important Patron",
	description="Complete Advanced mission 7 without the hostage taking damage")
ach_mission_advanced7.add_core(mission_complete(2, 6, True))
ach_mission_advanced7.add_core([
	reset_if(delta(mem.time_remaining) - mem.time_remaining == value(300))
])
ach_set.add_achievement(ach_mission_advanced7)

ach_mission_advanced9 = Achievement(id=654107, badge=0, points=10,
	title="Unsafe Working Conditions",
	description="Complete Advanced mission 9 in under 45 seconds without firing a weapon")
ach_mission_advanced9.add_core(mission_complete(2, 8, True))
ach_mission_advanced9.add_core([
	reset_if(mem.current_time >= value(2700)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Grenade"]) > value(0)),
	reset_if(player_weapon_data(mem.offsets["Shots"]["Rocket"]) > value(0))
])
ach_set.add_achievement(ach_mission_advanced9)

ach_mission_advanced11 = Achievement(id=654108, badge=0, points=10,
	title="Nocturnal Predator",
	description="Complete Advanced mission 11 without acquiring Noctovision")
ach_mission_advanced11.add_core(mission_complete(2, 10, True))
ach_mission_advanced11.add_core([
	reset_if(mem.goggles["Nocto"] == value(1))
])
ach_set.add_achievement(ach_mission_advanced11)

ach_mission_advanced12 = Achievement(id=654840, badge=0, points=10,
	title="Ancient Angles",
	description="Complete Advanced mission 12 without taking damage and firing no more than 4 shots")
ach_mission_advanced12.add_core(mission_complete(2, 11, True))
ach_mission_advanced12.add_core([
	reset_if(player_weapon_data(mem.offsets["Shots"]["Primary"]) > value(4)),
	remember(delta(player_char_data(mem.offsets["HP"]))),
	reset_if(player_char_data(mem.offsets["HP"]) < recall())
])
ach_set.add_achievement(ach_mission_advanced12)

ach_mission_advanced13 = Achievement(id=654109, badge=0, points=10,
	title="Kill Unconfirmed",
	description="Complete Advanced mission 13 while only gaining points from kills")
ach_mission_advanced13.add_core(mission_complete(2, 12, True))
ach_mission_advanced13.add_core([
	remember(player_char_data(mem.offsets["Score"])),
	reset_if(player_char_data(mem.offsets["Kills"]) < recall())
])
ach_set.add_achievement(ach_mission_advanced13)

ach_mission_advanced14 = Achievement(id=654936, badge=0, points=10,
	title="The Architect",
	description="Complete Advanced mission 14 without dropping a combo")
ach_mission_advanced14.add_core(mission_complete(2, 13, True))
ach_mission_advanced14.add_core([
	remember(delta(player_char_data(mem.offsets["Combo Timer"]))),
	and_next(recall() > value(0)),
	reset_if(player_char_data(mem.offsets["Combo Timer"]) == value(0))
])
ach_set.add_achievement(ach_mission_advanced14)

ach_mission_advanced15 = Achievement(id=654110, badge=0, points=25,
	title="The Ultimate Weapon: Yourself",
	description="Complete Advanced mission 15 with a score of 50,000 or higher")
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
	level: Optional[int] = None, use_trigger: bool = False):
	logic = []

	rem_slots = [0, 1, 2, 3]
	rem_slots.pop(slot)

	logic.extend([mem.ports[slot] == value(0x0)]),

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

	return logic

ach_vs_1v1 = Achievement(id=654111, badge=0, points=5,
	title="Totally Accurate Gladiatorial Simulator",
	description=("Win a match in Vs. Mode on Colosseum against a single "
		"Level 3 CPU opponent using only your primary weapon"))
ach_vs_1v1.add_core([
	vs_mode_finish(map_val=MAPS["Colosseum"], use_trigger=True)
])
for i in range(4):
	ach_vs_1v1.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=1),
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Grenade"]["Shots"] > value(0)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Rocket"]["Shots"] > value(0)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Special"]["Shots"] > value(0))
	])
ach_set.add_achievement(ach_vs_1v1)

ach_vs_vulture = Achievement(id=654112, badge=0, points=10,
	title="Just an Innocent Tourist",
	description=("Win a match in Vs. Mode on Asian Ruins "
		"against three Level 3 CPU opponents without killing"))
ach_vs_vulture.add_core([
	vs_mode_finish(map_val=MAPS["Asian Ruins"], use_trigger=True)
])
for i in range(4):
	ach_vs_vulture.add_alt([
		vs_mode_slots(slot=i, level=3),
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].kills > delta(mem.characters[i].kills))
	])
ach_set.add_achievement(ach_vs_vulture)

ach_vs_domination = Achievement(id=654113, badge=0, points=5,
	title="One for the History Books",
	description=("Score 45 points in less than 5 minutes in Vs. Mode on "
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

ach_vs_photon = Achievement(id=654114, badge=0, points=5,
	title="Priceless Canvas Trampolines",
	description=("Win a match in Vs. mode on Art Museum using only "
		"the Photon Torpedo against three Level 3 CPU opponents "
		" equipped with the Photon Torpedo"))
ach_vs_photon.add_core([
	vs_mode_finish(map_val=MAPS["Art Museum"], use_trigger=True)
])

for i in range(4):
	rem_slots = [0, 1, 2, 3]
	rem_slots.pop(i)

	cpu_weapon_check = [(mem.vs.players["CPU"][i].rocket == value(0xa)) for i in rem_slots]

	ach_vs_photon.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3),
		mem.vs.players["Human"][i].rocket == value(0xa),
		cpu_weapon_check,
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Primary"]["Shots"] > value(0)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Grenade"]["Shots"] > value(0))
	])
ach_set.add_achievement(ach_vs_photon)

ach_vs_1v3 = Achievement(id=654115, badge=0, points=10,
	title="Castle Siege",
	description=("Win a match in Vs. Mode on Old Castle against three "
		"Level 3 CPU opponents who are on the same team"))
ach_vs_1v3.add_core([
	vs_mode_finish(map_val=MAPS["Old Castle"]),
	mem.vs.team_battle == value(1)
])
for i in range(4):
	rem_slots = [0, 1, 2, 3]
	rem_slots.pop(i)

	ach_vs_1v3.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3),
		mem.vs.players["Human"][i].team != mem.vs.players["CPU"][rem_slots[0]].team,
		mem.vs.players["CPU"][rem_slots[0]].team == mem.vs.players["CPU"][rem_slots[1]].team,
		mem.vs.players["CPU"][rem_slots[1]].team == mem.vs.players["CPU"][rem_slots[2]].team,
		trigger(mem.match.position[0] == value(i))
	])
ach_set.add_achievement(ach_vs_1v3)

ach_vs_powerup = Achievement(id=654116, badge=0, points=5,
	title="M-M-M-Monster Kill!",
	description=("In a Vs. Mode match against three Level 3 CPU opponents, "
		"get 5 kills while under the effects of a single Power Up"))
ach_vs_powerup.add_core([
	VS_MODE_BASE
])
for i in range(4):
	ach_vs_powerup.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3),
		and_next(mem.ports[i] == value(0x0)),
		reset_next_if(mem.characters[i].powerup == value(0)),
		and_next(mem.ports[i] == value(0x0)),
		(mem.characters[i].kills > delta(mem.characters[i].kills)).with_hits(5),
	])
ach_set.add_achievement(ach_vs_powerup)

ach_vs_melee = Achievement(id=656361, badge=0, points=5,
	title="Holding on to Tradition",
	description=("Win a match in Vs. Mode on Oedo using only the Enemy's Bat "
		" against three Level 3 CPU opponents"))
ach_vs_melee.add_core([
	vs_mode_finish(map_val=MAPS["Oedo"], use_trigger=True)
])
for i in range(4):
	ach_vs_melee.add_alt([
		vs_mode_slots(slot=i, level=3, cpus=3),
		mem.vs.players["Human"][i].primary == value(0x4),
		trigger(mem.match.position[0] == value(i)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Grenade"]["Shots"] > value(0)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Rocket"]["Shots"] > value(0)),
		and_next(mem.ports[i] == value(0x0)),
		reset_if(mem.characters[i].weapon["Special"]["Shots"] > value(0))
	])
ach_set.add_achievement(ach_vs_melee)

###############
# Leaderboards

# Arcade leaderboards
lb_arcade_score = [ # ID, Course, Difficulty
	(0, 0, 1),
	(0, 0, 3),
	(0, 1, 1),
	(0, 1, 3),
	(0, 2, 1),
	(0, 2, 3),
	(0, 3, 1),
	(0, 3, 3)
]
for id, course, difficulty in lb_arcade_score:
	lb = Leaderboard(id=id,
		title=(f"Arcade Score - {ARCADE_COURSE[course]} "
			f"({DIFFICULTY[difficulty]})"),
		description=(f"Get the highest score in the {ARCADE_COURSE[course]} "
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
	(0, 0, 1),
	(0, 0, 3),
	(0, 1, 1),
	(0, 1, 3),
	(0, 2, 1),
	(0, 2, 3),
	(0, 3, 1),
	(0, 3, 3)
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