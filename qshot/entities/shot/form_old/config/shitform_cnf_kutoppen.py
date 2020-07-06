import time
from qshot.entities.shot.form_old.config import *

TIME_OF_DAY = time_of_day('kutoppen2')
CUSTOM_LIGHT= custom_light('kutoppen2')
ANIMATORS   = get_animators('kutoppen2')
ASSETS      = get_assets('kutoppen2')
PUPPETS     = get_puppets('kutoppen2', assets=ASSETS)
PUPPETS2    = get_puppets('kutoppen2', assets=ASSETS, newStyle=True)
PROPS       = get_props('kutoppen2', assets=ASSETS)
PROPS2      = get_props('kutoppen2', assets=ASSETS, newStyle=True)
SETS        = get_sets('kutoppen2', assets=ASSETS)
SETS2       = get_sets('kutoppen2', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('kutoppen2')


TEXTSEARCH_COLUMNS = [
    ['Title',       'title'],
    ['Description', 'description'],
    ['Location',    'location'],
    ['Time of Day', 'time_of_day']
]