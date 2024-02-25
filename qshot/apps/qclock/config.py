import os as _os
import qshot as _qshot
import datetime as _dt

# Debug
ADD_WIDGET_TOOLTIPS = False
SHOW_BETA_DESIGN = False

SHOW_COMMENT_POPUP = False
RUNNING_GUI = False

ASSET_TYPES = ('char', 'prop', 'set')
REPLACE_UNKNOWN_ASSET_TYPE = 'prop'

# database stuff
PRINT_SQL_QUERIES = False
TIME_OFF_PROJECT_ID = 1630

QCLOCK_DEV = _qshot.USERNAME in (
    'jo.jurgens',
)

class events:
    poop = 'piss'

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
    REQUEST_AMMEFRI       = 'request_ammefri'

TASK_TYPES = {
    'qshot': ('Sequence', 'Asset', 'Shot'),
    'other': ('Project', 'Studio')
}
TASK_TYPES['all'] = [x for x in TASK_TYPES['qshot']] + [x for x in TASK_TYPES['other']]

class events:
    context_replaced  = 'context_replaced'
    context_refreshed = 'context_refreshed'
    saved_taskworks   = 'saved_taskworks'
    added_taskgroup   = 'added_taskgroup'
    copied_previous_week = 'copied_previous_week'
    retired_taskworks = 'retired_taskworks'

class columnkeys:
    is_qshot = 'tgrp_is_qshot'
    project_is_qshot = 'pp_is_qshot'
    task_linktype = 'tw_data_type'

    qr_days = 'qr_days'

    tpiv_dates = 'dates'
    tpiv_year = 'year'
    tpiv_month = 'month'
    tw_worktype = 'worktype'
