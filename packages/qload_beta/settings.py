import qshot as _qshot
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
"""
MAINPANEL_QGRID = True
MAINPANEL_EXPLORER = True
MAINPANEL_TYPE = 'tabs' if MAINPANEL_QGRID or MAINPANEL_EXPLORER else 'stack'
#MAINPANEL_TYPE = 'split'
"""

MAINPANEL_QGRID    = True
MAINPANEL_EXPLORER = True
MAINPANEL_TYPE    = 'tabs' if MAINPANEL_QGRID or MAINPANEL_EXPLORER else 'stack'
#MAINPANEL_TYPE    = 'split'

SHOW_SUBTABS = True
LOG_PANEL = True
CHECK_FILE = True
SCAN_SNAPSHOT_DIR = False

READER = 'very_new' # old, new, both, very_new
READER_TEST = False

EXPLORER_PANEL = False
LOG_PANEL = False
SHOW_MAIN_EXPLORER = False