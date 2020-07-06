import time
from qshot.entities.shot.form_old.config import *

TIME_OF_DAY = time_of_day('kardemommeby')
CUSTOM_LIGHT= custom_light('kardemommeby')
ANIMATORS   = []#get_animators('kardemommeby')
ASSETS      = get_assets('kardemommeby')
PUPPETS     = get_puppets('kardemommeby', assets=ASSETS)
PUPPETS2    = get_puppets('kardemommeby', assets=ASSETS, newStyle=True)
PROPS       = get_props('kardemommeby', assets=ASSETS)
PROPS2      = get_props('kardemommeby', assets=ASSETS, newStyle=True)
SETS        = get_sets('kardemommeby', assets=ASSETS)
SETS2       = get_sets('kardemommeby', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('kardemommeby')
SAME_AS     = get_same_as('kardemommeby')


TEXTSEARCH_COLUMNS = [
    ['Title',       'title'],
    ['Description', 'description'],
    ['Location',    'location'],
    ['Time of Day', 'time_of_day']
]