import os as _os
import qshot as _qshot
import datetime as _dt
ADD_WIDGET_TOOLTIPS = False
SHOW_BETA_DESIGN = False
SHOW_COMMENT_POPUP = False
RELOAD_AFTER_SAVE = False
RUNNING_GUI = False
ASSET_TYPES = ('char', 'prop', 'set')
REPLACE_UNKNOWN_ASSET_TYPE = 'prop'
PRINT_SQL_QUERIES = False

import _qshot_bootstrap
YEAR = int(_qshot_bootstrap.simple_argparse().get('qclock_year', 2024))
QCLOCK_DEV = _qshot.USERNAME in ('jo.jurgens', 'henrik.linnes', 'raymond.kreppene')

class constants:
    ITEM_CLICKED          = 'item_clicked'
    REFRESH_PROJECTLIST   = 'refresh_projectlist'
    WEEK_CHANGED          = 'week_changed'
    DATES_CHANGED          = 'fucking_HELL_man'
    HIDE_EMPTY_CHANGED    = 'hide_empty_changed'
    RETIRED_WORK          = 'retired_work'
    EDIT_WEEKVIEW         = 'edit_weekview'
    ADD_WEEKVIEW_ACTIVITY = 'add_weekview_activity'
    POPUP_COMMENT_CHANGED = 'popup_comment_changed'
    SHOW_ADD_ACTIVITIES_DIALOG = 'show_add_activities_dialog'
    SHOW_CREATE_ACTIVITIES_DIALOG = 'show_add_activities_dialog'
    FORM_SAVED            = 'form_saved'

    ADD_ACTIVITY          = 'add_activity'
    ADD_RECENT_TASK       = 'add_recent_task'
    ADD_USER_TASK         = 'add_user_task'
    COPY_PREVIOUS_WEEK    = 'copy_previous_week'
    SET_TASK_STATUS       = 'set_task_status'
    PROJECT_YEARS_START   = _dt.date.today().year - 2

TASK_TYPES = {
    'qshot': ('Sequence', 'Asset', 'Shot'),
    'other': ('Project', 'Studio')
}
TASK_TYPES['all'] = [x for x in TASK_TYPES['qshot']] + [x for x in TASK_TYPES['other']]

class columnkeys:
    is_qshot = 'tgrp_is_qshot'