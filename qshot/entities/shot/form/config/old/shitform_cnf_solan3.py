import time
from qshot.entities.shot.form.config.old import *

TIME_OF_DAY = time_of_day('solan3')
CUSTOM_LIGHT= custom_light('solan3')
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
SHOOT_MACHINES= get_shoot_machines('solan3')
SAME_AS     = get_same_as('solan3')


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


LUT = ['Interior', 'Exterior', 'Storm', 'Night']

"""
Day - yellow #ffff00
Sunset - orange #ff6600
Blue Dusk - violet #9933ff
Blue Dawn - blue #3366ff
Cloudy Day - grey #669999
Night - Brown #993300
Space - Pink #ff00ff
Moon Day - Green #33cc33
Sunrise - Red #ff0000
"""
# Solan 3
##ANGEL_COLORS = {
##    'day':            '#ffff00', # yellow
##    'sunset':         '#ff6600', # orange
##    'blue dusk':      '#9933ff', # violet
##    'blue dawn':      '#3366ff', # blue
##    'cloudy day':     '#669999', # grey
##    'night':          '#993300', # brown
##    'space':          '#ff00ff', # pink
##    'storm':          'darkgrey', # pink
##    'moon day':       '#33cc33', # green
##    'sunrise':        '#ff0000', # red
##
####    #'Blue Dawn':      '#666633',
####    'Low Sun':        '#ff0000',
####    'Morning':        '#ff33cc',
####    #'Night':          '#0033cc',
####    'Afternoon':      '#66ff33',
####    'Before Sunrise': '#006600',
####    'Soft Sunrise':   '#ff9933',
####    #'Sunrise':        '#ff6600',
####    'Soft sunset':    '#cc99ff',
####    #'Sunset':         '#6600cc',
####    'After Sunset':   '#00ccff',
####    #'Space':          '#996633',
##}

ANGEL_COLORS = {
    #                 # sabel    # solan3
    'day':            '#adb2cf', #'#ffff00', # yellow
    'sunset':         '#d78473', #ff6600', # orange
    'blue dusk':      '#b77cf3', #'#9933ff', # violet
    'blue dawn':      '#849ed0', #'#3366ff', # blue
    'cloudy day':     '#7f9494', #'#669999', # cyanish grey
    'night':          '#8b6857', #'#993300', # brown
    'space':          '#ff00ff', # pink
    'storm':          '#22629a',
    'moon day':       '#33cc33', # green
    'sunrise':        '#fcb178', #'#ff0000', # orange

##    #'Blue Dawn':      '#666633',
##    'Low Sun':        '#ff0000',
##    'Morning':        '#ff33cc',
##    #'Night':          '#0033cc',
##    'Afternoon':      '#66ff33',
##    'Before Sunrise': '#006600',
##    'Soft Sunrise':   '#ff9933',
##    #'Sunrise':        '#ff6600',
##    'Soft sunset':    '#cc99ff',
##    #'Sunset':         '#6600cc',
##    'After Sunset':   '#00ccff',
##    #'Space':          '#996633',
}


SEQ_COLORS = {
	'q001.0': 'sandy_brown'  ,
    'q003.0': 'emerald_green'       ,
    'q004.0': 'flesh_ochre' ,
    'q005.0': 'peacock'       ,
    'q006.0': 'coral'          ,
    'q007.0': 'forest_green' ,
    'q008.0': 'orchid_medium'       ,
    'q009.0': 'warm_grey'        ,
    'q010.0': 'cobalt'       ,
    'q011.0': 'permanent_red_violet'     ,
    'q012.0': 'cornflower',
    'q013.0': 'raw_sienna'           ,
    'q014.0': 'purple_medium'     ,
    'q015.0': 'raspberry'       ,
    'q016.0': 'steel_blue'   ,
    'q017.0': 'english_red'     ,
    'q018.0': 'magenta'     ,
    'q019.0': 'manganese_blue'          ,
    'q020.0': 'royal_blue'       ,
    'q021.0': 'goldenrod_dark'     ,
    'q022.0': 'tomato'     ,
    'q024.0': 'violet_red'  ,
    'q025.0': 'dark_orange'     ,
    'q026.0': 'slate_blue_light',}