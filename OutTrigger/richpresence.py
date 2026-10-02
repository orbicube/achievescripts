from pycheevos.core.helpers import byte, word, dword
from pycheevos.models.rich_presence import RichPresence

from memory import Memory
mem = Memory()

rp = RichPresence()

rp.add_lookup("Map", {
	0x2: "Observatory",
	0x3: "Quiet Station",
	0x4: "Colosseum",
	0x5: "White Base",
	0x6: "Asian Ruins",
	0x7: "Library",
	0x8: "Old Castle",
	0x9: "Busy Station",
	0xa: "Blast Furnace",
	0xb: "Art Museum",
	0xc: "Water Sanctuary",
	range(0x10, 0x12): "Training Grounds"
	0x14: "Dark Castle"
})

rp.add_lookup("Character", {
	0x0: "Jay",
	0x1: "Alan",
	0x2: "Lina",
	0x3: "Talon",
	0x4: "Neil",
	0x5: "Tereshkova",
	0xa: "Shinobi",
	range(0x10, 0x14): "Custom Character"
})

rp.add_lookup("MissionTier", {
	0x0: "Novice",
	0x1: "Intermediate",
	0x2: "Advanced"
})

rp.add_lookup("ArcadeCourse", {
	0x0: "Preparatory",
	0x1: "Novice",
	0x2: "Intermediate",
	0x3: "Advanced"
})

CHARACTER = f"@Character({mem.selected_char})"
SCORE = f"Score: @Number({mem.total_score})"

rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 0],
	f"Running the @ArcadeCourse({mem.arcade.course}) course in Arcade Mode as {CHARACTER} | {SCORE}"
)

rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 1],
	f"Playing Vs. Mode as {CHARACTER_MAP} | Score: "
)

rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 3],
	f"Attempting @MissionTier({mem.missions.selected.tier}) Mission @Number({mem.missions.selected.number}_v+1) as {CHARACTER}"
)

rp.add_display([mem.game_state == 0x1c], "In the menus")
rp.add_display([mem.game_state == 0x4e], "Loading...")
rp.add_display([mem.game_state == 0x56], "Changing some options")

rp.add_display([], "Joining the International Counter Terrorism Special Force")

rp.save(game_id=285, title="Outtrigger RP",
	path="D:\\Games\\Emulation\\Emulators\\RALibertro\\RACache\\Data")