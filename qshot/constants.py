
from qshot.lib.qpath import (FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE)
FPS_DEFAULT = 25
FPS_24 = 24
FPS_25 = 25
FPS_30 = 30
ENTITY_TYPE = 'entity_type'
HASH_TYPE = 'entity_type'
ETYPE = 'entity_type'
STEP_SEPARATOR = '_'
JOIN_OPERATOR = '>#>'
JOIN_PATH = 'join_path'
DONT_MAP_ENTITY = 'DONT_MAP'

VERSION_HACK_this_is_the_step_we_want = 'VERSION_HACK_this_is_the_step_we_want'
show_selected_step_only = 'show_selected_step_only'

# Refactoring Assetfile; Asset.files etc
# The table and properties will be renamed eventually
GALLERY = 'Assetfile'
GALLERY_FILES = 'files'
ASSET_TYPE = 'type' # Ought to be named asset_type in database
LINK_TYPE = 'entity_type' # Some db columns are named entity_type and ought to be renamed


tabRefactor = 'tabRefactor'

grSave_saveTask = 'gridSaveTask2018'
grSave_entities = 'entities'
grSave_values = 'values'
grSave_multiColumns = 'columns'
grSave_singleColumn = 'column'

signal_showAppMessage = 'showAppMessage'

precommit = True
precommit_true = True
precommit_false = False

mediaviewer_enableStuff = False
mediaviewer_separate_window = 'separate_window'
mediaviewer_reuse_window = 'reuse_window'

# Maybe we SHOULD use upper case for constants. Easier to spot that way,
# and it's of course standard. BUT... I know what I'll do. I'll mix both,
# to have absolutely NO consistency until I've decided what I prefer!
#  Wohho. Good thing Cedric didn't take the job!
MEDIAVIEWER_STATUSCHANGED = 'status_changed'
MEDIAVIEWER_INJECT_VALUE = 'inject_value'
GALLERY_SET_TASK_STATUS = 'set_task_value'

# commands
CMD_SHOW_LOGWINDOW = 'show_logwindow'
CMD_SHOW_QTAKE1    = 'shOw_qtake1'
CMD_SHOW_QTAKE2    = 'shOw_qtake2'

class actions:
	openDir = 'pageOpenDir2021'

# page configs:
HAS_NOTES = 'has_notes'

class deadline:
	go_to_shot     = 'go_to_shot'
	command        = 'command'
	open_destdir   = 'open_destdir'
	play           = 'play'
	#block_purge    = 'block_purge'
	#block_finish   = 'block_finish'
	#unblock        = 'unblock'
	#kill           = 'kill'
	set_clipboard  = 'qube_copy_to_clipboard'
	show_job_in_grafana = 'show_job_in_grafana'
	show_batch_in_grafana = 'show_batch_in_grafana'

DEADLINE_PAGETYPE   = 'DeadJob'
DEADLINE_ENTITY_TYPE= 'DeadJobType'
QCLOCK_ENTITY_TYPE  = 'QClock'
QORE_TASK_LINKTYPE  = 'Qore'

# debugging app connections
app_check_need = True

# preferences
restore_defaults = 'restore_defaults'
sidebar_boxOrder = 'box_order'
sidebar_boxCollapsed = 'box_collapsed2'
sidebar_textSearch = 'text_search'
sidebar_boxes = 'boxes'

# task box settings names something
t_showType_other = 'other_only'
t_showType_shot = 'shot_only'
t_showType_asset = 'asset_only'
t_status = 'status'
t_dates = 'dates'
t_project = 'project'

t_default_projects = 'default_projects'
t_user_tasks_only = 'user_tasks_only'
t_steps_shot = 'steps_shot'
t_steps_asset = 'steps_asset'
t_users = 'users'
t_workStatusesOnly = 'status_work_only' # eh...

# general sidebar boxes
sb_tasks = 'taskfiltersBANANA'
sb_date2 = 'dates'
sb_tags  = 'tagstr'

# playlist/review boxes
sbrev_playlists = 'sbrev_playlists'
sbrev_status    = 'sbrev_status'

# version sidebar boxes
sbv_layer  = 'layer'
sbv_status = 'status'

# asset sidebar boxes
sb_asset_type = 'assetType2'
sb_asset_subtype = 'assetSubType'

# deadline sidebar boxes
sb_deadline_stuff = 'qube'

# bunch of different actions and commands
GALLERY_SCREENGRAB = 'gallery_screengrab'
THUMBNAIL_SCREENGRAB = 'thumbnail_screengrab'
PASTE_IMAGE= 'pasteImage'

api_changedvalue = 'changed_value'

#api_changed    = 'changed-x'
#api_unchanged  = 'unchanged-x'
#api_entity_type= 'entity_type-x'
#api_changed2   = 'changed'
#api_unchanged2 = 'unchanged'
#api_old_value  = 'old_value'
#api_new_value  = 'new_value'

class qload(object):
	pf_step = 'step'

FILTER_ANY = '*any*' # not in use - broken
FILTER_NONE = '*none*' # not in use - broken
FILTER_NULL = '$NULL'
TAG_SEPARATOR = '#'

# actions
EXPORT_ENTITYLIST_HTML = 'export_entitylist_webpage'
EXPORT_GALLERY_HTML = 'export_entity_gallery_webpage'
EXPORT_FREDSFUNKYFLYER = 'fredsfunkyflyer'
EXPORT_CSV = 'export_excel_2019'
EXPORT_EDL = 'export_edl'
SUBMIT_CACHE = 'SUBMIT_CACHE'
WRITE_QSD_META = 'write_qsd_meta'
EXPORT_MOV  = 'export_single_mov'
EXPORT_EDITORIAL_MOV = 'export_editorial_mov'

# dialogs
DLG_TASKHISTORY = 'task_history'
DLG_TASKSTATUS = 'TaskStatus'
DLG_QTAKE = 'QTake'

CUSTOM_COLUMNS = 'customcolumns'
api_customcolumn = 'custom_column'
CUSTCOL_CLOTHSIM = 'cloth_sim'
CUSTCOL_SWORD = 'sword_off'
CUSTCOL_HANDS = 'hands_off'
CUSTOM_COLUMN_ADD = 'addCustomColumnCommand'
CUSTOM_COLUMNS_EDIT = 'editCustomColumnsCommand'
CUSTOM_COLUMNS_GRIDCONFIG = 'customColumnsGridConfig'
CUSTOM_COLUMS_ENABLED = 'showCustomColumns'

PLAYLIST_PAGETYPE = 'PlayItem'
CUTLIST_PAGETYPE = 'CutItem'

# Qtake
SLATE_LOCAL = 'local_shoot'
SLATE_MOVED = 'moved'

# Navigation helpers
QGRID_UPDATEROWS = True
TASK_OLDWORKED = 'worked'
TASK_OLDREMAIN = 'remaining'
TASK_WORKED = 'worked_total_days'
TASK_REMAIN = 'remain_total_days'

REFACTOR_THE_SHIT_OUT_OF_THIS = 'come on, you can do it'


# Cleaning up system for definining class and module overrides for Qgrid and pages
QGRID_CLASSES = 'classes'
QGRID_VIEW = 'View'
QGRID_MODEL = 'Model'
QGRID_STORE = 'Store'
QGRID_DATA = 'Data'
QGRID_COLUMNLIST = 'ColumnList'
QGRID_COLUMNCONFIG = 'Columns'
QGRID_MENU = 'GridContextMenuX'
QGRID_DEFAULT_MENU = 'GridContextMenuX'
QGRID_AUTO_SCHEMA = 'boom'

PAGE_CLASSES = 'classes'
PAGE_CLASSES_WITH_OVERRIDES = 'classes'
PAGE_GRID = 'grid'
PAGE_SUBTABS = 'entity_tabs'
PAGE_TOOLBAR = 'toolbar'

QCLOCK_DATA = 'QClock'
DISABLED_TEST = 'DISABLED_TEST'
class _nav:
	# Ide navigation helpers
	QPROJECT = True
	NOGO = False