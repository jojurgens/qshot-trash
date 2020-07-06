import time
from qshot.entities.shot.form_old.config import *

TIME_OF_DAY = time_of_day('knutsen2')
CUSTOM_LIGHT= custom_light('knutsen2')
ANIMATORS   = []#get_animators('knutsen2')
ASSETS      = get_assets('knutsen2')
PUPPETS     = get_puppets('knutsen2', assets=ASSETS)
PUPPETS2    = get_puppets('knutsen2', assets=ASSETS, newStyle=True)
PROPS       = get_props('knutsen2', assets=ASSETS)
PROPS2      = get_props('knutsen2', assets=ASSETS, newStyle=True)
SETS        = get_sets('knutsen2', assets=ASSETS)
SETS2       = get_sets('knutsen2', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('knutsen2')


TEXTSEARCH_COLUMNS = [
    ['Title',       'title'],
    ['Description', 'description'],
    ['Location',    'location'],
    ['Time of Day', 'time_of_day']
]