import time
from qshot.sm.gui.shotform_config import *

TIME_OF_DAY = time_of_day('sabeltann')
CUSTOM_LIGHT= custom_light('sabeltann')
ANIMATORS   = get_animators('sabeltann')
ASSETS      = get_assets('sabeltann')
PUPPETS     = get_puppets('sabeltann', assets=ASSETS)
PUPPETS2    = get_puppets('sabeltann', assets=ASSETS, newStyle=True)
PROPS       = get_props('sabeltann', assets=ASSETS)
PROPS2      = get_props('sabeltann', assets=ASSETS, newStyle=True)
SETS        = get_sets('sabeltann', assets=ASSETS)
SETS2       = get_sets('sabeltann', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('sabeltann')
OTHER       = get_other('sabeltann')
SHOOT_MACHINES= get_shoot_machines('sabeltann')