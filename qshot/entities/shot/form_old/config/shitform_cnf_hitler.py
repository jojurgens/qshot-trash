import time
from qshot.entities.shot.form_old.config import *

TIME_OF_DAY = time_of_day('aukrustdoku')
CUSTOM_LIGHT= []#custom_light('aukrustdoku')
ANIMATORS   = []#get_animators('aukrustdoku')
ASSETS      = get_assets('aukrustdoku')
PUPPETS     = get_puppets('aukrustdoku', assets=ASSETS)
PUPPETS2    = get_puppets('aukrustdoku', assets=ASSETS, newStyle=True)
PROPS       = get_props('aukrustdoku', assets=ASSETS)
PROPS2      = get_props('aukrustdoku', assets=ASSETS, newStyle=True)
SETS        = get_sets('aukrustdoku', assets=ASSETS)
SETS2       = get_sets('aukrustdoku', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('aukrustdoku')


TEXTSEARCH_COLUMNS = [
    ['Title',       'title'],
    ['Description', 'description'],
    ['Location',    'location'],
    ['Time of Day', 'time_of_day']
]