from pycheevos.core.helpers import *
from pycheevos.models.generic import GameObject

game_state = dword(0x25c314)

offsets = {
	"Character": 0x6f4,
	"Weapon": 0xc0,
	"HP": 0x0,
	"Combo": 0xac,
	"Combo Timer": 0xaa,
	"Score": 0xc8,
	"Kills": 0xb4,
	"Shots": {
		"Primary": 0x14,
		"Grenade": 0x34,
		"Rocket": 0x54,
		"Special": 0xb4
	},
	"Ammo" : {
		"Primary": 0x0,
		"Explosive": 0x24c,
		"Special": 0x490
	},
	"Difficulty": 0x2d8,
	"Vs Player": 0x364,
	"X": 0x40,
	"Y": 0x44,
	"Z": 0x48
}
base = {
	"Character": 0x7a28e4,
	"Weapon": 0x7a95b8,
	"Difficulty": 0x7a27c8,
	"Human Player": 0x2645f0,
	"CPU Player": 0x2653f0
}

class Memory:

	mode = dword(0x25d420)
	sub_menu = dword(0x26408c)
	current_map = dword(0x25c2b8)
	selected_char = dword(0x263d38)

	time_remaining = dword(0x25d43c)

	current_time = dword(0x25d448)
	total_score = dword(0x8101d8)
	total_time = dword(0x8101d4)

	primary_port = dword(0x25d558)
	number_players = byte(0x264470)

	goggles = {
		"Nocto": bit5(0x25d52c),
		"Thermo": bit6(0x25d52c)
	}


	def __init__(self):
		self.game_state = game_state

		self.base = base
		self.offsets = offsets

		self.missions = Missions(0x833e10)
		self.arcade = Arcade(0x0)

		self.characters = []
		for i in range(4):
			char_addr = base["Character"] + (i * offsets["Character"])
			weapon_addr = base["Weapon"] + (i * offsets["Weapon"])
			self.characters.append(Character(char_addr, weapon_addr))

		self.ports = []
		for i in range(4):
			self.ports.append(byte(0x264478 + i))

		self.match = Match(0x810e40)
		self.vs = VsMode(0x2644b4)


class VsMode(GameObject):

	def __init__(self, address):
		super().__init__(address)

		self.players = {
			"Human": [],
			"CPU": []
		}
		for i in range(4):
			human_addr = base["Human Player"] + (i * offsets["Vs Player"])
			cpu_addr = base["CPU Player"] + (i * offsets["Vs Player"])
			diff_addr = base["Difficulty"] + (i * 0x20)
			self.players["Human"].append(self.Player(human_addr, diff_addr))
			self.players["CPU"].append(self.Player(cpu_addr, diff_addr))

		self.mode =  self.offset(0x0, dword)
		self.point_limit = self.offset(0x1c, dword)
		self.match_count = self.offset(0x38, dword)
		self.handicap = self.offset(0x70, dword)
		self.team_battle = self.offset(0x8c, dword)

	class Player(GameObject):
		def __init__ (self, address, diff_addr):
			super().__init__(address)

			self.cpu = self.offset(0x0, dword)
			self.difficulty = byte(diff_addr + 0x11)
			self.primary = self.offset(0x150, dword)
			self.grenade = self.offset(0x16c, dword)
			self.rocket = self.offset(0x188, dword)
			self.team = self.offset(0x24c, dword)
			#self.difficulty = self.offset(0x2d8, dword)


class Match(GameObject):

	def __init__(self, address):
		super().__init__(address)

		self.scores_slot = []
		for i in range(8):
			self.scores_slot.append(
				self.offset(0x10 + (i*4), dword))

		self.position = []
		for i in range(8):
			self.position.append(
				self.offset(i, byte)
			)


class Character(GameObject):

	def __init__(self, address, weapon_addr):
		super().__init__(address)

		self.hp = self.offset(0x0, word)
		self.powerup = self.offset(0x9e, word)
		self.combo = self.offset(0xac, word)
		self.kills = self.offset(0xb4, word)
		self.deaths = self.offset(0xc6, word)
		self.score = self.offset(0xc8, word)
		self.medals = self.offset(0xb2, word)
		self.effects = {
			"Rocket Jump": self.offset(0x4d0, byte)
		}

		self.status = {
			"+1": self.offset(0x4b4, bit0),
			"+2": self.offset(0x4b4, bit1),
			"-2": self.offset(0x4b4, bit2),
		}

		self.pos = {
			"X": self.offset(0x40, float32),
			"Y": self.offset(0x44, float32),
			"Z": self.offset(0x48, float32)
		}

		self.weapon = {
			"Primary": {
				"Shots": dword(weapon_addr + offsets["Shots"]["Primary"]),
				"Ammo": dword(weapon_addr + offsets["Ammo"]["Primary"])
			},
			"Grenade": {
				"Shots": dword(weapon_addr + offsets["Shots"]["Grenade"]),
				"Ammo": self.offset(offsets["Ammo"]["Explosive"], word)
			},
			"Rocket": {
				"Shots": dword(weapon_addr + offsets["Shots"]["Rocket"]),
				"Ammo": self.offset(offsets["Ammo"]["Explosive"], word)
			},
			"Special": {
				"Shots": dword(weapon_addr + offsets["Shots"]["Special"]),
				"Ammo": self.offset(offsets["Ammo"]["Special"], word)
			}
		}

class Arcade(GameObject):

	def __init__(self, address):
		super().__init__(address)

		self.course = dword(0x263f84)
		self.level = dword(0x25bd5c)
		self.difficulty = dword(0x2678c4)


class Missions(GameObject):

	def __init__(self, address):
		super().__init__(address)

		self.tiers = [
			self.Status(0x833e10),
			self.Status(0x833f04),
			self.Status(0x833ff8)
		]

		self.selected = self.Selected()

	def __getitem__(self, index):
		return self.tiers[index]

	class Status:
		def __init__(self, address):
			self.missions = [self.Mission(address, i) for i in range(0, 15)]

		def __getitem__(self, index):
			return self.missions[index]

		class Mission:
			def __init__(self, address, number):
				self.unlocked = self.get_bit(address, number)
				self.completed = self.get_bit(address+2, number)
				self.high_score = dword(address + (16 * (number + 1)))

			def get_bit(self, address, number):

				if number >= 8:
					address += 1
					number = number % 8

				match number:
					case 0:
						return bit0(address)
					case 1:
						return bit1(address)
					case 2:
						return bit2(address)
					case 3:
						return bit3(address)
					case 4:
						return bit4(address)
					case 5:
						return bit5(address)
					case 6:
						return bit6(address)
					case 7:
						return bit7(address)


	class Selected:
		def __init__(self):
			self.tier = dword(0x263fbc)
			self.number = dword(0x263fd8)

