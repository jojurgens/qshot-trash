from qshot.qsix import range2, basestring
import logging
import datetime as dt

import qshot
from qshot.icons2 import Icon
from qshot import api
import qshot.api.project as api_project
from qshot import helpers as h, constants as c

from ..datatypes import QClockRow, DayPlaceHolder
from .. import config as qclock_config
from . import queries
##from . import mega_shitball_query

LOG = logging.getLogger(__name__)

if qshot.TYPE_CHECKING:
	from qshot.sql import model as m
	from qshot import api
	from ..datatypes import TaskWorkEntry



def get_taskworks(user, # type: dict | m.User | api.UserEntity
                  week, # type: int
                  hide_empty=False
                  ):
	"""
	The task rows in the main QClock gui

	.-----------------------------------------------------------------------.
	|   Project/Activity | status | mon | tue | wed | thu | fri | sun | sat  |
	-------------------------------------------------------------------------

	cosist of a list of ``QClockRow`` entries,. that are returned by this function

	Each QClockRow entry has a ``days`` dict containing ``TaskWorkEntry``
	entries that make up the daya that is shown in each day cell in the guy
	"""
	week_start = h.days_in_week(qclock_config.YEAR, week)[0] # type: dt.datetime # type: ignore
	week_dates = [week_start + dt.timedelta(days=d) for d in range2(7)]
	del week_start
	qs_rows = _get_qs_hours(user['id'], week_dates) # type: list[TaskWorkEntry]
	qs_rows = sorted(qs_rows, key= lambda x: x.tw_date)

	default_days_dict = {
		d.strftime('%a').lower(): DayPlaceHolder(**{
			'date': d,
			'tw_date': d,
			'tw_hours': 0,
			'placeholder': True,
			'hello': '320292j'
		})
		for d in week_dates
	}
	#default_days_dict = datatypes.DayPlaceHolder(default_days_dict)

	merged_rows = {} # type: dict[int, QClockRow]

	for qs_row in qs_rows:
		task_id = qs_row.tw_task_id

		if task_id not in merged_rows:
			entry = QClockRow(qs_row)

			merged_rows[task_id] = entry
			entry['id'] = task_id

			entry['qr_days'] = default_days_dict.copy()
			entry['qr_icon'] = get_project_icon(qs_row.tw_project, None)
			entry['qr_is_qshot'] = entry['qr_data_type'] in qclock_config.TASK_TYPES['qshot']

		else:
			entry = merged_rows[task_id]

		daystr = qs_row.tw_date.strftime('%a').lower()
		entry['qr_days'][daystr] = qs_row

		#day_entry =  qs_row.copy()
		#day_entry['qa_hours_id'] = None
##		qs_row['qs_taskwork_id'] = qs_taskwork_id
##		daystr = day_entry.tw_date.strftime('%a').lower() # type: str
##		entry['qr_days'][daystr] = day_entry

	for bollebasj in merged_rows.values():
		tw_ids = [d['qs_taskwork_id']
				  for d in bollebasj['qr_days'].values()
				  if d.get('qs_taskwork_id')] # type: list[int]
		bollebasj['qs_taskwork_ids'] = tw_ids #','.join(map(str, tw_ids))

	# -------------------------------------------------------------------------

	for row in merged_rows.values():
		row['hello'] = 'kw2o02b2'
		row['entity_type'] = c.QCLOCK_DATA
		for day in row['qr_days'].values():
			day['user'] = qshot._entity_hash(user)
			day['activity'] = {
				'label': row.qr_taskgroup_label,
				'category': row.qr_taskgroup_category
				}

	if hide_empty:
		merged_rows2 = []
		for row in merged_rows.values():
			if any([d.get('tw_hours') for d in row.days.values()]): # type: ignore
				merged_rows2.append(row)
		return merged_rows2
	return list(merged_rows.values())

from . import queries
from .. import datatypes


def _get_qs_hours(user_id, # type int | long
				 dates, # type: list[dt.datetime]
                 raw_data = False
				 ):
	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
##	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	#default_row.update({k: None for k in ('activity_label', 'activity_name',
    #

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
		taskworks = queries.get_taskworks(**params)

	#taskworks = queries.get_taskworks(
	#	start_date = dates[0],
	#	end_date = dates[-1],
	#	user_id = user_id
	#) # type: list[TaskWorkEntry]

	fetched = dt.datetime.now()

	rows = []
	for entry in taskworks: # record = taskworks[0]
		data = entry

		# Generate a code based on project, task, task group information
		data['code'] = '%s/%s/%s/%s' % (
			data['project.name'] or data['project.code'] or 'zzzZZZzzz',
			data['task.code'] or 'zzzZZZzzz',
			data['taskgroup.category'] or 'zzzZZZzzz',
			data['taskgroup.label'] or 'zzzZZZzzz'
		)

		# Determine the data type based on task and task group information
		if not data['task.link_type'] or data['task.link_type'].lower()=='qore':
			if not data['taskgroup.category']:
				data['data_type'] = 'ERROR 238327623'
			elif (data['taskgroup.category'].lower()
			      in ('administrasjon', 'administrasjon', 'it')):
				data['data_type'] = 'Studio Activities'
			else:
				data['data_type'] = 'Project Activities'
		else:
			data['data_type'] = '%s Tasks' %  data['task.link_type'].capitalize()

		data['fetched']  = fetched
		if isinstance(entry['date'], basestring):
			entry['date'] = dt.datetime.strptime(entry['date'], '%Y-%m-%d').date()
		data['day_name'] = entry['date'].strftime('%a'),
		data['week']     = entry['date'].isocalendar()[1],
			#'qr_is_qshot': self.tg_qshot_type in TASK_TYPES['qshot']
##		})
		rows.append(entry)

	# Return the result in raw format if requested, otherwise convert each row to a
	# TaskWorkEntry instance and add additional information
	if raw_data:
		response = rows
	else:
		response = list(map(datatypes.TaskWorkEntry, rows)) # type: list[TaskWorkEntry]

		# Add the query information to each object in the response
		if response:
			printable_query = \
				queries.TASKWORK_QUERY.replace(':start_date', "'%s'" % dates[0])\
					                  .replace(':end_date', "'%s'" % dates[1])\
					                  .replace(':user_id', "'%s'" % user_id)

			for row in response:
				row._QUERY = datatypes.SqlQueryString(printable_query) # type: ignore

	return response # type: list[TaskWorkEntry]


def get_project_icon(qs_project, fm_project=None, activity=''):
	if qshot.REST_NO_SQLA:
		return
	icon = None
	fm_project = fm_project or {}
	if qs_project:
		icon = api_project.get_project_icon(qs_project)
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
