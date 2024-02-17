import os as _os
import qshot as _qshot
import datetime as _dt
from qshot.config import Permissions as _Permissions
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

    task_linktype = 'tw_data_type' # use tw_prefix here!


    tpiv_dates = 'dates'
    tpiv_year = 'year'
    tpiv_month = 'month'


    # QClock taskwork entries
    _prefix = 'tw_'
    tw_asset      = _prefix + 'asset'
    tw_project    = _prefix + 'project'
    tw_sequence   = _prefix + 'sequence'
    tw_task       = _prefix + 'task'
    tw_taskgroup  = _prefix + 'taskgroup'
    tw_user       = _prefix + 'user'
    tw_code       = _prefix + 'code'
    tw_name       = _prefix + 'name'
    tw_date       = _prefix + 'date'
    tw_hours      = _prefix + 'hours'
    tw_step       = _prefix + 'step'
    tw_comment    = _prefix + 'comment'
    tw_status     = _prefix + 'status'
    tw_workstatus  = _prefix + 'status'
    tw_id         = _prefix + 'id'
    tw_week       = _prefix + 'week'
    tw_thumbnail  = _prefix + 'thumbnail'
    tw_entity_type= _prefix + 'entity_type'
    tw_worktype = 'worktype'

    tw_tasktype_whatev = 'tw_tasktype_whatev'
    tw_raw_datatype = 'data_type'


    # QClockRow
    _prefix = ''
    qr_worktype = _prefix + 'worktype'
    qr_data_type = _prefix + 'data_type'
    qr_name      = _prefix + 'name'
    qr_code      = _prefix + 'code'
    qr_week      = _prefix + 'week'
    qr_task      = _prefix + 'task'
    qr_task_status=_prefix + 'task_status'
    qr_step      = _prefix + 'step'
    qr_status    = _prefix + 'status'
    qr_workstatus= _prefix + 'status'
    qr_user      = _prefix + 'user'
    qr_asset     = _prefix + 'asset'
    qr_project   = _prefix + 'project'
    qr_sequence  = _prefix + 'sequence'
    qr_taskgroup = _prefix + 'taskgroup'
    qr_days      = _prefix + 'days'
    qr_dates     = _prefix + 'dates'
    qr_id        = 'id'
    qr_icon      = _prefix + 'icon'
##    qr_is_qshot

class approval:
	_can_approve = _qshot.LoggedInUser.shortname in _qshot.config.Permissions.approve_hours
    #          label                 status text              code   permission     color

	submit  = ('Submit to Approval',  'Submitted to Approval', 'rev',  True        , 'orange'  )
	revoke	= ('I forgot something!', 'No Status',             '',     True        , ''      )
	review  = ('Start Reviewing',     'Being Reviewed',        'chk',  _can_approve, 'yellow' )
	reject  = ('Reject',              'Rejected',              'rej',  _can_approve, 'red'  )
	approve = ('Approve',             'Approved',              'apr',  _can_approve, 'lightgreen' )

	all = [submit, revoke, review, reject, approve]
