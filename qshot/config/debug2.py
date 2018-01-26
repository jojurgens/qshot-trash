import qshot

PYSIDE_CRASH = qshot._QT5
if PYSIDE_CRASH:
	# https://riverbankcomputing.com/pipermail/pyqt/2011-August/030378.html
	import gc
	gc.disable()

alpha = 'qshot-dev' in __file__
beta = qshot.USERNAME == 'jo'

# Qshole bunch of gui beta functionality
filestructure_shit = False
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
