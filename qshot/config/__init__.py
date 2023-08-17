import os as _os
import qshot as _qshot
import sys as _sys
from .projects import default_projects # type: ignore



SUPERUSERS = [
	'jo.jurgens', 'raymond.kreppene',
	'arnfinn.moseng', 'fredrik.arntzen', 'sylvia.clausen', 'mia.skare',
	'marte.brekken', 'nikoline.bangen', 'ase.royset', 'kenneth.bonde',
	'hans.kristian.lund', 'agnete.thorsheim',
]
SUPDADUPAMEGAUSERS = ['jo.jurgens',]
QADMIN = SUPERUSERS + [
	'arnt.scheele', 'daniel.skovli', 'henrik.linnes', 'joseph.reyes',
	'martin.andersson', 'karl.erlandsen', 'stian.tveiten',
	'heidi.sandberg', 'cecilie.tidemann'
]

CREATE_ACTIVITIES = QADMIN
QPROJECT_HEADER = _qshot.USERNAME in QADMIN
QPROJECT_MENU = True # show link to qproject pages in top navbar

VERSIONS_IN_SHOTLIST = True # Maybe want to be able to disable in order to test load speed, but probably gonna deprecate

# **************************************************************************************

# A whole bunch of the below might be redundant. Will clean it all up eventually.
# Anything shown above should be okay as of 2023

MAIL = ['qshotmail@gmail.com', 'Qvisten123']

# This has been moved to `studio`
FEATURE        = 'N:/'
FEATURE_UNC    = r'\\qfile02\feature'
GRINI          = 'G:/'
GRINI_UNC      = r'\\smfile01\feature'
COMMERCIAL     = 'P:/'
COMMERCIAL_UNC = r'\\qfile02\commercial'
PIPELINE       = 'S:/'
PIPELINE_UNC   = r'\\qfile02\pipeline'
RENDERTEMP     = r'\\qtemp\rEnDeRtEmP'
ARCHIVE        = 'R:/'

class drives(object):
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

PRINT_SETTING_DATA = True # entity_grid, delegates, model
DISABLE_SCROLLWHEEL_VALUECHANGE = _sys.platform=='darwin' or 'dev' in __file__.lower()

SHOW_GRID_FOCUS = _qshot.DEBUGMODE

# debug and beta settings
RAISE_ON_THUMBNAIL_FAIL = False
database = 'mysql' # changed to sqlite when running unittests

# debug stuff
_GUI_DEBUG = False
_GUI_TIPS = _qshot.DEV2022
_PRINT_TIMING = False
FANCY_FASTLOAD_VERSIONS = 50
SHOW_DUPE_BUTTON = True
TASK_TOTAL = [0, 666][True]


HIGHLIGHT_ACTIVE_CELL = _qshot.DEBUGMODE
DESTROY_VLC = True
# ------------------------------------------------------------------------------


# more debug and beta settings

debug = {
    'reload_details_scratch': False,
    'reload_dragon_create': False,
    'reload_paint_thumbnail': False,
    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':    False,
    'print_query_filter_shots_by_assets': False
}
reload_dragon = debug['reload_dragon_create']

if not _qshot.DEV2022:
	for k in list(debug.keys()):
		debug[k] = False

# ------------------------------------------------------------------------------

default_page = 'Help'

fps = 24

username = _os.environ.get('USERNAME', _os.environ.get('USER'))

# ------------------------------------------------------------------------------

# gui debug helper functions
def _set_color(widget, r,g,b):
	if _GUI_DEBUG:
		widget.setStyleSheet('background-color: rgb(%i,%i,%i)' % (r,g,b))


def _set_tooltip(widgets, text, pprint_=False):
	if _GUI_TIPS and text:
		if pprint_:
			from pprint import pformat
			text = pformat(text)
		if not isinstance(widgets, (list, tuple)):
			widgets = [widgets]
		for wdg in widgets:
			if hasattr(wdg, 'setToolTip'):
				wdg.setToolTip(text)
				wdg.setStatusTip(text)

def _set_frame(widget, tooltip=''):
	from _qshot.qt import QtGui
	if _GUI_DEBUG:
		widget.setContentsMargins(10,10,10,10)
		widget.setFrameShape(QtGui.QFrame.StyledPanel)
		widget.setFrameShadow(QtGui.QFrame.Plain)
	else:
		widget.setContentsMargins(0,0,0,0)
		widget.setFrameShape(QtGui.QFrame.NoFrame)
	_set_tooltip(widget, tooltip)


SOLAN3_PUPPET_COUNT = ['So','SoSu','Lu','LuSu','Re',
                       'Vi','ViSu','Wid','Plo','Em']

use_view_under_mouse = False

THUMBNAIL_SIZES = [
    ( 64,  36),
    #( 96,  54),
    (128,  72),
    (320, 180),
    #(512, 288),
    (720, 405)]