from pycheevos.core.helpers import *
from pycheevos.core.constants import *
from pycheevos.models.achievement import Achievement
from pycheevos.models.set import AchievementSet
from pycheevos.models.leaderboard import Leaderboard

ach_set = AchievementSet(game_id=13650, title="Ghox")


BOSS_STAGES = [0x2a, 0x2b, 0x2c, 0x2d, 0x2e]
PRIOR_STAGES = {
	"1": 0x5
	"2L": 0xc, "2R": 0x1a,
	"3L": 0x13, "3R": 0x21,
	"4L": 0x28, "4R": 0x36,
	"5": 0x3d
}