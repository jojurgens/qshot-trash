import time
from qshot.gui.pages.details_config import *

TIME_OF_DAY = time_of_day('kutoppen')
CUSTOM_LIGHT= custom_light('kutoppen')
ANIMATORS   = []#get_animators('kutoppen')
ASSETS      = get_assets('kutoppen')
PUPPETS     = get_puppets('kutoppen', assets=ASSETS)
PUPPETS2    = get_puppets('kutoppen', assets=ASSETS, newStyle=True)
PROPS       = get_props('kutoppen', assets=ASSETS)
PROPS2      = get_props('kutoppen', assets=ASSETS, newStyle=True)
SETS        = get_sets('kutoppen', assets=ASSETS)
SETS2       = get_sets('kutoppen', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('kutoppen')


TEXTSEARCH_COLUMNS = [
    ['Title',       'title'],
    ['Description', 'description'],
    ['Location',    'location'],
    ['Time of Day', 'time_of_day']
]