import time
from qshot.entities.shot.form_old.config import *

TIME_OF_DAY = time_of_day('reven')
CUSTOM_LIGHT= custom_light('reven')
ANIMATORS   = get_animators('reven')
ASSETS      = get_assets('reven')
PUPPETS     = get_puppets('reven', assets=ASSETS)
PUPPETS2    = get_puppets('reven', assets=ASSETS, newStyle=True)
PROPS       = get_props('reven', assets=ASSETS)
PROPS2      = get_props('reven', assets=ASSETS, newStyle=True)
SETS        = get_sets('reven', assets=ASSETS)
SETS2       = get_sets('reven', assets=ASSETS, newStyle=True)

SETDRESS    = get_assets_2018('reven', 'setdress', ASSETS)
VEHICLES    = get_assets_2018('reven', 'vehicle', ASSETS)
VFX         = get_assets_2018('reven', 'vfx', ASSETS)

MATTEPAINT  = get_mattepaints('reven')
OTHER       = get_other('reven')
SHOOT_MACHINES= get_shoot_machines('reven')



TEXTSEARCH_COLUMNS = [
    ['Priority', 'priority'],
    ['Time of Day',  'time_of_day']
]