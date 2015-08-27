import time
import qshot.sql.helpers as sqh
from qshot.gui.pages.details_config import *
TIME_OF_DAY = time_of_day('hakkebakke')


ANIMATORS = get_animators('hakkebakke')
ASSETS = get_assets('hakkebakke')
SETS = get_sets('hakkebakke', assets=ASSETS)

# ------------------------------------------------------------------------------
PUPPETS = [a['code'] for a in ASSETS if a['type'].lower()=='char']


PROPS = '''
thing
dingdoing
'''.split('\n')
PROPS = [w for w in PROPS if w]

for a in ASSETS:
	if a['code'] not in PROPS and 'prop' in a['type'].lower()=='prop':
		PROPS.append(a['code'])

NOTE = '''Dept: Anim
Dept: Art
Dept: Cam
Dept: Director
Dept: Editorial
Dept: Puppet
Type: Anim test
Type: Other test
Type: Build
Type: Redesign
Type: Redraw
Type: Edit
Type: Meeting
Type: Question
'''.split('\n')


MATTEPAINT = get_mattepaints('hakkebakke')