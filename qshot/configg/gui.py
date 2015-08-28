import time, os
import qshot
from qshot.lib.dicts import sdict
class UserError(Exception):
	pass
class DatabaseError(BaseException):
	pass


CUSTOM_STYLESHEETS = True
if qshot.EXECUTABLE == 'rv':
	SCHEME = 'rv'
elif qshot.EXECUTABLE == 'hiero':
	SCHEME = 'hiero'
else:
	SCHEME = 'dark'

print_calls = {
    'startup': False,
    'api.query/args': False,
    'sql.find.find_shots - query': False
}
sql_echo = False
sql_echo_updates = False
note_space = True

default_page_config = {
    'auto_load': False,
    'viewLayout_box': True,
    'viewLayout_card': True,
    'has_toolbar': True,
    'has_sidebar': False,
    'has_details': False,
    'has_subtabs': False,
    'has_notes':   False,
    'sidebar_width': 250,
    'textsearch_delay': {'default': 0.6,
                         'Shot': 1},
    'textsearch_minimumLength': {'default': 2,
                                 'Asset': 1,
                                 'User': 1}
}

pages = {
	#'has_gallery': ['Project', 'Asset', 'Sequence', 'Shot', 'Take'],
	'has_movie': ['Movie', 'Cut'],
	'has_notes': ['Asset', 'Task', 'Shot', 'Cut'],
	'has_text_search': ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version', 'Ticket'],
    'has_add_entity': ['Shot', 'User','Asset','Sequence','Take'],
    'has_edit_entity': ['Take'],
    'has_open_dir':   ['Asset','Sequence','Take','Shot','Version'],
    'has_tabs': ['Shot'],
    'has_details_tabXXX': ['Shot'],
    'has_retire': ['Asset', 'Shot', 'Version', 'Task','Take'],
    'has_editMenu': ['Shot'],
}
if 'qshot-dev' in __file__:
	pages['has_retire'].append('Sequence')

projects = {
    'has_takes': ['solan', 'solan2', 'solan2_animatic4', 'solan2_animatic35',
                  'hakkebakke_pilot']
}


def get_gui_config(page_type, project, what, **kwargs):
##	if what=='solan_sidebar_hack'\
##		and page_type=='Shot' and project['code'] \
##	    in ('solan2_animatic35','solan2_animatic2','solan2_animatic4','hakkebakke'):
##		return True
	if what=='main_area_tabs_for_fucks_sake':
		what
	if what=='main_area_tabs_for_fucks_sake'\
	   and (project and ('solan' in project['code'] or project['code']=='hakkebakke'))\
	   and page_type=='Shot':
		return True
	return False

grids = {
    'enableDragXXX': ['Asset','Assetfile', 'Version', 'Shot', 'Note', 'Movie', 'Take'],
    'acceptDropXXX': ['Asset','Assetfile','Sequence','Shot', 'Movie'	,
                      'Project', 'User'],
    'thumbnailRatio': {'default': 1,
                       'Project': 1.7777777,
                       'Shot': 1.7777777,
                       'Scene': 1.7777777,
                       'Sequence': 1.7777777,
                       'Version': 1.7777777,
                       'Take': 1.7777777,
                       'Movie': 1.7777777,
                       'Cut': 1.7777777}
##    'dropFileTypes': {
##        'Assetfile': ['image'],
##        'Asset': ['image','movie','scene','folder'],
##        'Sequence': ['image','movie','scene','folder'],
##    }
}

_USR = os.getenv('USER', os.getenv('USERNAME'))
permissions = sdict(
    edit = sdict(**{
        'Task.code': _USR in ('jo','joju','sylvia','georg','hege')
    }))

# a lot of misc whatever
thumbnails_always_submenu = True

# http://web.njit.edu/~kevin/rgb.txt.html

if SCHEME == 'rv':
	from qshot.configg.colors.rv import *
	import qshot.configg.colors.rv as scheme
elif SCHEME == 'hiero':
	from qshot.configg.colors.hiero import *
	import qshot.configg.colors.hiero as scheme
elif SCHEME in ('dark', 'darker'):
	from qshot.configg.colors.dark import *
	import qshot.configg.colors.dark as scheme
elif SCHEME == 'tooDark':
	from qshot.configg.colors.black import *
elif SCHEME == 'light':
	from qshot.configg.colors.light import *
	import qshot.configg.colors.light as scheme
elif SCHEME == 'motif':
	from qshot.configg.colors.motif import *
	import qshot.configg.colors.motif as scheme

look = scheme.ding_dong_diddle(scheme.look)


blueButton = """QPushButton {
	padding: 4px;
    padding-left:4px;
    padding-right:4px;
	font-weight: bold;
    background: #4479BA;
    color:  white;
    border: solid 1px #20538D;
    border-radius: 4px;
 }
QPushButton::hover {
    background: orange;
	color: black;
 }
QPushButton::disabled {
    background:  rgb(85,85,85);
	color:  rgb(125,125,125);
 }"""

grayButton = """QPushButton {
	padding: 5px;
	font-weight: bold;
    background: rgb(100,100,100);
    color: #FFF;
    border: solid 1px #20538D;
    border-radius: 4px;
 }
QPushButton::hover {
    background: orange;
	color: black;
 }
QPushButton::checked {
    background: red;
	color: white;
 }
QPushButton::disabled {
    background:  rgb(85,85,85);
	color:  rgb(125,125,125);
 }"""