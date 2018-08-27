import os as _os
USERNAME = _os.getenv('USER', _os.getenv('USERNAME')).lower()

QLOAD_SHOW_SHOTS = False
API_REORGANIZE = False
PAGESET_TEST = True

## Try to load api and stuff without having to import gui config. Causing pain in Py3
#_IMPORT_GUICONFIG = True


WARNINGS   = {'api': False}
EXCEPTIONS = {'api': False}
PRINTING   = {'disabled': True,
              'build_main_gui': False,
              'create_filmstrip': False,
              'create_thumbnails': False,
              'create_thumbnails_detailed': False}

NO_VALUE = -666.12345 # sometimes we want to use None, '' or 0; so test against this
NO_VALUE_WHY = NO_VALUE


# -----------------------------------------------------------------------------
# from config/debug2

PYSIDE_CRASH = False
if PYSIDE_CRASH:
	# https://riverbankcomputing.com/pipermail/pyqt/2011-August/030378.html
	import gc
	gc.disable()

alpha = 'qshot-dev' in __file__
beta = True #qshot.USERNAME == 'jo'

# Qshole bunch of gui beta functionality
copy_paste = alpha
copy_paste_hotkeys = alpha
text_search_delay = None
omnibar_shotsearch = False

data_tables = alpha

# debug helpers
##show_menu_labels = beta

# things that havent been tested properly yet
##rv_fullscreen = False

# QGrid
modelTest = False
printInvalidParentItem = True

printSaveSettings = True

api_db_print_timing = False

show_big_buck_bunny = True

sidebarBoxes_saveRestoreButtons = True
""" ListFilterBox used on the stop motion movies in Qshot 2.x"""

grid_save_refactor = True
"""There have been multiple different implementations of how to save the grid
- in both Qshot 2 and 3. We're collecting all the different functionality in
one script, to try to make sense of them and reduce everything down to  ONE method."""
