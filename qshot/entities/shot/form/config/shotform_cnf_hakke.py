import time
from qshot.entities.form.shotform_config import *

TIME_OF_DAY = time_of_day('hakkebakke')
CUSTOM_LIGHT= custom_light('hakkebakke')
ANIMATORS   = get_animators('hakkebakke')
ASSETS      = get_assets('hakkebakke')
PUPPETS     = get_puppets('hakkebakke', assets=ASSETS)
PUPPETS2    = get_puppets('hakkebakke', assets=ASSETS, newStyle=True)
PROPS       = get_props('hakkebakke', assets=ASSETS)
PROPS2      = get_props('hakkebakke', assets=ASSETS, newStyle=True)
SETS        = get_sets('hakkebakke', assets=ASSETS)
SETS2       = get_sets('hakkebakke', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('hakkebakke')
SHOOT_MACHINES= get_shoot_machines('hakkebakke')
SAME_AS     = get_same_as('hakkebakke')