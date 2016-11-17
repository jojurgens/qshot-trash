import time
from qshot.gui.pages.details_config import *

TIME_OF_DAY = time_of_day('solan3')
ANIMATORS   = get_animators('solan3')
ASSETS      = get_assets('solan3')
SETS        = get_sets('solan3', assets=ASSETS)
SETS2       = get_sets('solan3', assets=ASSETS, newStyle=True)
PUPPETS     = get_puppets('solan3', assets=ASSETS)
PUPPETS2    = get_puppets('solan3', assets=ASSETS, newStyle=True)
PROPS       = get_props('solan3', assets=ASSETS)
PROPS2      = get_props('solan3', assets=ASSETS, newStyle=True)
MATTEPAINT  = get_mattepaints('solan3')
LAYERS      = get_layers('solan3')
LOCATIONS   = get_locations('solan3')


from qshot.config import SOLAN3_PUPPET_COUNT
pu1,pu2 = [],[]
for x in PUPPETS2:
	if x['shortname'] in SOLAN3_PUPPET_COUNT:
		pu1.append(x)
	else:
		pu2.append(x)
	PUPPETS2 = pu1 + [{'code': '', 'id': None, 'shortname': '', 'type': ''}] + pu2

del(x, pu1,pu2)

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


LUT = ['Interior', 'Exterior', 'Storm', 'Night']# 2.37 pushCrop

MATTEPAINT = get_mattepaints('solan2')

