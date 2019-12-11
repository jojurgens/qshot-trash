import os as _os
from beta import API_REORGANIZE
from _qshot_bootstrap import DEV as _DEV, LOCATION as _LOCATION

WARNINGS   = {'api': False}
EXCEPTIONS = {'api': False}

class PRINTING:
	enabled = False
	Box_ShotData_applyPrefs = enabled
	qgrid_data_inited_rows = enabled
	settings_save = enabled

	build_main_gui = enabled
	truthy_query = enabled
	do_custom_search = enabled
	sb_getQubeFilters = enabled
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


# debug helpers
##show_menu_labels = beta

# things that havent been tested properly yet
##rv_fullscreen = False

# QGrid
modelTest = False
printInvalidParentItem = True

printSaveSettings = True

api_db_print_timing = False

show_big_buck_bunny = False

sidebarBoxes_saveRestoreButtons = False
""" Save/restore prefs buttons in each Sidebar box"""

# Do extra query using old find notes function, to assert that results are the same
test_new_note_queries = False

qube_queries = _LOCATION=='oslo'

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

# 2019
AUTO_LINK_NOTE_TASKS = 'validator' # duplicate_method, validator, event, False