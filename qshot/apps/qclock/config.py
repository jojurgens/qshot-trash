import os as _os
import qshot as _qshot
import datetime as _dt

# Debug
ADD_WIDGET_TOOLTIPS = False
SHOW_BETA_DESIGN = False

SHOW_COMMENT_POPUP = False
RELOAD_AFTER_SAVE = False
RUNNING_GUI = False

ASSET_TYPES = ('char', 'prop', 'set')
REPLACE_UNKNOWN_ASSET_TYPE = 'prop'

# database stuff
PRINT_SQL_QUERIES = False
TIME_OFF_PROJECT_ID = 1630

QCLOCK_DEV = _qshot.USERNAME in (
    'jo.jurgens',
)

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

class columnkeys:
    is_qshot = 'tgrp_is_qshot'
    project_is_qshot = 'pp_is_qshot'

    task_linktype = 'tw_data_type' # use tw_prefix here!

    qr_days = 'qr_days'

    tpiv_dates = 'dates'
    tpiv_year = 'year'
    tpiv_month = 'month'


    # QClock taskwork entries
    tw_asset      = 'tw_asset'
    tw_project    = 'tw_project'
    tw_sequence   = 'tw_sequence'
    tw_task       = 'tw_task'
    tw_taskgroup  = 'tw_taskgroup'
    tw_user       = 'tw_user'
    tw_code       = 'tw_code'
    tw_name       = 'tw_name'
    tw_date       = 'tw_date'
    tw_hours      = 'tw_hours'
    tw_step       = 'tw_step'
    tw_comment    = 'tw_comment'
    tw_status     = 'tw_status'
    tw_id         = 'tw_id'
    tw_week       = 'tw_week'
    tw_thumbnail  = 'tw_thumbnail'

    tw_tasktype_whatev = 'tw_tasktype_whatev'
    tw_raw_datatype = 'data_type'
