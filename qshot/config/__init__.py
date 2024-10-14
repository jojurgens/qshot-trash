import os as _os, sys as _sys
import _qshot_bootstrap
from .projects import default_projects # type: ignore

GOD = ['jo.jurgens']
"""Can delete projects and wreak havoc"""

MEGAUSERS = GOD + ['raymond.kreppene']
"""
Can switch user in Qshot gui
"""

PRODUCERS = [
	'stian.tveiten', 'cecilie.tidemann', 'arnt.scheele',
	'emilie.hansen', 'rebecca.padoin', 'ove.heiborg', 'elisabeth.opdal'
]
LINE_PRODUCERS = [
	'arnfinn.moseng', 'fredrik.arntzen', 'sylvia.clausen', 'ase.royset'
]
PRODUCTION_MANAGERS = [
	'mia.skare', 'marte.brekken', 'nikoline.bangen', 'erlend.sakshaug'
]
ADMINS = [
	'hans.kristian.lund', 'agnete.thorsheim', 'fredrik.kiosterud'
]


SUPERUSERS = (
	MEGAUSERS +
	PRODUCERS +
	LINE_PRODUCERS +
	PRODUCTION_MANAGERS +
	ADMINS +
	['karl.erlandsen'] # Knows where to find all the GDPR data in any case
)
"""
Can switch user in QClock and see TimeLog page
"""

QADMIN = SUPERUSERS + [
	'henrik.linnes', 'joseph.reyes', 'martin.andersson'
]
"""
Can see Admin area, but NOT TimeLogs. Can see Activities but not create them.
"""

LIVE_DANGEROUSLY = [
	'jo.jurgens', 'raymond.kreppene', 'henrik.linnes',
	'martin.andersson', 'karl.erlandsen', 'erlend.sakshaug',
	'lars.petter.iversen'
]
"""Enable editing a few protected columns in gui"""


class Permissions:
	retire_sequence = GOD + ['not.larspetter.iversen.for.now.sorry']
	"""Can delete sequences"""

	show_admin = QADMIN
	"""Show timelogs for all users in Admin area"""

	show_taskwork_page = SUPERUSERS
	"""Show timelogs for all users in Admin area"""

	switch_qclock_user = SUPERUSERS

	create_taskgroups = SUPERUSERS
	"""Can create TaskGroups (activities)"""

	show_hours_page = True

	approve_hours = SUPERUSERS

	show_myspace = [
		'jo.jurgens', 'raymond.kreppene', 'henrik.linnes'

	] if _sys.version_info.major==3 else []

	@classmethod
	def admin(cls):
		return _os.getenv('USERNAME', _os.getenv('USER')) in cls.show_admin

	@classmethod
	def myspace(cls):
		return _os.getenv('USERNAME', _os.getenv('USER')) in cls.show_myspace

VERSIONS_IN_SHOTLIST = True # Maybe want to be able to disable in order to test load speed, but probably gonna deprecate
USE_API2 = False

# **************************************************************************************

class experimental:
	MULTI_WINDOW_SUPPORT = _qshot_bootstrap.DEBUGMODE
	"""Make it possible to run multiple QShot windows in same session"""

	_jsonprefs_allowed = _os.path.expandvars('%userprofile%/_qshot/enable_settings_hack.txt')
	JSONPREFS = False #  _jsonprefs_allowed and _qshot.DEBUGMODE

	custom_columns_html = True
	custom_columns_auto_html = True

# A whole bunch of the below might be redundant. Will clean it all up eventually.
# Anything shown above should be okay as of 2023

MAIL = ['qshotmail@gmail.com', 'Qvisten123']

# This has been moved to `studio`
if not _qshot_bootstrap.DEV2022:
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
	feature         = 'N:/'
	feature_unc     = r'\\qfile02\feature'
	grini           = 'G:/'
	grini_unc       = r'\\smfile01\feature'
	commercial      = 'P:/'
	commercial_unc  = r'\\qfile02\commercial'
	pipeline        = 'S:/'
	pipeline_unc    = r'\\qfile02\pipeline'
	rendertemp      = r'\\qtemp\rEnDeRtEmP'
	archive         = 'R:/'


PRINT_SETTING_DATA = True # entity_grid, delegates, model
DISABLE_SCROLLWHEEL_VALUECHANGE = True


# debug and beta settings
RAISE_ON_THUMBNAIL_FAIL = False
database = 'mysql' # changed to sqlite when running unittests

# debug stuff
_GUI_DEBUG = False
_GUI_TIPS = _qshot_bootstrap.DEV2022
_PRINT_TIMING = False
FANCY_FASTLOAD_VERSIONS = 100
SHOW_DUPE_BUTTON = True
TASK_TOTAL = [0, 666][True]

SHOW_GRID_FOCUS = True
DESTROY_VLC = True
# ------------------------------------------------------------------------------


# more debug and beta settings

_old_debug_settings = {
    'reload_details_scratch': False,
    'reload_dragon_create': False,
    'reload_paint_thumbnail': False,
    'load_time_total':     False,
    'show_layout_labels':  False,
    'show_menu_labels':    False,
    'print_query_filter_shots_by_assets': False
}

if not _qshot_bootstrap.DEV2022:
	debug = _old_debug_settings
	reload_dragon = debug['reload_dragon_create']
	for k in list(debug.keys()):
		debug[k] = False

# ------------------------------------------------------------------------------

default_page = 'Help'

if not _qshot_bootstrap.DEV2022:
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
	from qshot.qt import QtGui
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