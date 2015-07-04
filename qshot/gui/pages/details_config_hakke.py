import time
import qshot.sql.helpers as sqh
from qshot.gui.pages.details_config import *
TIME_OF_DAY = time_of_day('hakkebakke')


ANIMATORS = get_animators('hakkebakke')
ASSETS = get_assets('hakkebakke')
SETS = get_sets(assets=ASSETS)

# ------------------------------------------------------------------------------



_PUPPETS_ONLY = '''
Bear_Bruin
Bear_Father
Bear_Mother
Claus_Climbermouse
elgen
Farm_animals
Farmer
Farmers_Wife
hannibal
Hare_Bobo
Hare_Mr
Horace_Hedgehog
krake_per
Marvin_Fox
Mouse_Grandma
Mouse_Morten
Mouse_Storehouse
Owl
Squirrel_Kids
Squirrel_Ma
Squirrel_Pa
'''
PUPPETS_ONLY = _PUPPETS_ONLY.strip().split('\n')
PUPPETS = PUPPETS_ONLY

for a in ASSETS:
	if a['code'] not in PUPPETS_ONLY and a['type'].lower()=='char':
		PUPPETS_ONLY.append(a['code'])


PROPS = '''
thing
dingdoing
'''.split('\n')
PROPS = [w for w in PROPS if w]

for a in ASSETS:
	if a['code'] not in PROPS and a['type'].lower()=='prop':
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