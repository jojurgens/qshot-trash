# -*- coding: utf-8-*-

import os as _os
import qshot as _qshot
import datetime as _dt
from qshot.config import Permissions as _Permissions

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

class events:
    poop = 'piss'

class constants:
    ITEM_CLICKED          = 'item_clicked'
    REFRESH_PROJECTLIST   = 'refresh_projectlist'
    #WEEK_CHANGED          = 'week_changed'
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
    CLEAR_CONTEXT         = 'clear_context'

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
    tw_workstatus  = _prefix + 'status' # not in use
    tw_id         = _prefix + 'id'
    tw_week       = _prefix + 'week'
    tw_thumbnail  = _prefix + 'thumbnail'
    tw_entity_type= _prefix + 'entity_type'
    tw_worktype = 'worktype'

    tw_tasktype_whatev = 'tw_tasktype_whatev'  # not in use
    tw_raw_datatype = 'data_type'  # not in use
    tw_comment_required = 'comment_required'
    tw_comment_missing = 'comment_missing'
    tw_comment_missing_auto = 'comment_missing_auto'


    tw_tasktype_whatev = 'tw_tasktype_whatev'  # not in use
    tw_raw_datatype = 'data_type'  # not in use
    tw_comment_required = 'comment_required'
    tw_comment_missing = 'comment_missing'
    tw_comment_missing_auto = 'comment_missing_auto'


    # QClockRow
    _prefix = 'qr_'
    qr_worktype = _prefix + 'worktype'
    qr_name      = _prefix + 'name'
    qr_code      = _prefix + 'code'
    qr_week      = _prefix + 'week'
    qr_task      = _prefix + 'task'
    qr_task_status=_prefix + 'task_status' # depr
    qr_taskstAtus=_prefix + 'taskstAtus'  # not in use
    qr_step      = _prefix + 'step'
    qr_status    = _prefix + 'status'  # depr
    qr_workstAtus= _prefix + 'workstAtus'  # not in use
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

	# renameing various variables
    args_refreshWhat = 'what'

class approval:
	_can_approve = _qshot.LoggedInUser.shortname in _qshot.config.Permissions.approve_hours
    #          label                 status text              code   permission     color

	submit  = ('Submit to Approval',  'Submitted to Approval', 'rev',  True        , 'orange'  )
	revoke	= ('Unsubmit',            'No Status',             '',     True        , ''      )
	review  = ('Start Reviewing',     'Being Reviewed',        'chk',  _can_approve, 'yellow' )
	reject  = ('Reject',              'Rejected',              'rej',  _can_approve, 'red'  )
	approve = ('Approve',             'Approved',              'apr',  _can_approve, 'lightgreen' )

	all = [submit, revoke, review, reject, approve]


# FIXME: Update this before 2027:
# https://webapi.no/api/v1/holidays/2024
_holidays = [
    {"date":"2022-01-01T00:00:00","description":"Første nyttårsdag"},{"date":"2022-05-01T00:00:00","description":"Opp alle jordens bundne trelle!"},{"date":"2022-05-17T00:00:00","description":"Grunnlovsdag"},{"date":"2022-12-25T00:00:00","description":"Første juledag"},{"date":"2022-12-26T00:00:00","description":"Andre juledag"},{"date":"2022-04-10T00:00:00","description":"Palmesøndag"},{"date":"2022-04-14T00:00:00","description":"Skjærtorsdag"},{"date":"2022-04-15T00:00:00","description":"Langfredag"},{"date":"2022-04-17T00:00:00","description":"Første påskedag"},{"date":"2022-04-18T00:00:00","description":"Andre påskedag"},{"date":"2022-05-26T00:00:00","description":"Kristi himmelfartsdag"},{"date":"2022-06-05T00:00:00","description":"Første pinsedag"},{"date":"2022-06-06T00:00:00","description":"Andre pinsedag"},
    {"date":"2023-01-01T00:00:00","description":"Første nyttårsdag"},{"date":"2023-05-01T00:00:00","description":"Opp alle jordens bundne trelle!"},{"date":"2023-05-17T00:00:00","description":"Grunnlovsdag"},{"date":"2023-12-25T00:00:00","description":"Første juledag"},{"date":"2023-12-26T00:00:00","description":"Andre juledag"},{"date":"2023-04-02T00:00:00","description":"Palmesøndag"},{"date":"2023-04-06T00:00:00","description":"Skjærtorsdag"},{"date":"2023-04-07T00:00:00","description":"Langfredag"},{"date":"2023-04-09T00:00:00","description":"Første påskedag"},{"date":"2023-04-10T00:00:00","description":"Andre påskedag"},{"date":"2023-05-18T00:00:00","description":"Kristi himmelfartsdag"},{"date":"2023-05-28T00:00:00","description":"Første pinsedag"},{"date":"2023-05-29T00:00:00","description":"Andre pinsedag"},
    {"date":"2024-01-01T00:00:00","description":"Første nyttårsdag"},{"date":"2024-03-24T00:00:00","description":"Palmesøndag"},{"date":"2024-03-28T00:00:00","description":"Skjærtorsdag"},{"date":"2024-03-29T00:00:00","description":"Langfredag"},{"date":"2024-03-31T00:00:00","description":"Første påskedag"},{"date":"2024-04-01T00:00:00","description":"Andre påskedag"},{"date":"2024-05-01T00:00:00","description":"Opp alle jordens bundne trelle!"},{"date":"2024-05-09T00:00:00","description":"Kristi himmelfartsdag"},{"date":"2024-05-17T00:00:00","description":"Grunnlovsdag"},{"date":"2024-05-19T00:00:00","description":"Første pinsedag"},{"date":"2024-05-20T00:00:00","description":"Andre pinsedag"},{"date":"2024-12-25T00:00:00","description":"Første juledag"},{"date":"2024-12-26T00:00:00","description":"Andre juledag"},
    {"date":"2025-01-01T00:00:00","description":"Første nyttårsdag"},{"date":"2025-04-13T00:00:00","description":"Palmesøndag"},{"date":"2025-04-17T00:00:00","description":"Skjærtorsdag"},{"date":"2025-04-18T00:00:00","description":"Langfredag"},{"date":"2025-04-20T00:00:00","description":"Første påskedag"},{"date":"2025-04-21T00:00:00","description":"Andre påskedag"},{"date":"2025-05-01T00:00:00","description":"Opp alle jordens bundne trelle!"},{"date":"2025-05-17T00:00:00","description":"Grunnlovsdag"},{"date":"2025-05-29T00:00:00","description":"Kristi himmelfartsdag"},{"date":"2025-06-08T00:00:00","description":"Første pinsedag"},{"date":"2025-06-09T00:00:00","description":"Andre pinsedag"},{"date":"2025-12-25T00:00:00","description":"Første juledag"},{"date":"2025-12-26T00:00:00","description":"Andre juledag"},
    {"date":"2026-01-01T00:00:00","description":"Første nyttårsdag"},{"date":"2026-03-29T00:00:00","description":"Palmesøndag"},{"date":"2026-04-02T00:00:00","description":"Skjærtorsdag"},{"date":"2026-04-03T00:00:00","description":"Langfredag"},{"date":"2026-04-05T00:00:00","description":"Første påskedag"},{"date":"2026-04-06T00:00:00","description":"Andre påskedag"},{"date":"2026-05-01T00:00:00","description":"Opp alle jordens bundne trelle!"},{"date":"2026-05-14T00:00:00","description":"Kristi himmelfartsdag"},{"date":"2026-05-17T00:00:00","description":"Grunnlovsdag"},{"date":"2026-05-24T00:00:00","description":"Første pinsedag"},{"date":"2026-05-25T00:00:00","description":"Andre pinsedag"},{"date":"2026-12-25T00:00:00","description":"Første juledag"},{"date":"2026-12-26T00:00:00","description":"Andre juledag"},
    {"date":"2027-01-01T00:00:00","description":"Første nyttårsdag"},{"date":"2027-05-01T00:00:00","description":"Opp alle jordens bundne trelle!"},{"date":"2027-05-17T00:00:00","description":"Grunnlovsdag"},{"date":"2027-12-25T00:00:00","description":"Første juledag"},{"date":"2027-12-26T00:00:00","description":"Andre juledag"},{"date":"2027-03-21T00:00:00","description":"Palmesøndag"},{"date":"2027-03-25T00:00:00","description":"Skjærtorsdag"},{"date":"2027-03-26T00:00:00","description":"Langfredag"},{"date":"2027-03-28T00:00:00","description":"Første påskedag"},{"date":"2027-03-29T00:00:00","description":"Andre påskedag"},{"date":"2027-05-06T00:00:00","description":"Kristi himmelfartsdag"},{"date":"2027-05-16T00:00:00","description":"Første pinsedag"},{"date":"2027-05-17T00:00:00","description":"Andre pinsedag"}
]
HOLIDAYS = {}
for h in _holidays:
	date = _dt.datetime.strptime(h['date'], '%Y-%m-%dT%H:%M:%S').date()
	HOLIDAYS[date] = h['description']
HOLIDAYS
