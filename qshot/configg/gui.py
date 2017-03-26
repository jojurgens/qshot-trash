import time, os
import qshot
from qshot.lib.dicts import sdict


print_calls = {
    'startup': False,
    'api.query/args': False,
    'sql.find.find_shots - query': False
}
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
	'has_movie': ['Movie', 'Cut', 'Task'],
	'has_notes': ['Asset',  'Sequence', 'Scene', 'Shot', 'Take',
                  'Version', 'Playlist', 'Cut', 'Movie', 'Assetfile', 'Task'],
	'has_text_search': ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version', 'Ticket'],
    'has_add_entity': ['Shot', 'User','Asset','Sequence','Take', 'Task'],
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
    'has_takes': ['solan', 'solan2', 'solan3', 'knerten4',
                  'hakkebakke_pilot', 'hakkebakke']
}

def hasMainTabs(config_page):
	return config_page['page_type']=='Shot'\
			   and not config_page['is_subtab']\
		       and config_page['projectname'] in ('solan2','solan3','hakkebakke', 'odd',
	                                              'hakkebakke_purgatory', 'solan3_purgatory',
	                                              'knerten4')

grids = {
    'enableDragXXX': ['Asset',qshot.ASSETFILE, 'Version', 'Shot', 'Note', 'Movie', 'Take'],
    'acceptDropXXX': ['Asset',qshot.ASSETFILE,'Sequence','Shot', 'Movie'	,
                      'Project', 'User'],
    'thumbnailRatio': {'default': 1,
                       'Project': 1.7777777,
                       'PublishEvent': 1.7777777,
                       'PublishFile': 1.7777777,
                       'Shot': 1.7777777,
                       'Scene': 1.7777777,
                       'Sequence': 1.7777777,
                       'Version': 1.7777777,
                       'Take': 1.7777777,
                       'Movie': 1.7777777,
                       'Cut': 1.7777777}
}
# dbconfig
permissions = sdict(
    edit = sdict(**{
        'Task.code': qshot.USERNAME in ('jo','joju','sylvia','georg','hege')
    }))

# a lot of misc whatever
thumbnails_always_submenu = True

if qshot.EXECUTABLE == 'rvXXXX':
	SCHEME = 'darker'
elif qshot.EXECUTABLE == 'hiero':
	SCHEME = 'hiero'
else:
	if hasattr(qshot, 'SCHEME'):
		SCHEME = qshot.SCHEME
	else:
		SCHEME = 'dark'


# http://web.njit.edu/~kevin/rgb.txt.html
if SCHEME == 'darker':
	from qshot.configg.colors.darker import *
	import qshot.configg.colors.darker as scheme
elif SCHEME == 'hiero':
	from qshot.configg.colors.hiero import *
	import qshot.configg.colors.hiero as scheme
elif SCHEME in ('dark', 'darker', 'darkest'):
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

look = scheme.look
COLORS = scheme.look.colors

layoutPrefs = {
    'accordionItemMargins': (10,6,10,15) # ltrb - 6 6 6 6
}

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




def styleSheet(what, radius=2, padding=4, paddingSide=6, color=80):

	BUTTSTYLE = ("""
	QPushButton {{
		padding-top: {padding}px;
		padding-bottom: {padding}px;
		padding-left: {paddingSide}px;
		padding-right: {paddingSide}px;
		font-size:11px;
		background: rgb({color},{color},{color});
		color: #FFF;
		border: 1px solid #373737;
		border-radius: {radius}px;
	 }}
	QPushButton::hover {{
		background: rgb(90,90,90);
		border-top: 1px solid rgb(57,81,114);
		border-bottom: 1px solid rgb(57,81,114);
	 }}
	QPushButton::pressed {{
		background: rgb(95,95,95);
		border: 1px solid rgb(57,81,114);
	 }}
	QPushButton::menu-indicator {{
		subcontrol-origin: padding;
		subcontrol-position: right center;
		left:21px;
		right:21px;
	}}""".format(**locals()))
	return BUTTSTYLE

def buttonStyle(*args, **kwarg):
	return styleSheet('boringButton', **kwarg)