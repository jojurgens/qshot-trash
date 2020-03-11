import time
from  qshot import api


def getPageConfig(projectname, refresh=False):
	if 'solan3' in projectname:
		import qshot.sm.gui.shotform_config.shotform_cnf_solan3 as pageConfig
	elif 'solan' in projectname:
		import qshot.sm.gui.shotform_config.shotform_cnf_solan2 as pageConfig
	elif 'hakke' in projectname:
		import qshot.sm.gui.shotform_config.shotform_cnf_hakke as pageConfig
	elif 'elias' in projectname:
		import qshot.sm.gui.shotform_config.shotform_cnf_elias as pageConfig
	elif 'kutoppen' in projectname:
		import qshot.sm.gui.shotform_config.shotform_cnf_kutoppen as pageConfig
	elif 'sabeltann' in projectname:
		import qshot.sm.gui.shotform_config.shotform_cnf_sabeltann as pageConfig
	elif projectname=='odd':
		import qshot.sm.gui.shotform_config.shotform_cnf_odd as pageConfig
	elif projectname=='knutsen2':
		import qshot.sm.gui.shotform_config .shotform_cnf_knutsen2 as pageConfig
	elif projectname=='reven':
		import qshot.sm.gui.shotform_config .shotform_cnf_reven as pageConfig
	elif projectname=='kardemommeby':
		import qshot.sm.gui.shotform_config .shotform_cnf_kardemommeby as pageConfig
	else:
		import qshot.sm.gui.shotform_config.shotform_cnf_hitler as pageConfig
	if refresh:
		reload(pageConfig) # ok
	return pageConfig


HOTKEYS = False
CONFIG = {
    'shot_group': {
        'hotkey': 'Alt+G',
        'name': 'Shot Group',
        'help': u'Collection of shots with the same setup.',
    },
    'tagstr': {
        'hotkey': 'Alt+T',
        'name': 'Tags',
        'help': u'Use tags to identify and search for shots more easily. Separate each tag with a comma.',
    },
    'f_sm_passes':{
        'hotkey': 'Alt+S',
        'name': 'Layers to shoot',
        'help': u'Required layers - Anim and Cleanup are default on <i>all</i> shots<br>so adding them here isn\'t necessary.',
    },
    'f_sm_anim':{
        'hotkey': 'Alt+A',
        'name': 'Animation comments',
        'help': u'Comments for the animator',
    },
    'f_sm_camera':{
        'hotkey': 'Alt+C',
        'name': 'Camera/Light comments',
        'help': 'General photography<br>and lighting comments',
    },
    'f_sm_moco':{
        'hotkey': 'Alt+M',
        'name': 'Camera Move Comments',
        'help': u'Camera move info',
    },
    'f_sm_notes':{
        'hotkey': 'Alt+N',
        'name': 'Notes',
        'help': ('General comments)'),
    },
    'f_sm_prop_anim':{
        'hotkey': 'Alt+O',
        'name': 'Animated Prop list',
        'help': u'Assign props to shot',
    },
    'f_sm_puppet':{
        'hotkey': 'Alt+P',
        'name': 'Puppet list',
        'help': 'Assign puppets to shot',
    },
    'f_sm_rig':{
        'hotkey': 'Alt+R',
        'name': 'Rig comments',
        'help': '',
    },
    'f_sm_set':{
        'hotkey': 'Alt+E',
        'name': 'Set Comments',
        'help': 'Set comments',
    },
    'f_location':{
        'name': 'Location',
        'help': 'Which set to use',
    },
    'f_sm_vfx':{
        'hotkey': 'Alt+V',
        'name': 'Vfx Comments',
        'help': '',
    },
    'f_time_of_day':{
        'hotkey': 'Alt+D',
        'help': 'Time of day',
    },
    'f_title':{
        'hotkey': 'Alt+I',
        'help': '',
    },
    'gridCombo':{
        'help': ('Select shot to display, out of the list of<br>'
                 'shots that match the current filters'),
        'offset_y': 20
    },
    'pushButton':{
        'help': ('Duplicate the current<br>'
                 'shot, including all data<br>'
                 '(except notes)'),
        'offset_x': -80,
        'offset_y': 15
    },
    'pushButton_5':{
        'help': 'Copy/Paste all data (except notes)<br>from one shot to another',
        'offset_x': -20,
        'offset_y': 20
    },
    'tearOff_2':{
        'help': 'Show <br>movie in<br>separate<br>window',
        'offset_x': -40,
        'offset_y': 20
    },
    'thumbnailContainer':{
        'help': ('Filmstrip thumbnail. Drag mouse horizontally to<br>'
                 '"scrub" the shot. Click to see the Quicktime'),
        'offset_x': 20,
        'offset_y': 30
    },

    'comboBox_4': {
        'help': u'Rv and Quicktime<br>playback settings',
        'offset_x': -33,
        'offset_y': 15
    },

    # more things used by columns
    'edit_in': ('The in point of the shot, relative to the whole sequence.'),
    'edit_out': ('The out point of the shot, relative to the whole sequence.'),
    'cut_in': ('The in point of the shot, excluding handles. On Solan2, each shot has 10 frames '
               'handles, so the real starting frame is always 11.'),
    'cut_out': ('The out point of the shot, excluding handles.'),
}


##TIME_OF_DAY = ['Dawn',
##               'Soft Sunrise',
##               'Sunrise',
##               'Morning',
##               'Noon',
##               'Day',
##               'Day, sunshine',
##               'Day, cloudy',
##               'Day, dark',
##               'Low Sun',
##               'Afternoon',
##               'Sunset',
##               'Evening',
##               'Night']

def time_of_day(projectname):
	_tits_of_day1 = ['day',
	                 'sunset',
	                 'blue dusk',
	                 'blue dawn',
	                 'cloudy day',
	                 'night',
	                 #'space',
	                 'storm',
	                 'moon day',
	                 'sunrise']

	_tits_of_day2 = api.execute_query(
	    ("SELECT time_of_day FROM shot "
	     "WHERE projectname='%s'") % projectname)
	_tits_of_day2 = [x['time_of_day'] for x in _tits_of_day2 if x['time_of_day']]
	return sorted(set(_tits_of_day1 + _tits_of_day2))


def custom_light(projectname):
	custom_light = api.execute_query(
	    ("SELECT sm_custom_light FROM shot "
	     "WHERE projectname='%s' "
	     "GROUP BY sm_custom_light") % projectname)
	return [x['sm_custom_light'] for x in custom_light if x['sm_custom_light']]


def get_animators(projectname):
	if projectname=='solan3':
		return ['Anna','Bob','Boris','Eirik','Ignacio','Marcos','Pablo',
		        'Simon','Teresa','Todor']
	ANIMATORS = api.execute_query((
	    "SELECT animator FROM Take "
	    "WHERE projectname='%s' AND retired=0 AND animator IS NOT NULL "
	    "GROUP BY animator ORDER BY animator") % projectname)
	ANIMATORS = [x['animator'] for x in ANIMATORS]
	return ANIMATORS

# ------------------------------------------------------------------------------

def get_assets(projectname):
	assets = api.execute_query(
	    ("SELECT id, code, shortname, type FROM Asset "
	     "WHERE projectname='%s' AND retired=0 "
	     "ORDER BY code") % projectname,
	    query_name = 'q::%s details_config.get_assets #899dw3' % projectname)
	return [x for x in assets if x['type']]

def get_puppets(projectname, assets=None, newStyle=False):
	if projectname and not assets:
		assets = get_assets(projectname)
	if newStyle:
		return [x for x in assets if x['type'].lower()=='char']
	else:
		return [x['code'] for x in assets if x['type'].lower()=='char']

def get_props(projectname, assets=None, newStyle=False):
	if projectname and not assets:
		assets = get_assets(projectname)
	if newStyle:
		return [x for x in assets if 'prop' in x['type'].lower()]
	else:
		return [x['code'] for x in assets if 'prop' in x['type'].lower()]

def get_sets(projectname, assets=None, newStyle=False):
	if projectname and not assets:
		assets = get_assets(projectname)
	if newStyle:
		return [x for x in assets if x and x['type'] and x['type'].lower()=='set']
	else:
		return [x['code'] for x in assets if x and x['type'] and x['type'].lower()=='set']

def get_assets_2018(projectname, assettype, assets):
	if projectname and not assets:
		assets = get_assets(projectname)
	return [x for x in assets if x and x['type'] and x['type'].lower()==assettype]


def get_other(projectname, assets=None):
	if projectname and not assets:
		assets = get_assets(projectname)
	return [x for x in assets if x and x['type']
	        and x['type'].lower() not in ('set','char','prop')]

def get_mattepaints(projectname):
	query = ("SELECT sm_mattepaint FROM shot WHERE projectname = '%s'"
	         " AND sm_mattepaint IS NOT NULL and sm_mattepaint!='' AND seqname!='q666.0'"
	         " GROUP BY sm_mattepaint ORDER BY sm_mattepaint" \
		                      % projectname)
	return [x['sm_mattepaint'].strip() for x in api.execute_query(query) if x['sm_mattepaint']]

def get_layers(projectname):
	query = ("SELECT sm_passes FROM shot WHERE projectname='%s'"
	         " AND sm_passes IS NOT NULL and sm_passes!='' AND seqname!='q666.0'"
	         " GROUP BY sm_passes") % projectname
	result = []
	for x in api.execute_query(query):
		#for y in x.split('\n'):
		result.extend([y for y in x['sm_passes'].split('\n')])
	result = [x.strip() for x in result if x.strip()]
	result = sorted(set(result), key=lambda x: x.lower())
	return result


def get_locations(projectname):
	query = ("SELECT location FROM shot WHERE projectname='%s'"
	         " AND location IS NOT NULL and location!='' AND seqname!='q666.0'"
	         " GROUP BY location ORDER BY location") % projectname
	return [x['location'].strip() for x in api.execute_query(query) if x['location']]

def get_shoot_machines(projectname):
	query = ("SELECT machine FROM Take WHERE projectname='%s'"
	         " AND take.retired=0 AND machine!='' AND machine IS NOT NULL"
	         " AND machine NOT IN ('stasjon70','stasjon75')"
	         " GROUP BY machine ORDER  BY machine") % projectname
	return [x['machine'].strip() for x in api.execute_query(query) if x['machine']]

def get_stuff(projectname, column):
	query = ("SELECT {column} FROM Take WHERE projectname='{projectname}'"
	         " AND take.retired=0 AND {column}!='' AND {column} IS NOT NULL"
	         " GROUP BY {column}").format(**locals())
	result = [x[column].strip() for x in api.execute_query(query)]
	result.sort(key=lambda v: v.lower())
	return [x for x in result if x]

LUT = ['Interior', 'Exterior', 'Night']
MOCO = '''
crane
dolly
forward
backwards
back
up
down
left
right
focus
follow
jib
pan
parallel
POV
pull
shift
slide
slow
switch
tilt
tilt-pan
pan-tilt
track
zoom'''.split('\n')
MOCO = [w for w in MOCO if w]

PASSES = ['foreground', 'background', 'checkerboard']
LAYERS = []
LOCATIONS = []

TEXTSEARCH_COLUMNS = [
    #['Title',         'title'],
    ['Notes',         'sm_notes'],
    ['Animation',     'sm_anim'],
    ['Layers',        'sm_passes'],
    ['Set Comments',  'sm_set'],
    ['Description',   'description'],
    ['Location',      'location'],
    ['Camera',        'sm_camera'],
    ['Camera Move',   'sm_moco'],
    ['Dialogue Norw', 'dialogue'],
    ['Dialogue Eng',  'dialogue_english']
]

# Which columns to show by default in Shot Form's grid
GRID_VISIBLE_COLUMNS = ['thumbnail',
                        'code',
                        'title',
                        'tagstr',
                        'cut_duration',
                        'sm_notes',
                        'location',
                        'time_of_day',
                        'sm_puppet',
                        'sm_puppet_count',
                        'sm_anim',
                        'sm_set',
                        'sm_prop_anim',
                        'sm_rig',
                        'sm_camera',
                        'sm_moco',
                        'sm_mattepaint',
                        'sm_vfx',
                        'vfx_chromakey',
                        'vfx_mattepainting',
                        'vfx_setextension',
                        'vfx_rigremoval',
                        'vfx_tracking',
                        'vfx_cg',
                        'vfx_roto',
                        'vfx_prep',
                        'vfx_deflicker',
                        'vfx_5k',
                        'vfx_comp',
                        'updated_by_str',
                        'updated_at']

if __name__=='__main__':
	for func in (time_of_day, get_animators, get_assets, get_puppets, get_props, get_sets,
	             get_assets, get_other, get_mattepaints, get_layers,
				 get_locations, get_shoot_machines): # get_assets_2018, get_stuff
		func('solan3')