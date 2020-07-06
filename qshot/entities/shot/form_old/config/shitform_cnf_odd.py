import time
from qshot.entities.shot.form_old.config import *

TIME_OF_DAY = time_of_day('odd')
CUSTOM_LIGHT= custom_light('odd')
ANIMATORS   = get_animators('odd')
ASSETS      = get_assets('odd')
PUPPETS     = get_puppets('odd', assets=ASSETS)
PUPPETS2    = get_puppets('odd', assets=ASSETS, newStyle=True)
PROPS       = get_props('odd', assets=ASSETS)
PROPS2      = get_props('odd', assets=ASSETS, newStyle=True)
SETS        = get_sets('odd', assets=ASSETS)
SETS2       = get_sets('odd', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('odd')