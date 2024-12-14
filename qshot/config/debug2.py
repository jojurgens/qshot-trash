import _qshot_bootstrap
from _qshot_bootstrap import DEBUGMODE

# 2019
AUTO_LINK_NOTE_TASKS = 'validator' # duplicate_method, validator, event, False

RENDERJOB_PRIORITY = True
API_ITER_FIX = True
API_GETITEM_FIX = False
MM_PRINT = False

TASK_MULTIUSER = None


WARNINGS   = {'api': False}
EXCEPTIONS = {'api': False}

class BETA:
	playlist_save_tasks = True

class DEBUGGERI:
	qgrid = 3 if DEBUGMODE else 2
	qgrid_subrow_test = False

	app_cleanup = DEBUGMODE
	class_dicts = DEBUGMODE
	debug_helpers = DEBUGMODE
	debug_widgets = DEBUGMODE
	debug_hotkeys = DEBUGMODE
	enable_edit = DEBUGMODE
	extra_header_buttons = DEBUGMODE
	include_testprojects = DEBUGMODE
	page_context_test = DEBUGMODE
	show_extra_info = DEBUGMODE
	show_project_details = DEBUGMODE
	show_retire = DEBUGMODE
	tooltips_actions = DEBUGMODE
	tooltips_extra_info = DEBUGMODE

	split_entpage_gui           = DEBUGMODE
	remove_pagelayout_debug     = DEBUGMODE
	accordion2                  = DEBUGMODE
	replace_old_tabwidget       = DEBUGMODE
	refactor_tabwidget_collapse = DEBUGMODE

class PRINTING(object):
	enabled = False
	applyPrefs = False #'dev' in __file__.lower()
	qgrid_data_inited_rows = enabled
	settings_save = enabled

	truthy_query = enabled
	do_custom_search = enabled
	sb_tasks_getPrefs = enabled
	filmstrip_refreshThread = {
	    'iterations': False,
	    'timePassed': False,
	    'killThread': False,
	    'windowFocus': False,
	    'emit': False,
	    'sleep': False
	}
	filmstrip_layoutChanged = False
# -----------------------------------------------------------------------------

PYSIDE_CRASH = False
PYSIDE_KEEP_ALIVE = False

if PYSIDE_CRASH:
	# https://riverbankcomputing.com/pipermail/pyqt/2011-August/030378.html
	import gc
	gc.disable()

show_big_buck_bunny = False

sidebarBoxes_saveRestoreButtons = False
""" Save/restore prefs buttons in each Sidebar box"""

# 2018-12-17 - Tried to auto-fetch custom columns, but ran into a few
# issues that will need to be resolved in the next release
autofetch_custom_columns = False


# Logging config stuff - mostly deprecated
ANNOYING_LOGGING = {
    'Sidebar-debug1': True,
    'Sidebar-debug2': True,
    'Sidebar-debug3': False,
    'sidebar': False,
    'Accordion.mouseMove': False,
    'Version.cell': False,
    'qt.widgets.CheckBoxCombo': False
}

PRINT_CALLS = {
    'startup': False,
    'api.query/args': False,
    'sql.find.find_shots - query': False
}

PRODUCT_NAMES = [
	'QuantaVision',
	'QuirkFlick',
	'Cinematrix Control',
	'AnimaEdit Hub',
	'FrameSymphony Orchestrator',
	'SceneCraft Navigator',
	'Animatrix Maestro',
	'ChronoFrame Commander',
	'Animix Director Pro',
	'ChronoFrame Control',
	'FilmSync Odyssey',
	'AniDandy SplashVibe',
	'DazzleToon HydroBeat',
	'AnimWave AquaFunk',
	'ToonTub FusionJam',
	'AnimationTubex',
	'Qvistarooni WorkflowTub',
	'ToonTub Nexus',
	'MegaFlix SlowGun Bazooka',
	'DandySync ToonFlow',
	'AnimaQ BathToon Pro',
	'PipeControl MegaFlix Pro with Cheese'
]

_dev = _qshot_bootstrap.DEV2022
class DEBUGTIPS:
	taskwork_tooltip = _dev
	taskwork_emptycolumns = False
	qclock_context = _dev
	qclock_date = _dev


class DEPRECATION:
	explorer = _dev

def _ignoreDuplicateObjectName(name):
	return  (
		any([name.startswith(x) for x in ('ProjectForm', 'ShotEditorGui')])
		or
		any([name.endswith(x) for x in ('Version/subtab_page/ToolBar/StatusCombo',)])
		)