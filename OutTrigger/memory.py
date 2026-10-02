from pycheevos.core.helpers import *
from pycheevos.models.generic import GameObject

game_state = dword(0x25c314)

class Memory:

	mode = dword(0x25d420)
	current_map = dword(0x25c2b8)
	selected_char = dword(0x263d38)

	total_score = dword(0x8101d8)
	total_time = dword(0x8101d4)

	def __init__(self):
		self.game_state = game_state

		self.missions = Missions(0x833e10)
		self.arcade = Arcade(0x0)


class Arcade(GameObject):

	def __init__(self, address):
		super().__init__(address)

		self.course = dword(0x263f84)
		self.level = dword(0x25bd5c)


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

