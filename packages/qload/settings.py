from __future__ import division, print_function as _print_function

SETTINGS = {
    'mainWindow': {
        'size':     (1000, 600),
        'pos':      None,
        'geometry': None,
        'state':    None,
        'toolbar': {
            'orientation': 1},
    },
	'screengrab_ratio': '16:9',
	'project_id':        None,
	'asset_id':          None,
	'selected_asset':    None,
	'asset_search_text': None,
	'work_context':     'Asset',
}

SETTINGS2 = {
    'window_size':     (1000, 600),
    'window_pos':      None,
    'window_geometry': None,
    'window_state':    None,
    'window_toolbar_orientation': 1,
	'screengrab_ratio':   '16:9',
	'project_id':          None,
	'asset_id':            None,
	'selected_asset':      None,
	'asset_search_text':   None,
	'work_context':     '  Asset',
    'snapshot_thumbnail_ratio': '16:9'
}

TEMPLATE_DEBUG = True

# A lot of crashing started happening when auto selecting first row in grid after load
_CRAZYCRASH = True
SHOW_EXTRA_STUFF = False
SHOW_SHOTS = False


DEPR_OLD = True
API3 = False
API_ASSERT = False
CHECK_FILE = True
SHOW_SUBTABS = False
QGRID = 'whenVisible' # crash galore in Maya

SCAN_SNAPSHOT_DIR = True
GET_RID_OF_OLD_GUI_CRAP_CLASS = True