import _qshot_bootstrap

# 2019
AUTO_LINK_NOTE_TASKS = 'validator' # duplicate_method, validator, event, False

RENDERJOB_PRIORITY = True
API_ITER_FIX = True
API_GETITEM_FIX = False
MM_PRINT = False

WARNINGS   = {'api': False}
EXCEPTIONS = {'api': False}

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

# Not sure where these went:
MM_PRINT = False
API_ITER_FIX = True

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