import time
from qshot.entities.shot.form.config.old import *

TIME_OF_DAY = time_of_day('solan2')
CUSTOM_LIGHT= custom_light('solan2')
ANIMATORS= get_animators('solan2')
ASSETS   = get_assets('solan2')
ASSETS   = get_assets('solan2')
SETS     = get_sets('solan2', assets=ASSETS)
SETS2    = get_sets('solan2', assets=ASSETS, newStyle=True)
PUPPETS  = get_puppets('solan2', assets=ASSETS)
PUPPETS2 = get_puppets('solan2', assets=ASSETS, newStyle=True)
SHOOT_MACHINES= get_shoot_machines('solan2')
SAME_AS     = get_same_as('solan2')

PROPS = '''
code
backpack_reodor
Camera
campUtilities_reodor
Cheese wheel
cheeseHarness_solan
coffe_wagon
inv BouncingBoots
Inv Bridge
Inv Cheesegrater
inv CheeseMaker
Inv Hanglider
Inv PlatformLift
Inv Racewagon
Inv Radio Transmitters
Inv sailSledge
Inv Television
Inv Toolbox

BouncingBoots
Bridge
Cheesegrater
CheeseMaker
Hanglider
PlatformLift
Racewagon
Radio Transmitters
sailSledge
Television
Toolbox

knife skates
Motocycle Bob
Press Robot_new
Relsafus
Sculpture Kleppvold
Sonar
The Map
Tractor
Wheelbarrow
wine opener
'''.split('\n')
PROPS = [w for w in PROPS if w]
PROPS2 = []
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


LUT = ['Interior', 'Exterior', 'Storm', 'Night']# 2.37 pushCrop

MATTEPAINT = get_mattepaints('hakkebakke')

