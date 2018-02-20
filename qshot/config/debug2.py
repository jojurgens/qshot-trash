import qshot

PYSIDE_CRASH = qshot._QT5
if PYSIDE_CRASH:
	# https://riverbankcomputing.com/pipermail/pyqt/2011-August/030378.html
	import gc
	gc.disable()

alpha = 'qshot-dev' in __file__
beta = qshot.USERNAME == 'jo'

# Qshole bunch of gui beta functionality
copy_paste = alpha
copy_paste_hotkeys = alpha
tab_navigation = True
text_search_delay = None
omnibar_shotsearch = False

# debug helpers
show_menu_labels = beta

# things that havent been tested properly yet
rv_fullscreen = False

# QGrid
modelTest = False
printInvalidParentItem = True

printSaveSettings = True

api_db_print_timing = False

show_big_buck_bunny = True
sidebarBoxes_saveRestoreButtons = False


grid_save_refactor = True
"""There have been multiple different implementations of how to save the grid
- in both Qshot 2 and 3. We're collecting all the different functionality in
one script, to try to make sense of them and reduce everything down to  ONE method."""
