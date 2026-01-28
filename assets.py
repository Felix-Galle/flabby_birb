
from enum import Enum


class Assets(Enum):
    HEALTHY_BIRB = "./assets/birb/birb.png"
    UNHEALTHY_BIRB = "./assets/birb/bumb.png"
    FAT_BIRB = "./assets/birb/fat.png"
    CHONKY_BIRB = "./assets/birb/chonk.png"  
    HIGH_BIRB = "./assets/birb/weed.png"
    GROUND_BIRB = "./assets/birb/phat_boi.png"
    PIPE = "./assets/pipe/pipe.png"
    BETTER_PIPE = "./assets/pipe/better_pipe.png"
    GOOD_PIPE = "./assets/pipe/good_pipe.png"
    TREADMILL = "./assets/pipe/treadmill.png"
    BEVERAGE = "./assets/general/plonker_NRGEE.png"


class HealthLevels(Enum):
    HEALTHY = 0 # translates to the index of the Assets Enum
    UNHEALTHY = 1
    FAT = 2
    CHONKY = 3
    HIGH = 4
    
class THUNG_TYPE(Enum):
    PLAYER = 1
    PIPE = 2
    GROUND = 3
    TREADMILL = 4
    AIR = 5
    BEVERAGE = 6
    