import time
from qshot.entities.shot.form.config.old import *

TIME_OF_DAY = time_of_day('elias')
CUSTOM_LIGHT= custom_light('elias')
ANIMATORS   = []#get_animators('elias')
ASSETS      = get_assets('elias')
PUPPETS     = get_puppets('elias', assets=ASSETS)
PUPPETS2    = get_puppets('elias', assets=ASSETS, newStyle=True)
PROPS       = get_props('elias', assets=ASSETS)
PROPS2      = get_props('elias', assets=ASSETS, newStyle=True)
SETS        = get_sets('elias', assets=ASSETS)
SETS2       = get_sets('elias', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('elias')


TEXTSEARCH_COLUMNS = [
    ['Title',       'title'],
    ['Description', 'description'],
    ['Location',    'location'],
    ['Time of Day', 'time_of_day']
]