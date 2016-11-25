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

SHOTGROUP_COLORS = {
    215: (255, 19, 147) ,
    216: (175, 22, 30)  ,
    217: (176, 47, 96)  ,
    218: (255, 96, 2)   ,
    219: (61, 145, 63)  ,
    220: (0, 0, 255)    ,
    221: (61, 89, 170)  ,
    222: (29, 143, 255) ,
    223: (131, 111, 255),
    224: (138, 42, 226) ,
    225: (208, 32, 143) ,
    226: (255, 19, 147) ,
    227: (175, 22, 30)  ,
    228: (176, 47, 96)  ,
    229: (255, 96, 2)   ,
    230: (61, 145, 63)  ,
    231: (0, 0, 255)    ,
    232: (61, 89, 170)  ,
    233: (29, 143, 255) ,
    234: (131, 111, 255),
    235: (138, 42, 226) ,
    236: (208, 32, 143) ,
    237: (255, 19, 147) ,
    238: (175, 22, 30)  ,
    239: (176, 47, 96)  ,
    240: (255, 96, 2)   ,
    241: (61, 145, 63)  ,
    242: (0, 0, 255)    ,
    243: (61, 89, 170)  ,
    244: (29, 143, 255) ,
    245: (131, 111, 255),
    246: (138, 42, 226) ,
    247: (208, 32, 143) ,
    248: (255, 19, 147) ,
    249: (175, 22, 30)  ,
    250: (176, 47, 96)  ,
    251: (255, 96, 2)   ,
    252: (61, 145, 63)  ,
    253: (0, 0, 255)    ,
    254: (61, 89, 170)  ,
    255: (29, 143, 255) ,
    256: (131, 111, 255),
    257: (138, 42, 226) ,
    258: (208, 32, 143) ,
    259: (255, 19, 147) ,
    260: (175, 22, 30)  ,
    261: (176, 47, 96)  ,
    262: (255, 96, 2)   ,
    263: (61, 145, 63)  ,
    264: (0, 0, 255)    ,
    265: (61, 89, 170)  ,
    266: (29, 143, 255) ,
    267: (131, 111, 255),
    268: (138, 42, 226) ,
    269: (208, 32, 143) ,
    270: (255, 19, 147) ,
    271: (175, 22, 30)  ,
    272: (176, 47, 96)  ,
    273: (255, 96, 2)   ,
    274: (61, 145, 63)  ,
    275: (0, 0, 255)    ,
    276: (61, 89, 170)  ,
    277: (29, 143, 255) ,
    278: (131, 111, 255),
    279: (138, 42, 226) ,
    280: (208, 32, 143) }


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