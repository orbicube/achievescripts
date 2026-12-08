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
	0xe: "Oedo",
	0xf: "Building",
	range(0x10, 0x12): "Training Grounds",
	0x14: "Dark Castle"
})

rp.add_lookup("Character", {
	0x0: "Jay",
	0x1: "Alain",
	0x2: "Lina",
	0x3: "Talon",
	0x4: "Neil",
	0x5: "Tereshkova",
	0x8: "Scarpin",
	0x9: "Siba",
	0xa: "Shinobi",
	0xb: "Commander",
	0xc: "D.K.",
	0xd: "Proofer",
	0xe: "Salamander",
	0xf: "Doctor-K",
	range(0x10, 0x14): "a custom character"
})

rp.add_lookup("MissionTier", {
	0x0: "Novice",
	0x1: "Intermediate",
	0x2: "Advanced"
})

rp.add_lookup("MissionPrefix", {
	0x0: "a",
	0x1: "an",
	0x2: "an"
})

rp.add_lookup("ArcadeCourse", {
	0x0: "Preparatory",
	0x1: "Novice",
	0x2: "Intermediate",
	0x3: "Advanced"
})

CHARACTER = f"@Character({mem.selected_char})"
SCORE = f"Score: @Number({mem.total_score})"
MISSIONS = "@Number(0xK833e12_0xK833e13_0xK833f06_0xK833f07_0xK833ffa_0xK833ffb)/45 Complete"

rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 0],
	f"Running the @ArcadeCourse({mem.arcade.course}) course in Arcade mode as {CHARACTER} | {SCORE}"
)


rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 1, mem.vs.team_battle == 0],
	f"Playing a Free-for-all on @Map({mem.current_map})"
)
rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 1, mem.vs.team_battle == 1],
	f"Playing a Team Battle on @Map({mem.current_map})"
)

rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 2],
	f"Playing a Network Battle on @Map({mem.current_map}) as {CHARACTER}"
)

rp.add_display([mem.game_state >= 0x27, mem.game_state <= 0x4b, mem.mode == 3],
	f"Attempting @MissionTier({mem.missions.selected.tier}) Mission @Number({mem.missions.selected.number}_v+1) as {CHARACTER} | {MISSIONS}"
)

rp.add_display([mem.game_state == 0x20, mem.mode == 0x0, mem.sub_menu == 0x3],
	f"Selecting an Arcade course")
rp.add_display([mem.game_state == 0x20, mem.mode == 0x1],
	f"Setting up a Vs. mode match")
rp.add_display([mem.game_state == 0x20, mem.mode == 0x2],
	f"Preparing for a Network Battle")
rp.add_display([mem.game_state == 0x20, mem.mode == 0x3, mem.sub_menu == 0x5],
	f"Selecting @MissionPrefix({mem.missions.selected.tier}) @MissionTier({mem.missions.selected.tier}) mission | {MISSIONS}")

rp.add_display([mem.game_state == 0x1c], "In the menus")
rp.add_display([mem.game_state == 0x4e], "Loading...")
rp.add_display([mem.game_state == 0x56], "Changing options")
rp.add_display([mem.game_state >= 0x51, mem.game_state <= 0x53], "Creating a character")

rp.add_display([], "Joining the International Counter Terrorism Special Force")

rp.save(game_id=285, title="Outtrigger RP",
	path="D:\\Games\\Emulation\\Emulators\\RALibertro\\RACache\\Data")