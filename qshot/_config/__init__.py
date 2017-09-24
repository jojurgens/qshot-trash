import time, os, sys
import socket as _socket
from qshot.configg.gui import look, NO_CHROME
SHITBANG_SPLITTER = True

SYMLINK = 'C:/qvisten/'
TAKES_IN_SHOTDIR = True

FEATURE        = 'N:/'
FEATURE_UNC    = r'\\qfile01\feature'
GRINI          = 'G:/'
GRINI_UNC      = r'\\smfile01\feature'
COMMERCIAL     = 'P:/'
COMMERCIAL_UNC = r'\\qfile01\commercial'
PIPELINE       = 'S:/'
PIPELINE_UNC   = r'\\qfile01\pipeline'
RENDERTEMP     = r'\\qtemp\rEnDeRtEmP'
ARCHIVE        = 'R:/'
ARCHIVE_INC    = r'\\qarchive01\archive'

for x in (FEATURE, COMMERCIAL, ARCHIVE):
	if not x.endswith('/'):
		raise Exception('driveletter paths must end with /')

class drives:
	feature         = FEATURE
	feature_unc     = FEATURE_UNC
	grini           = GRINI
	grini_unc       = GRINI_UNC
	commercial      = COMMERCIAL
	commercial_unc  = COMMERCIAL_UNC
	pipeline        = PIPELINE
	pipeline_unc    = PIPELINE_UNC
	rendertemp      = RENDERTEMP
	archive         = ARCHIVE
	archive_inc     = ARCHIVE_INC

##if os.getenv('USERDOMAIN').lower() == 'knut':
##	FEATURE = 'D:/'


# ------------------------------------------------------------------------------

class ArgumentError(Exception):
	pass
class UserError(Exception):
	pass
class ShotgunError(Exception):
	pass
class DatabaseError(Exception):
	pass

# ------------------------------------------------------------------------------

# 2.5
TEXT_SEARCH_DELAY = None
OMINIBAR_SHOTSEARCH = False
CREATE_TAKE_REFACTOR = False #'qshot-dev' in __file__
NOTE_REDESIGN = False
VERSION_PATHXX_SPLIT_ROOT = True

RV_FULLSCREEN = False #'qshot-dev' in __file__
VERSIONS_IN_SHOTLIST = True # shit, this was off all this time!
MENU_SHOW_RV_COMMANDS = False
MENU_TOP_LEVEL_SELECTION_ACTIONS = False
MENU_SHOW_RV_ACTIONS = True
TAB_NAVIGATION = True
SHOW_DUPE_BUTTON = True

# page emits page_selected
CRASH_BANG_BOOM = _socket.gethostname().lower() in ('knut','stasjon70','stasjon75')

SHOW_GRID_FOCUS = False
SINGLECLICK_CHECKBOX = _socket.gethostname().lower() in ('knut','stasjon75','sm01')

# debug and beta settings
RAISE_ON_THUMBNAIL_FAIL = False
database = 'mysql' # changed to sqlite when running unittests
IS_DEV = False
IS_DEV2 = _socket.gethostname().lower() in ('knut', 'stasjon70')
IS_MAYA = False

# debug stuff
DEMO = False
GUI_DEBUG = False
GUI_TIPS = IS_DEV2
LOCATE = IS_DEV2
COLOR_WIDGETS = False
PRINT_TIMING = False

# database
SESSION_ERROR_CALLBACK = True
CONNECTION_POOLING = True
SESSION_EVENTS = True
CATCH_SQL_COMMIT_ERRORS = 'qshot-dev' not in __file__

# refactor 2.4
FANCY_EXECUTE = False
FANCY_EXECUTE_DEBUG = False
FANCY_FIND = False
FANCY_FIND_DEBUG = False
LAZY_TABWIDGETS = False

DEPRECATE_OLD_FIND = True
##DEPRECATE_OLD_FIND___ensure_it_works = True

NUKE_FILTERBUTTONS = True
TAKE_STATUS_SAVE = True
DELEGATE_COLOR_REFACTOR = 'qshot-dev' in __file__
MORE_TASKFILTERS_OPTIONS = True
TASK_TOTAL = [0,666][True]
SET_FOCUS_NOTE_GRID = False
NOTE_HORIZONTAL = 'rv' in sys.executable.lower()
#NOTE_HORIZONTAL  = True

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
process_events = False
process_events_on_row_select = False # DEPRECATED AND DEAD 2014-10-04

SAVE_SIDEBAR_SETTINGS = True

LAZY_DATA_INIT = False
BETA_DELAYED_BUILD = False
BETA_DELAYED_THUMBNAIL_DECODE = False

MULTI_EXPOSURE = False # Take paths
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
    'print_build_timing':  PRINT_TIMING,
    'print_load_time':     PRINT_TIMING,

    'reload_details_scratch': False,
    'reload_notes':        True,
    'reload_model_sort':   False,
    'reload_paint_task':   False,
    'reload_projectpaths': False,
    'reload_exploretab':   False,
    'reload_reader':       False,
    'reload_menu':         False,
    'reload_task_contextMenu': False,
    'reload_query_condition': False,
    'reload_dragon_create': False,
    'reload_grid_menus':   False,
    'reload_take_find':    False,
    'reload_paint_thumbnail': False,

    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':    LOCATE,
    'joinload_entities_with_notes': False,

    'show_request_as_tooltip': False,

    'print_query_filter_shots_by_assets': True
}
reload_dragon = debug['reload_dragon_create']

if not IS_DEV:
	for k in debug.keys():
		debug[k] = False

# ------------------------------------------------------------------------------

default_project =  {
        'code': 'solan3',
        'id': 1000,
        'name': 'Solan og Ludvig 3',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'status': 'Active',
        'config': {},
        'hello238': 'qshot.config.default_projects'}

no_project = {'code': 'HACK SHIT',
              'id': -1,
              'technique': 'HACK SHIT',
              'config': {},
              'hello238': 'qshot._config.__init__'}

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

SOLAN3_PUPPET_COUNT = ['So','SoSu','Lu','LuSu','Re',
                       'Vi','ViSu','Wid','Plo','Em']