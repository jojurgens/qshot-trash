import time
import qshot.sql.helpers as sqh
from qshot.gui.pages.details_config import *

TIME_OF_DAY = time_of_day('solan2')


ANIMATORS = get_animators('solan2')
ASSETS = get_assets('solan2')
SETS = get_sets('solan2', assets=ASSETS)

_PUPPETS_ONLY = '''
Solan
Ludvig
Reodor Felgen
Frimand Plosen
Melvind Snerken
Emanuel Desperados
Olram Slaapen
Olvar Kleppvold
Robot

Boy
Builder
coffeseller/shop lady
Extra woman
Felleskjop mann
Goat
Junkie
Lumberjack
Old Man
Postmann
Vusvol

crowd3 Olve
crowd4 Hugo
crowd5 Petter
crowd6 Synnove
crowd7 Cornelia
crowd8 Blom
crowd9 Liliana
'''
PUPPETS_ONLY = _PUPPETS_ONLY.strip().split('\n')

for a in ASSETS:
	if a['code'] not in PUPPETS_ONLY and a['type'].lower()=='char':
		PUPPETS_ONLY.append(a['code'])

PUPPETS = PUPPETS_ONLY + ['no backpack',
                         'no hat',
                         'backpack on',
                         'backpack off',
                         'hat on',
                         'hat off',
                         'jacket on',
                         'jacket off',
                         'bouncingboots',
                         'skates',
                         'cheeseharness',
                         'neutral head',
                         'smiling head',
                         'BouncingBoots']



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

