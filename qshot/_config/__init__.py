import time, os, sys
import socket as _socket
from qshot.configg.gui import look, NO_CHROME
#IS_DEV = _socket.gethostname().lower() in ('knut', 'stasjon70')


SYMLINK = 'C:/qvisten/'
TAKES_IN_SHOTDIR = True

FEATURE        = 'N:/'
FEATURE_UNC    = r'\\qfile01\feature'
COMMERCIAL     = 'P:/'
COMMERCIAL_UNC = r'\\qfile01\commercial'
PIPELINE       = 'S:/'
PIPELINE_UNC   = r'\\qfile01\pipeline'
RENDERTEMP     = r'\\qtemp\rEnDeRtEmP'
ARCHIVE        = 'R:/'
ARCHIVE_INC    = r'\\qarchive01\archive'

##if os.getenv('USERDOMAIN').lower() == 'knut':
##	FEATURE = 'D:/'

for x in (FEATURE, COMMERCIAL, ARCHIVE):
	if not x.endswith('/'):
		raise Exception('must end with /')

# ------------------------------------------------------------------------------

# debug KeyValue when setting data
PRINT_SETTING_DATA = True

# 2.3.7
HIDE_OFFLINE = False
VERSIONS_IN_SHOTLIST = 'qshot-dev' in __file__
MENU_TOP_LEVEL_SELECTION_ACTIONS = True
MENU_SHOW_RV_ACTIONS = True
TAB_NAVIGATION = True
SHOW_DUPE_BUTTON = True
CRASH_BANG_BOOM = _socket.gethostname().lower() in ('knut','stasjon70','stasjon50')
SHOW_GRID_FOCUS = False

# debug and beta settings
RAISE_ON_THUMBNAIL_FAIL = False
database = 'mysql' # changed to sqlite when running unittests
IS_DEV = 'qshot-dev' in __file__
IS_DEV2 = 'qshot-dev' in __file__
IS_MAYA = False

# debug stuff
DEMO = False
GUI_DEBUG = False
GUI_TIPS = 'qshot-dev' in __file__
COLOR_WIDGETS = False
PRINT_TIMING = False
LOCATE = False

# database
SESSION_ERROR_CALLBACK = True
CONNECTION_POOLING = True
SESSION_EVENTS = True

# refactor 2.4

def qt_thumbnail_config():
	# This script is imported while initing Qshot. THUMBNAIL_CONFIG needs to
	# import Qt, and we dont want to do that this early
	from qshot.qt import Qt # temp
	return {
		'thread':      True,
		'mouseDown':   True,
		'scrollWheel': True,
		'threadMinimum': 100,
		'scale':       True,
		'quality':     [Qt.IgnoreAspectRatio,
		                Qt.SmoothTransformation],
		'single':      True,
		'testScaling': False,
		'testImage':   False,
		'tooltip':     False
	}

THUMBNAIL_THREAD = True
THUMBNAIL_PROXY = False
THUMBNAIL_QIMAGE = True

FANCY_EXECUTE = True
FANCY_EXECUTE_LINKED_VERSIONS = True
FANCY_VERSIONS = True

OLD_SCHOOL = False # # NOTHING NEW SHIT

if OLD_SCHOOL:
	FANCY_EXECUTE = False
	FANCY_EXECUTE_LINKED_VERSIONS = False
	FANCY_VERSIONS = False

FANCY_VERSIONS = True
FANCY_DEBUG = False
FANCY_PRINT = False
FANCY_FASTLOAD_VERSIONS = 100
if not FANCY_DEBUG or OLD_SCHOOL:
	FANCY_EXECUTE_COMPARE = False
	FANCY_FIND_SHOT__COMPARE_TO_OLD = False
	FANCY_EXECUTE_LINKED_VERSIONS_DEBUG = False
	FANCY_VERSIONS_DEBUG = False
	FANCY_EXECUTE_LINKED_VERSIONS_COMPARE_WITH_OLD = False
	FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB = False
else:
	FANCY_EXECUTE_COMPARE = True
	FANCY_FIND_SHOT__COMPARE_TO_OLD = True
	FANCY_EXECUTE_LINKED_VERSIONS_DEBUG = True
	FANCY_VERSIONS_DEBUG = True
	FANCY_EXECUTE_COMPARE_SESSION_MYSQLDB = False
	FANCY_EXECUTE_LINKED_VERSIONS_COMPARE_WITH_OLD = True

SHOW_DUPE_BUTTON = True
LAZY_TABWIDGETS = True
NOTE_REDESIGN = True
NUKE_FILTERBUTTONS = True
#TAKE_STATUS_SAVE = True
NEW_STYLE_STATUSES = False
MORE_TASKFILTERS_OPTIONS____is_not = True
TASK_TOTAL = 666
SET_FOCUS_NOTE_GRID = False
NOTE_HORIZONTAL = False
LAZY_ARTIST_COMBOS = True

##THUMBNAIL_CLEANUP = True
THUMBNAILS_SUBPROCESS = False
HANDLES_V2 = True
SOLAN_REDESIGN = False
VIEW_GROUPING = True
EMIT_DATA    = True
EMIT_INDEXES = False
EMIT_VIEW    = False
INJECT = True
INFINITE_TASK_LOAD_FIX = True

NEW_WIDGETNAME_HACKS = True # deprecate

LAZY_DATA_INIT = False
BETA_DELAYED_BUILD = False
BETA_DELAYED_THUMBNAIL_DECODE = False

tag_separator = '#'
# ------------------------------------------------------------------------------

# more debug and beta settings

LOAD_SETTINGS = {
    'defer_thumbs': False,
    'defer_paint': 500,
    'extract_thumbs': 0,
    'tasks': True,
    'task_thumbnails': {
        'defer': 'all'
        }
    }

debug = {
    'build_subtabs':      True,
    'hello':              39239309,

    'print_query_timing':  PRINT_TIMING,
    'print_load_time':     PRINT_TIMING,
    'print_build_timing':  PRINT_TIMING, # deprecated in 2.4

    'reload_details_scratch': False,
    'reload_notes':        False,
    'reload_model_sort':   False,
    'reload_paint_task':   False,
    'reload_projectpaths': False,
    'reload_exploretab':   False,
    'reload_menu':         False,
    'reload_task_contextMenu': False,
    'reload_task_sidebar_queries': False,
    'reload_query_condition': False,
    'reload_dragon_create': False,
    'reload_grid_menus':   False,
    'reload_take_find':    False,
    'reload_paint_thumbnail': False,

    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':    LOCATE,
    'joinload_entities_with_notes': False,

    'show_request_as_tooltip': False
}
reload_dragon = debug['reload_dragon_create']

if not IS_DEV:
	for k in debug.keys():
		debug[k] = False

# ------------------------------------------------------------------------------



##default_project =  {'type': 'Project',
##                    'name': 'Knutsen & Ludvigsen',
##                    'code': 'knutsen',
##                    'project_type': 'Feature',
##                    'status': 'ip',
##                    'id': 408}
default_project =  {'type': 'Feature Film',
                    'name': 'Solan og Ludvig 2',
                    'code': 'solan2',
                    'project_type': 'Feature',
                    'technique': 'Stop Motion',
                    'hello238': 938983,
                    'status': 'ip',
                    'id': 409}
default_page = 'Help'

fps = 24
thumbnail_sizes = (64, 128, 240, 320, 512, 720)

_username = os.environ.get('USERNAME', os.environ.get('USER'))
cachedir = 'S:/pipeline/qscripts/db'

# ------------------------------------------------------------------------------

# gui debug helper functions
def _set_color(widget, r,g,b):
	if GUI_DEBUG:
		widget.setStyleSheet('background-color: rgb(%i,%i,%i)' % (r,g,b))



def _set_tooltip(widgets, text):
	if GUI_TIPS:
		if not isinstance(widgets, (list, tuple)):
			widgets = [widgets]
		for wdg in widgets:
			wdg.setToolTip(text)
			wdg.setStatusTip(text)

def _set_frame(widget, tooltip=''):
	from qshot.qt import QtGui
	if GUI_DEBUG:
		widget.setContentsMargins(10,10,10,10)
		widget.setFrameShape(QtGui.QFrame.StyledPanel)
		widget.setFrameShadow(QtGui.QFrame.Plain)
	else:
		widget.setContentsMargins(0,0,0,0)
		widget.setFrameShape(QtGui.QFrame.NoFrame)
	_set_tooltip(widget, tooltip)


# 0 Qt.NoFocus
# 2 Qt.ClickFocus
view_focus = 0
use_view_under_mouse = False
