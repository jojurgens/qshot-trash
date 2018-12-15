import time, os, sys
import socket as _socket
import qshot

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

# ------------------------------------------------------------------------------
# QGRID
LAZY_LOAD_VERSIONS = 100
# ------------------------------------------------------------------------------

PRINT_SETTING_DATA = True # entity_grid, delegates, model

TASK_LIMIT_BANG = False # reader_new
##QUICKFILTERS = False
##FLICKCHARM = False

##ASSET_SUBTASKS = False
##TOTAL_THUMBNAIL_REFACTOR = 'qshot-dev' in __file__
##VERSION_PATHXX_SPLIT_ROOT = 'qshot-dev' in __file__
##THUMBNAILS_REFACTOR_2_5 = 'qshot-dev' in __file__
VERSIONS_IN_SHOTLIST = True # shit, this was off all this time!
MENU_SHOW_RV_COMMANDS = False
MENU_TOP_LEVEL_SELECTION_ACTIONS = False
MENU_SHOW_RV_ACTIONS = True

# page emits page_selected
##CRASH_BANG_BOOM = _socket.gethostname().lower() in ('knut','stasjon70','stasjon75')

SHOW_GRID_FOCUS = False

# debug and beta settings
RAISE_ON_THUMBNAIL_FAIL = False
database = 'mysql' # changed to sqlite when running unittests
IS_DEV = 'qshot-dev' in __file__
IS_BETA = 'qshot_beta' in __file__
IS_MAYA = False

# debug stuff
DEMO = False
GUI_DEBUG = False
GUI_TIPS = IS_DEV

##LOCATE = False
PRINT_TIMING = False



FANCY_PRINT = False
FANCY_FASTLOAD_VERSIONS = 50
SHOW_DUPE_BUTTON = True
#LAZY_TABWIDGETS = True
##NEW_STYLE_STATUSES = False
MORE_TASKFILTERS_OPTIONS____is_not = True
TASK_TOTAL = [0,666][True]
LAZY_ARTIST_COMBOS = True
SOLAN_REDESIGN = False
VIEW_GROUPING = True
INJECT = True
INFINITE_TASK_LOAD_FIX = True

NEW_WIDGETNAME_HACKS = True # deprecate

LAZY_DATA_INIT = False
BETA_DELAYED_THUMBNAIL_DECODE = False
HIGHLIGHT_ACTIVE_CELL = False

tag_separator = '#'

DESTROY_VLC = True
# ------------------------------------------------------------------------------

QSDEV = 'qshot-dev' in __file__
JODEV = os.getenv('USER', os.getenv('USERNAME')).lower()=='jo'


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
    'sql_ignore_error_and_reconnect': 'qshot-dev' in __file__,
    'build_subtabs':      True,
    'hello':              39239309,

    'print_query_timing':  PRINT_TIMING,
    'print_load_time':     PRINT_TIMING,
    'print_build_timing':  PRINT_TIMING, # deprecated in 2.4

    'reload_details_scratch': False,
    'reload_model_sort':   False,
    'reload_paint_task':   False,
    'reload_projectpaths': False,
    'reload_exploretab':   False,
    'reload_menu':         False,
    'reload_task_contextMenu': False,
    'reload_query_condition': False,
    'reload_dragon_create': False,
    'reload_grid_menus':   False,
    'reload_paint_thumbnail': False,

    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':    False,

    'print_unknown_callers': False,
    #'joinload_entities_with_notes': False, depr

    'rightTabs_border': False,

    'print_query_filter_shots_by_assets': False
}
reload_dragon = debug['reload_dragon_create']

if not IS_DEV and not IS_BETA:
	for k in debug.keys():
		debug[k] = False

# ------------------------------------------------------------------------------

default_page = 'Help'

fps = 24
#thumbnail_sizes = (64, 128, 240, 320, 512, 720)

_username = os.environ.get('USERNAME', os.environ.get('USER'))
cachedir = 'S:/pipeline/qscripts/db'

# ------------------------------------------------------------------------------

# gui debug helper functions
def _set_color(widget, r,g,b):
	if GUI_DEBUG:
		widget.setStyleSheet('background-color: rgb(%i,%i,%i)' % (r,g,b))



def _set_tooltip(widgets, text):
	if GUI_TIPS and text:
		if not isinstance(widgets, (list, tuple)):
			widgets = [widgets]
		for wdg in widgets:
			if hasattr(wdg, 'setToolTip'):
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



# =============================================================================

import time, os, sys
import socket as _socket
import qshot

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

# ------------------------------------------------------------------------------
# QGRID
LAZY_LOAD_VERSIONS = 100
# ------------------------------------------------------------------------------

PRINT_SETTING_DATA = True # entity_grid, delegates, model

TASK_LIMIT_BANG = False # reader_new
##QUICKFILTERS = False
##FLICKCHARM = False

##ASSET_SUBTASKS = False
##TOTAL_THUMBNAIL_REFACTOR = 'qshot-dev' in __file__
##VERSION_PATHXX_SPLIT_ROOT = 'qshot-dev' in __file__
##THUMBNAILS_REFACTOR_2_5 = 'qshot-dev' in __file__
VERSIONS_IN_SHOTLIST = True # shit, this was off all this time!
MENU_SHOW_RV_COMMANDS = False
MENU_TOP_LEVEL_SELECTION_ACTIONS = False
MENU_SHOW_RV_ACTIONS = True

# page emits page_selected
##CRASH_BANG_BOOM = _socket.gethostname().lower() in ('knut','stasjon70','stasjon75')

SHOW_GRID_FOCUS = False

# debug and beta settings
RAISE_ON_THUMBNAIL_FAIL = False
database = 'mysql' # changed to sqlite when running unittests
IS_DEV = 'qshot-dev' in __file__
IS_BETA = 'qshot_beta' in __file__
IS_MAYA = False

# debug stuff
DEMO = False
GUI_DEBUG = False
GUI_TIPS = IS_DEV

##LOCATE = False
PRINT_TIMING = False



FANCY_PRINT = False
FANCY_FASTLOAD_VERSIONS = 50
SHOW_DUPE_BUTTON = True
#LAZY_TABWIDGETS = True
##NEW_STYLE_STATUSES = False
MORE_TASKFILTERS_OPTIONS____is_not = True
TASK_TOTAL = [0,666][True]
LAZY_ARTIST_COMBOS = True
SOLAN_REDESIGN = False
VIEW_GROUPING = True
INJECT = True
INFINITE_TASK_LOAD_FIX = True

NEW_WIDGETNAME_HACKS = True # deprecate

LAZY_DATA_INIT = False
BETA_DELAYED_THUMBNAIL_DECODE = False

tag_separator = '#'

DESTROY_VLC = True
# ------------------------------------------------------------------------------

QSDEV = 'qshot-dev' in __file__
JODEV = os.getenv('USER', os.getenv('USERNAME')).lower()=='jo'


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
    'sql_ignore_error_and_reconnect': 'qshot-dev' in __file__,
    'build_subtabs':      True,
    'hello':              39239309,

    'print_query_timing':  PRINT_TIMING,
    'print_load_time':     PRINT_TIMING,
    'print_build_timing':  PRINT_TIMING, # deprecated in 2.4

    'reload_details_scratch': False,
    'reload_model_sort':   False,
    'reload_paint_task':   False,
    'reload_projectpaths': False,
    'reload_exploretab':   False,
    'reload_menu':         False,
    'reload_task_contextMenu': False,
    'reload_query_condition': False,
    'reload_dragon_create': False,
    'reload_grid_menus':   False,
    'reload_paint_thumbnail': False,

    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':    False,

    'print_unknown_callers': False,
    #'joinload_entities_with_notes': False, depr

    'rightTabs_border': False,

    'print_query_filter_shots_by_assets': False
}
reload_dragon = debug['reload_dragon_create']

if not IS_DEV and not IS_BETA:
	for k in debug.keys():
		debug[k] = False

# ------------------------------------------------------------------------------

default_page = 'Help'

fps = 24
#thumbnail_sizes = (64, 128, 240, 320, 512, 720)

_username = os.environ.get('USERNAME', os.environ.get('USER'))
cachedir = 'S:/pipeline/qscripts/db'

# ------------------------------------------------------------------------------

# gui debug helper functions
def _set_color(widget, r,g,b):
	if GUI_DEBUG:
		widget.setStyleSheet('background-color: rgb(%i,%i,%i)' % (r,g,b))



def _set_tooltip(widgets, text):
	if GUI_TIPS and text:
		if not isinstance(widgets, (list, tuple)):
			widgets = [widgets]
		for wdg in widgets:
			if hasattr(wdg, 'setToolTip'):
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

# =============================================================================


# oh
# my
# god
# what a mess

#import qshot
#from qshot._config import *
#from qshot._config import _set_color, _set_frame, _set_tooltip
##import debug2 as debugging
##from qshot.config.tasks.status import NEW_STYLE_STATUSES
from projects import default_projects
use_view_under_mouse = False

##import qshot.config._stupid_gui_config as gui
from qshot.config._stupid_gui_config import look
##import qshot.qt.style.stylesheet.dark as style


MULTI_GROUPING = True

DONT_PAINT_WHILE_MOUSE_DOWN = []


DEBUG_SETTINGS = {
    'rollbar': True,
    'sentry': False,
    'print_caught_exceptions': True,
    'raise_caught_exceptions': qshot.DEV,
    'raise_swallowed_exceptions': qshot.DEV
}

THUMBNAIL_SIZES = [
    ( 64,  36),
    #( 96,  54),
    (128,  72),
    (320, 180),
    #(512, 288),
    (720, 405)]