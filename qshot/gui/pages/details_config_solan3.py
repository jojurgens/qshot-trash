import time
from qshot.gui.pages.details_config import *

TIME_OF_DAY = time_of_day('solan3')

ANIMATORS= get_animators('solan3')
ASSETS   = get_assets('solan3')
ASSETS   = get_assets('solan3')
SETS     = get_sets('solan3', assets=ASSETS)
SETS2    = get_sets('solan3', assets=ASSETS, newStyle=True)
PUPPETS  = get_puppets('solan3', assets=ASSETS)
PUPPETS2 = get_puppets('solan3', assets=ASSETS, newStyle=True)
PROPS    = get_props('solan3', assets=ASSETS)
PROPS2   = get_props('solan3', assets=ASSETS, newStyle=True)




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

