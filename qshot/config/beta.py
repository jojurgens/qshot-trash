import qshot as _qshot
API_REORGANIZE = False
PAGESET_TEST = True

SHARE_DATA = True


# Qshole bunch of gui beta functionality
qload_show_shots = False
copy_paste = False
copy_paste_hotkeys = False
omnibar_shotsearch = False
##text_search_delay = None


grid_save_refactor = True
"""There have been multiple different implementations of how to save the grid
- in both Qshot 2 and 3. We're collecting all the different functionality in
one script, to try to make sense of them and reduce everything down to  ONE method."""

show_eventlog = 'qshot-dev' in __file__
task_datefilters = False

PLAYLISTS = _qshot.USERNAME == 'jso'
CUTLISTS  = _qshot.USERNAME in ('jo','carl','svein.otto.vesteng')