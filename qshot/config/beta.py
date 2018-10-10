QLOAD_SHOW_SHOTS = False
API_REORGANIZE = False
PAGESET_TEST = True

SHARE_DATA = True

DEV = 'qshot-dev' in __file__
#beta = True #qshot.USERNAME == 'jo'

# Qshole bunch of gui beta functionality
copy_paste = False
copy_paste_hotkeys = False
omnibar_shotsearch = False
text_search_delay = None


grid_save_refactor = True
"""There have been multiple different implementations of how to save the grid
- in both Qshot 2 and 3. We're collecting all the different functionality in
one script, to try to make sense of them and reduce everything down to  ONE method."""

SHOW_EVENTLOG = DEV
task_datefilters = False