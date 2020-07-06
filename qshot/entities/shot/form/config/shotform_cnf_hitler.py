import time
from qshot.entities.form.shotform_config import *

TIME_OF_DAY = time_of_day('qshot_test_project')
CUSTOM_LIGHT= []#custom_light('qshot_test_project')
ANIMATORS   = []#get_animators('qshot_test_project')
ASSETS      = get_assets('qshot_test_project')
PUPPETS     = get_puppets('qshot_test_project', assets=ASSETS)
PUPPETS2    = get_puppets('qshot_test_project', assets=ASSETS, newStyle=True)
PROPS       = get_props('qshot_test_project', assets=ASSETS)
PROPS2      = get_props('qshot_test_project', assets=ASSETS, newStyle=True)
SETS        = get_sets('qshot_test_project', assets=ASSETS)
SETS2       = get_sets('qshot_test_project', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('qshot_test_project')


TEXTSEARCH_COLUMNS = [
    ['Title',       'title'],
    ['Description', 'description'],
    ['Location',    'location'],
    ['Time of Day', 'time_of_day']
]