# -*- coding: utf-8-*-
from qshot.qsix import range2, basestring, long

import logging
import datetime as dt

import qshot
import qshot.api
from qshot.icons2 import Icon
import qshot.api.project as api_project
from qshot import helpers as h, constants as c

from ..datatypes import QClockRow, DayPlaceHolder
from .. import config as qclock_config
from ..config import columnkeys as _
from .. import datatypes
from . import queries

LOG = logging.getLogger(__name__)

if qshot.TYPE_CHECKING:
	from qshot.sql import model as m
	from qshot import api
	from ..datatypes import *

def get_taskworks(
	    user, # type: dict | m.User | api.UserEntity
	    week = None, # type: int | None
	    year = None, # type: int | None
	    hide_empty = False
	):
	u"""
    This function retrieves taskwork rows for a given week, with each row
    representing the hours worked on a single day on a specific task. It
    returns a list of `QClockRow` entries with a `days` dict containing
    `TaskWorkEntry` entries that are displayed in the main QClock GUI.
    The id of each returned row is the same as that of the associated task.

    The task rows in the main QClock gui

    .-----------------------------------------------------------------------.
    |   Project/Activity | status | mon | tue | wed | thu | fri | sun | sat  |
    -------------------------------------------------------------------------

    consist of a list of ``QClockRow`` entries that are returned by this function

    Each QClockRow entry has a ``days`` dict containing ``TaskWorkEntry``
    entries that make up the day data that is shown in each day cell in the gui.

    Similary, the TaskWorkPivot has a `dates` list with equivalent TaskWOrk per day.
    However, this is feteced byu a separate functionj/SQL query but we intend to merge
    these two data readers into one.

    The returned data looks something like this: ::

       {'_QUERY': < ... retired = FALSE AND date >= '2024-02-12' AND date <= '2024-02-18' AND User.id = '15' >,
        '_db_row': {...},
        '_unused_data': {
           'comment': '',
           'created_at': datetime.datetime(2024, 2, 15, 23, 58),
           'created_by_str': 'Jo',
           'date': datetime.date(2024, 2, 12),
           'day_name': 'Mon',
           'entity_type': 'TaskWork',
           'hours': 2.0,
           'id': 161135,
           'month': 2,
           'status': None,
           'updated_at': datetime.datetime(2024, 2, 16, 0, 4, 7),
           'updated_by_str': 'Jo',
           'week': 7,
           'year': 2024
        },
        'asset': <AsssetEntry None/None at 0x1ca0abea308>,
        'code': 'It - SnekkerArbeid',
        'days': {
            'fri': <DayPlaceHolder pipe/DATATEKNIKER* 2024-02-16 at 0x139f6e372c8>,
            'mon': <TaskWorkEntry 'b'pipe - It / SnekkerArbeid / It - SnekkerArbeid (Jo, 2024-02-12, 2.0 hrs)'' at 0x139f6e09c08>,
            ...
        },
           'entity_type': 'QClock',
        'id': 311087,
        'name': 'pipe / Datatekniker / SnekkerArbeid - Jo (2024-02-12)',
        'project': <ProjectEntry pipe/1546 at 0x1ca0abea908>,
        'sequence': <SequenceEntry None/None at 0x1ca0abea948>,
        'status': None,
        'step': '',
        'task': <TaskEntry It - SnekkerArbeid/311087 at 0x1ca0abeaa08>,
        'task_status': 'ip',
        'taskgroup': <TaskGroupEntry DATATEKNIKER*/1772 at 0x1ca0abea988>,
        'user': <UserEntry Jo/15 at 0x1ca0abea9c8>,
        'worktype': 'Studio Activities'
        }
	"""
	# type: (...) -> list[QClockRow]
	assert isinstance(week, int) and week > 0 < 666
	assert isinstance(year, int) and year > 2020 < 2030

	week_start = h.days_in_week(year, week)[0]   # type: dt.datetime # type: ignore

	if isinstance(user, (int, long)):
		user = qshot.api.find_one('User', [['id', 'is', user]])
	# List of datetime object for each day of the week
	week_dates = [week_start + dt.timedelta(days=d) for d in range2(7)]
	del week_start

	if isinstance(user, (int, long)):
		user = qshot.api.find_one('User', [['id', 'is', user]])

	"""
	Get a list of TaskWork dicts filtered by user and dates. For example... (abbreviated) ::

       {'_QUERY': < ... retired = FALSE AND date >= '2024-02-12' AND date <= '2024-02-18' AND User.id = '15' >,
       '_db_row': {...},
       '_thumbnail': '{"thumbnail_date": "2024-01-26 10:14:24", "thumbnail_fit": '...
       '_tw_pretty_name': 'pipe - It / SnekkerArbeid / It - SnekkerArbeid (Jo, '
                          '2024-02-12, 2.0 hrs)',
       '_unused_data': {'_metadata': None,
                        'debug': None,
                        'entity_name': '',
                        'match_nfi_category': True,
                        'match_number': True,
                        'match_project_id': True,
                        'match_taskgroup_id': True,
                        'match_taskgroupdefault_id': True,
                        'stupidError': '',
                        'sync_errors': None,
                        'sync_status': 'synced',
                        'taskgroup_id': 1772,
                        'tw_cached_tg_name': '49 It / SnekkerArbeid (492901)',
                        'tw_project': 'pipe',
                        'username': 'Jo'},
       'activity': {'category': 'It', 'label': 'SnekkerArbeid'},
       'asset': <AsssetEntry None/None at 0x1ca0abea308>,
       'code': 'It - SnekkerArbeid',
       'comment': '',
       'created_at': datetime.datetime(2024, 2, 15, 23, 58),
       'created_by_str': 'Jo',
       'date': datetime.date(2024, 2, 12),
       'day_name': 'Mon',
       'entity_type': 'TaskWork',
       'hours': 2.0,
       'id': 161135,
       'month': 2,
       'name': 'pipe / Datatekniker / SnekkerArbeid - Jo (2024-02-12)',
       'project': <ProjectEntry pipe/1546 at 0x1ca0abea908>,
       'sequence': <SequenceEntry None/None at 0x1ca0abea948>,
       'status': None,
       'step': '',
       'task': <TaskEntry It - SnekkerArbeid/311087 at 0x1ca0abeaa08>,
       'taskgroup': <TaskGroupEntry DATATEKNIKER*/1772 at 0x1ca0abea988>,
       'updated_at': datetime.datetime(2024, 2, 16, 0, 4, 7),
       'updated_by_str': 'Jo',
       'user': <UserEntry Jo/15 at 0x21b97e7f8c8>,
       'week': 7,
       'worktype': 'Studio Activities',
       'year': 2024}
	"""
	taskwork_entries = _fetch_qs_hours(
		user['id'], week_dates, qshot_filters={}, raw_data=False
		)  # type: list[TaskWorkEntry]
	taskwork_entries = sorted(taskwork_entries, key= lambda x: x[_.tw_date] or dt.date(1900, 1, 1))

	# Create a default dictionary with the seven week_dates as keys and
	# DayPlaceHolder objects as values. We will replace the day placeholders with
	# TaskWork entries on the days where they exist
	merged_rows = {} # type: dict[int, QClockRow]

	for tw_entry in taskwork_entries:
		try:
			daystr = tw_entry[_.tw_date].strftime('%a').lower()
		except:
			daystr = 'ERROR'
			qshot.report_exception()

		task_id = tw_entry[_.tw_task]['id']

		# If the task ID is not already in merged_rows, create a new QClockRow object
		# and add it to merged_rows, setting qr_days to default_days_dict
		if task_id not in merged_rows:
			entry = QClockRow(tw_entry)
			merged_rows[task_id] = entry
			entry[_.qr_id] = task_id
			entry[_.qr_days] = _default_days_dict(
				week_dates, tw_entry[_.tw_project], tw_entry[_.tw_taskgroup]
			)
			#entry['qr_icon'] = get_project_icon(tw_entry[_.tw_project], None)
			#entry['qr_is_qshot'] = entry[_.qr_data_type] in qclock_config.TASK_TYPES['qshot']
		else:
			# The corresponding QClockRow has already been added to  merged_rows
			entry = merged_rows[task_id]

		# Add the TaskWorkEntry object to the days dict for the corresponding day of the week
		entry[_.qr_days][daystr] = tw_entry # ***** THIS IS WHERE QR_DAYS IS SET ****
	# -------------------------------------------------------------------------

	# Add some extra attributes to each QClockRow object and each TaskWork.
	# Maybe move this to QclockRow?

	for row in merged_rows.values():
		row['hello'] = 'kw2o02b2'
		row['entity_type'] = c.QCLOCK_DATA
		for day in row[_.qr_days].values():
			day['user'] = qshot._entity_hash(user)
			day['activity'] = {
				'label': row[_.qr_taskgroup]['label'],
				'category': row[_.qr_taskgroup]['category']
			}

		# Cheap status hack - just set the most applicable status if any entry in list has a status
		statuses = list(set([
			tw[_.tw_status]
			for tw in row[_.qr_days].values()
			if tw[_.tw_hours] and tw[_.tw_status]
		]))
		submit = qclock_config.approval.submit [2]
		review = qclock_config.approval.review [2]
		reject = qclock_config.approval.reject [2]
##		approve= qclock_config.approval.approve[2]

		if statuses:
			#first_chck_for = ['rej', 'mod', 'review']
			#for x
			if any([x==submit for x in statuses]):
				row[_.qr_workstAtus] = submit
			elif any([x=='mod' for x in statuses]):
				row[_.qr_workstAtus] = 'mod'
			elif any([x==review for x in statuses]):
				row[_.qr_workstAtus] = review
			elif any([x==reject for x in statuses]):
				row[_.qr_workstAtus] = reject
			else:
				row[_.qr_workstAtus] = 'PISS:'+statuses[0]

	if hide_empty:
		# not working, fix later
		merged_rows2 = [] # type: list[QClockRow]
		for row in merged_rows.values():
			if any([d.get(_.tw_hours) for d in row[_.qr_days].values()]): # type: ignore
				merged_rows2.append(row)
		return merged_rows2
	return list(merged_rows.values())

def _default_days_dict(week_dates, project, taskgroup):
	# type: (list[dt.datetime], ProjectEntry, TaskGroupEntry) -> dict[str, DayPlaceHolder]
	days = {}
	for d in week_dates:
		key = d.strftime('%a').lower()
		days[key] = DayPlaceHolder(**{
			'date': d,
			_.tw_date: d,
			_.tw_hours: 0,
			'placeholder': True,
			_.tw_status: '',
			_.tw_code: '',
			_.tw_id: None,
			_.tw_project: project,
			_.tw_taskgroup: taskgroup,
			_.tw_comment: '',
			_.tw_comment: '',
			'hello': '320292j',
		})
	return days


def _fetch_qs_hours(user_id, dates, qshot_filters, raw_data=False):
	"""
	Does database or REST query, cleans up data a bit and returns list of `TaskWorkEntry` objects
	"""
	# type: (int|long, list[dt.datetime], dict, bool) -> list[TaskWorkEntry]

	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
	querystr = ''
	if qshot_filters:
		if user_id or dates:
			raise qshot.exc.ArgumentError('Cannot use user_id/dates arguments with qshot_filters')
		else:
			querystr, taskworks = queries.fetch_raw_taskworks(
				qshot_filters=qshot_filters, return_query=True
			)
	else:
		params = {
			'start_date': dates[0], # type: ignore
			'end_date': dates[-1], # type: ignore
			'user_id': user_id
		}
		if qshot.REST:
			endpoint = (
				'qclock/taskworks'
				'?start_date={start_date}'
				'&end_date={end_date}'
				'&user_id={user_id}'
			).format(**params)
			taskworks = qshot._api_request(endpoint)
		else:
			taskworks = queries.fetch_raw_taskworks(**params)

	rows = []
	for db_row in taskworks:
		# Generate a code based on project, task, task group information
		db_row[_.tw_code] = '%s/%s/%s/%s' % (
			db_row['project.name'] or db_row['project.code'] or 'zzzZZZzzz',
			db_row['task.code'] or 'zzzZZZzzz',
			db_row['taskgroup.category'] or 'zzzZZZzzz',
			db_row['taskgroup.label'] or 'zzzZZZzzz'
		) # fixme: whats this good for? Guess the default code isnt good enough

		# Determine the data type based on task and task group information
		if not db_row['task.link_type'] or db_row['task.link_type'].lower()=='qore':
			#assert _.tw_tasktype_whatev # nav helper
			if not db_row['taskgroup.category']:
				qshot.RAISE_HELL(_.tw_tasktype_whatev)
				db_row[_.tw_raw_datatype] = 'ERROR NO CATEGORY 15744'
			elif (db_row['taskgroup.category'].lower() in ('administrasjon', 'administrasjon', 'it')):
				db_row[_.tw_raw_datatype]= 'Studio Activities'
			else:
				db_row[_.tw_raw_datatype] = 'Project Activities'

		else:
			db_row[_.tw_raw_datatype] = '%s Tasks' %  db_row['task.link_type'].capitalize()

		##db_row['feTCHed']  = fetched
		if isinstance(db_row['date'], basestring):
			try:
				db_row['date'] = dt.datetime.strptime(db_row['date'], '%Y-%m-%d').date()
			except:
				qshot.report_exception()
				db_row['date'] = dt.date(1975, 1, 3)

		if db_row[_.tw_date]:
			db_row['day_name'] = db_row[_.tw_date].strftime('%a')
			db_row['week']     = db_row[_.tw_date].isocalendar()[1]
		else:
			# error on tw id: 1686 - kardemommeby / q068.0_anim - Sondre.j (2021-10-06)
			db_row['day_name'] = 'ERROR'
			db_row['week']     = 0
		rows.append(db_row)

	# Return the result in raw format if requested, otherwise convert each row to a
	# TaskWorkEntry instance and add additional information
	if qshot_filters:
		for db_row in rows:
			db_row['user_id']      = db_row['user.id']
			db_row['taskgroup_id'] = db_row['taskgroup.id']
			db_row['project_id']   = db_row['project.id']
			db_row['projectname']  = db_row['project.code']
		#response = rows

	if raw_data:
		response = rows
	else:
		response = list(map(datatypes.TaskWorkEntry, rows))

	# Add the query string to each object in the response (shown in debug panel in gui)
	try:
		printable_query = (
			queries.TASKWORK_QUERY
			.replace(':start_date', "'%s'" % dates[0])
			.replace(':end_date', "'%s'" % dates[-1])
			.replace(':user_id', "'%s'" % user_id)
		)
	except:
		printable_query = querystr

	for row in response:
		row['_QUERY'] = datatypes.SqlQueryString(printable_query) # type: ignore

	return response

@qshot.catch_errors
def get_project_icon(qs_project, fm_project=None, activity=''):
	if qshot.REST_NO_SQLA:
		return
	icon = None
	fm_project = fm_project or {}
	if qs_project:
		try:
			icon = api_project.get_project_icon(qs_project)
		except Exception as err:
			print(repr(err) + ' # 233y732')
			icon = None

	if not icon and fm_project:
		icon = api_project.get_project_logo(fm_project['name'] or fm_project['code'])
	if not icon and activity:
		icon = api_project.get_project_logo(activity)
	if not icon and (fm_project and fm_project['name']) or activity:
		prj = (fm_project['name'] or '').lower() + activity.lower()
		if 'pipeline' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\pipe.png")
		elif 'administrasjon' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\management2.png")
		elif 'sykdom' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\sick.png")

	return icon # type: Icon
