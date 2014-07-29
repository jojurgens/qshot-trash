import time, os
import socket as _socket
#IS_DEV = _socket.gethostname().lower() in ('knut', 'stasjon70')
IS_DEV = 'qshot-dev' in __file__
IS_MAYA = False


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

class ArgumentError(Exception):
	pass

class UserError(Exception):
	pass

class ShotgunError(Exception):
	pass

from configg.gui import look

process_events = False
process_events_on_row_select = False
#SOLAN_NEW_LOAD = False

LOAD_SETTINGS = {
    'defer_thumbs': False,
    'defer_paint': 500,
    'extract_thumbs': 0,
    'tasks': True,
    'task_thumbnails': {
        'defer': 'all'
        }
    }


BETA = False
DEMO = False

EMIT_DATA = True
EMIT_INDEXES = False

GUI_DEBUG = False
GUI_TIPS = False
LAZY_DATA_INIT     = False
INJECT = True


VIEWBUTTONS = True
VIEWBUTTONS_VERSION = 3
INFINITE_TASK_LOAD_FIX = True

NEW_STYLE_STATUSES = True
VIEW_GROUPING = BETA

BETA_DELAYED_BUILD = False
BETA_DELAYED_THUMBNAIL_DECODE = False

PRINT_TIMING = IS_DEV
LOCATE = True
debug = {
    'load_asset_sidebar': True,
    'build_subtabs':      True,
    'hello':              39239309,

    'print_query_timing':  PRINT_TIMING,
    'print_build_timing':  PRINT_TIMING,
    'print_load_time':     PRINT_TIMING,

    'reload_details_scratch': False,
    'reload_notes':        False,
    'reload_model_sort':   False,
    'reload_paint_task':   False,
    'reload_projectpaths': False,
    'reload_exploretab':   1,
    'reload_reader':       False,
    'reload_menu':         False,
    'reload_task_contextMenu': False,
    'reload_task_sidebar_queries': False,
    'reload_query_condition': False,
    'reload_dragon_create': True,
    'reload_grid_menus':   False,

    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':    LOCATE,
    'show_imseq_info_tooltip':   False,
    'show_tooltip_cell_pformat': False,
    'joinload_entities_with_notes': False,

    'show_request_as_tooltip': False
}
if debug['show_imseq_info_tooltip'] or debug['show_tooltip_cell_pformat']:
	print 'Warning: debug pformat tooltip is enabled. This may slow things down a lot'
reload_dragon = debug['reload_dragon_create']

MULTI_EXPOSURE = False

if not IS_DEV:
	for k in debug.keys():
		debug[k] = False

class DatabaseError(BaseException):
	pass
class ShotgunError(BaseException):
	pass

database = 'mysql'

# prolly decrepate: projectnames = ['solan', 'pelle2']
#default_project =  {'type': 'Project',
			#'name': 'Knutsen & Ludvigsen',
			#'code': 'knutsen',
			#'project_type': 'Feature',
			#'status': 'ip',
			#'id': 408}
default_project =  {'type': 'Project',
                    'name': 'Solan og Ludvig 2',
                    'code': 'solan2',
                    'project_type': 'Feature',
                    'status': 'ip',
                    'id': 409}
default_page = 'Help'

fps = 24
thumbnail_sizes = (64, 128, 240, 320, 512, 720)

_username = os.environ.get('USERNAME', os.environ.get('USER'))
cachedir = 'S:/pipeline/qscripts/db'

default_project =  {'type': 'Project',
                    'name': 'Knutsen & Ludvigsen',
                    'code': 'knutsen',
                    'project_type': 'Short Film',
                    'status': 'ip',
                    'id': 408}

def _set_color(widget, r,g,b):
	if GUI_DEBUG:
		widget.setStyleSheet('background-color: rgb(%i,%i,%i)' % (r,g,b))

def _set_tooltip(widgets, text):
	if GUI_TIPS and text and IS_DEV:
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