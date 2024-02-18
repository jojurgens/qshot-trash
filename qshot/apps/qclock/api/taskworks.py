# -*- coding: utf-8-*-
from qshot.qsix import range2, basestring, long

import logging
import datetime as dt

import qshot
from qshot.icons2 import Icon
from qshot import api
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
	    week = None, # type: int
	    year = None, # type: int
	    hide_empty = False
	):
	u"""
    The task rows in the main QClock gui

    .-----------------------------------------------------------------------.
    |   Project/Activity | status | mon | tue | wed | thu | fri | sun | sat  |
    -------------------------------------------------------------------------

    consist of a list of ``QClockRow`` entries that are returned by this function

    Each QClockRow entry has a ``days`` dict containing ``TaskWorkEntry``
    entries that make up the day data that is shown in each day cell in the gui.

    This function retrieves taskwork rows for a given week, with each row representing the hours
    worked on a single day on a specific task.
    consisting of QClockRow entries with a days dict containing TaskWorkEntry entries that are displayed in the main QClock GUI.

    The returned data looks something like this: ::

        {
           'code': 'Lystig Gjøk/Animasjon - Cgi supervisor/Animasjon/Cgi supervisor',
           'entity_type': 'QClock',

           'project': {'code': 'pipe', 'entity_type': 'Project', 'id': 1546L},
           'sequence': {'code': None, 'entity_type': 'Sequence', 'id': None},
           'task': {'code': 'It - Banke opp duer i parken\rTimefoering 2.0','entity_type': 'Task', 'id': 311030Le},
           'taskgroup': {'category': 'It', 'ended': 0, 'entity_type': 'Taskgroup', 'id': 1596L, 'label': 'Banke opp duer i parken\rTimefoering 2.0'},
           'user': {'entity_type': 'User', 'id': 15L, 'shortname': 'Jo'},

           'code': 'Lystig Gj\xf8k/Animasjon - Cgi supervisor/Animasjon/Cgi supervisor',
           'data_type': 'Project Activities',
           'days': {'fri': <DayPlaceHolder at 0xEA02048L>,
                    'mon': <DayPlaceHolder  <DayPlaceHolder at 0xEA02048L>,
                    'sat': <TaskWorkEntry 'lindgren_lystiggjok - Animasjon / Cgi supervisor / Animasjon - Cgi supervisor (Jo, 2023-04-01, 0.0 hrs)' at 0xea0f608L>,
                    ...}
           #'icon': Icon('C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/icons/projects/lindgren.png'),
           #'is_qshot': False,
           #'name': 'lindgren_lystiggjok / Cgi supervisor /  - Jo (2023-04-01)',
           'week': (13,)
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
	 Get a list of TaskWork dicts filtered by user and dates. For example... (abbreviated)
	  {'tw code': u'Pipeline / IT-Drift/It - Banke opp duer i parken\rTimefoering 2.0/It/Banke opp duer i parken\rTimefoering 2.0',
	   'tw comment': 'Did a lot of work',
	   'tw date': datetime.date(2023, 3, 27),
	   'tw day_name': ('Mon',),
	   'tw hours': 8.0,
	   'tw id': 121849L,
	   'tw name': u'pipe\\It\\Banke opp duer i parken\rTimefoering 2.0\\Jo\\2023-03-27',
	   'tw project': {u'code': u'pipe', 'entity_type': u'Project', u'id': 1546L},
	   'tw sequence': {u'code': None, 'entity_type': u'Sequence', u'id': None},
	   'tw task': {u'code': u'It - Banke opp duer i parken\rTimefoering 2.0','entity_type': u'Task', u'id': 311030Le},
	   'tw taskgroup': {u'category': u'It', u'ended': 0, 'entity_type': u'Taskgroup', u'id': 1596L, u'label': u'Banke opp duer i parken\rTimefoering 2.0'},
	   'tw user': {'entity_type': u'User', u'id': 15L, u'shortname': u'Jo'},
	   'tw week': (13,)}
	"""
	taskwork_entries = _fetch_qs_hours(user['id'], week_dates)  # type: list[TaskWorkEntry]
	taskwork_entries = sorted(taskwork_entries, key= lambda x: x[_.tw_date] or dt.date(1900, 1, 1))

	# Create a default dictionary with the seven week_dates as keys and
	# DayPlaceHolder objects as values. We will replace the day placeholders with
	# TaskWork entries on the days where they exist
	merged_rows = {} # type: dict[int, QClockRow]

	for tw_entry in taskwork_entries:
		try:
			daystr = tw_entry[_.tw_date].strftime('%a').lower()
		except:
			qshot.report_exception()

		task_id = tw_entry[_.tw_task]['id']
		# If the task ID is not already in merged_rows, create a new QClockRow object
		# and add it to merged_rows, setting qr_days to default_days_dict
		if task_id not in merged_rows:
			entry = QClockRow(tw_entry)
			merged_rows[task_id] = entry
			entry[_.qr_id] = task_id
			entry[_.qr_days] = _default_days_dict(week_dates, tw_entry[_.tw_project])
			#entry['qr_icon'] = get_project_icon(tw_entry[_.tw_project], None)
			#entry['qr_is_qshot'] = entry[_.qr_data_type] in qclock_config.TASK_TYPES['qshot']
		else:
			# The corresponding QClockRow has already been added to  merged_rows
			entry = merged_rows[task_id]

		# Add the TaskWorkEntry object to the qr_days dict for the corresponding day of the week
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

	if hide_empty:
		# not working, fix later
		merged_rows2 = [] # type: list[QClockRow]
		for row in merged_rows.values():
			if any([d.get(_.tw_hours) for d in row[_.qr_days].values()]): # type: ignore
				merged_rows2.append(row)
		return merged_rows2
	return list(merged_rows.values())

def _default_days_dict(week_dates, project):
	# type: (list[dt.datetime], ProjectEntry) -> dict[str, DayPlaceHolder]
	days = {}
	for d in week_dates:
		key = d.strftime('%a').lower()
		days[key] = DayPlaceHolder(**{
			'date': d,
			_.tw_date: d,
			_.tw_hours: 0,
			'placeholder': True,
			_.tw_status: '',
			_.tw_project: project,
			_.tw_worktype: '',
			'hello': '320292j',
		})
	return days


def _fetch_qs_hours(user_id=None, dates=None, qshot_filters=None, raw_data=False):
	"""Returns data like this...

	[<TaskWorkEntry 'pipe - It / Timef?ing 2.0 / It - Timef?ring 2.0 (Jo, 2023-12-04, 0.0 hrs)'' at 0x26709894188>,
	 <TaskWorkEntry 'pipe - It / SnekkerArbeid / It - SnekkerArbeid (Jo, 2023-12-04, 0.0 hrs)'' at 0x26708115248>,
	]

	TaskWorkEntry example (abbreviated)

	    {'_QUERY': < ... retired = FALSE AND date >= '2023-12-04' AND date <= '2023-12-10' AND User.id = '15' >,
		'_db_row': {'_metadata': None, '_thumbnail': None,...},
		'_name': 'pipe - It / Timeføring 2.0 / It - Timeføring 2.0 (Jo, 2023-12-04, 0.0 hrs)',
		'projectname': 'pipe',
		'tw-asset': {'code': None, 'entity_type': 'Asset', 'id': None, 'type': None},
		...
		'tw-project': {'brand': '', 'code': 'pipe', 'department': 1, 'id': 1546, 'tb': 101 ...}
		'tw-task': {'code': 'It - Timeføring 2.0', 'id': 311090, 'taskgroup_id': 1768, taskgroupdefault_id': 1236, ...
		'tw-taskgroup': { ...},
		'tw-user': {'entity_type': 'User', 'id': 15, 'shortname': 'Jo', 'tb': 53},
		'tw-week': 49}

	NOte that we are using ugly prefixes on everything - tw_code instead of just code. This will be removed/rep;aced with contants
	"""
	# type: (int|long, list[dt.datetime], dict, bool) -> list[TaskWorkEntry]

	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
	if qshot_filters is not None:
		if user_id or dates:
			raise qshot.exc.ArgumentError('Cannot use user_id/dates arguments with qshot_filters')
		else:
			querystr, taskworks = queries.fetch_raw_taskworks(
				qshot_filters=qshot_filters, return_query=True
			)
	else:
		params = {
			'start_date': dates[0],
			'end_date': dates[-1],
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

	fetched = dt.datetime.now()

	rows = []
	for entry in taskworks:
		data = entry

		# Generate a code based on project, task, task group information
		data['code'] = '%s/%s/%s/%s' % (
			data['project.name'] or data['project.code'] or 'zzzZZZzzz',
			data['task.code'] or 'zzzZZZzzz',
			data['taskgroup.category'] or 'zzzZZZzzz',
			data['taskgroup.label'] or 'zzzZZZzzz'
		) # fixme: whats this good for? Guess the default code isnt good enough

		# Determine the data type based on task and task group information
		if not data['task.link_type'] or data['task.link_type'].lower()=='qore':
			assert _.tw_tasktype_whatev # nav helper
			if not data['taskgroup.category']:
				qshot.RAISE_HELL(_.tw_tasktype_whatev)
				data[_.tw_raw_datatype] = 'ERROR NO CATEGORY 15744'
			elif (data['taskgroup.category'].lower() in ('administrasjon', 'administrasjon', 'it')):
				data[_.tw_raw_datatype]= 'Studio Activities'
		# Determine the row type based on task and task group information
		if not row['task.link_type'] or row['task.link_type'].lower()=='qore':
			if not row['taskgroup.category']:
					row[_.tw_worktype] = 'ERROR NO CATEGORY 15744'
			elif (row['taskgroup.category'].lower() in ('administrasjon', 'administrasjon', 'it')):
					row[_.tw_worktype] = 'Studio Activities'
			else:
					row[_.tw_worktype] = 'Project Activities'
		else:
				row[_.tw_worktype] = '%s Tasks' %  row['task.link_type'].capitalize()

		data['feTCHed']  = fetched
		if isinstance(entry['date'], basestring):
			try:
				entry['date'] = dt.datetime.strptime(entry['date'], '%Y-%m-%d').date()
			except:
				qshot.report_exception()
				entry['date'] = dt.date(1975, 1, 3)

		if entry['date']:
			data['day_name'] = entry['date'].strftime('%a')
			data['week']     = entry['date'].isocalendar()[1]
		else:
			# error on tw id: 1686 - kardemommeby / q068.0_anim - Sondre.j (2021-10-06)
			data['day_name'] = 'ERROR'
			data['week']     = 0
		rows.append(entry)

	# Return the result in raw format if requested, otherwise convert each row to a
	# TaskWorkEntry instance and add additional information
	if raw_data:
		if qshot_filters is not None:
			for row in rows:
				row['user_id']      = row['user.id']
				row['taskgroup_id'] = row['taskgroup.id']
				row['project_id']   = row['project.id']
				row['projectname']  = row['project.code']
		response = rows
	else:
		response = list(map(datatypes.TaskWorkEntry, rows))

		# Add the query information to each object in the response
		if response and qshot_filters is not None:
			printable_query = querystr
		else:
			printable_query = \
				queries.TASKWORK_QUERY.replace(':start_date', "'%s'" % dates[0])\
					                  .replace(':end_date', "'%s'" % dates[-1])\
					                  .replace(':user_id', "'%s'" % user_id)
		for row in response:
			row._QUERY = datatypes.SqlQueryString(printable_query) # type: ignore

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
