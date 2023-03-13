from __future__ import print_function, absolute_import

import qshot
import datetime as dt
from qshot import _entity_hash as _hash
from qshot.icons2 import Icon
from qshot import api
from qshot.sql import model as m

from .cache import Cache
from .. import datatypes as qdbg
from .. import config
# ToDo:
#  Get qs hours for specific time range, not just one week at a time

from qshot.qsix import range2, map2

import logging
import datetime as dt
import qshot
from qshot import helpers as h, constants as c
from . import qshot_hours as qs_read
from .. import datatypes as qdbg
from .. import config
from .mega_shitball_query import MegaQueryRow

LOG = logging.getLogger(__name__)


from qshot.sql import session
from sqlalchemy.sql import text
import sqlalchemy.engine.base



class DayPlaceHolder(qshot.sdict):
	pass

def get_weekview_hours(user, week, hide_empty=False):
	"""
	Take the result from _merge_qshot_qore_hours() and rotate it horizontally
	for gui display
	"""
	week_start = h.days_in_week(config.YEAR, week)[0]
	week_dates = [week_start + dt.timedelta(days=d) for d in range2(7)]
	del week_start
	qs_rows = get_qs_hours(user['id'], week_dates)
	qs_rows = sorted(qs_rows, key= lambda x: x.qq_date)

	default_days_dict = {
		d.strftime('%a').lower(): {
			'date': d,
			'qq_date': d,
			'placeholder': True,
			'hello': '320292j'
		}
		for d in week_dates
	}
	default_days_dict = DayPlaceHolder(default_days_dict)

	merged_rows = {}

	def merge_qs_rows(qs_row, # type: MegaQueryRow
					  merged_rows,
					  default_days_dict):
		if merged_rows != []:
			qshot.RAISE_HELL(';lwskp-wddk')
		for i, qs_row in enumerate(qs_rows):
			qs_taskwork_id = qs_row.qq_id
			task_id = qs_row.qq_task_id#['task']['id']

			if task_id not in merged_rows:
				entry = qdbg.QsActivityRow(qs_row) \
					if qdbg.MAP_STUFF else qs_row.copy()

				merged_rows[task_id] = entry
				entry['id'] = task_id

				entry['days'] = default_days_dict.copy()
				entry['icon'] = qs_read.get_project_icon(qs_row.qqq_project, None)
			else:
				entry = merged_rows[task_id]

			day = qs_row.qq_date.strftime('%a').lower()
			entry['days'][day] = qs_row # qdbg.QsDayEntry(qs_row) if qdbg.MAP_STUFF else qs_row

			#day_entry = qdbg.QsDayEntry(qs_row) \
			#	if qdbg.MAP_STUFF else qs_row.copy()
			day_entry =  qs_row.copy()
			day_entry['qa_hours_id'] = None
			day_entry['qs_taskwork_id'] = qs_taskwork_id
			daystr = day_entry.qq_date.strftime('%a').lower()
			entry['days'][daystr] = day_entry

		for bollebasj in merged_rows.values():
			tw_ids = [d['qs_taskwork_id']
					  for d in bollebasj['days'].values()
					  if d.get('qs_taskwork_id')]
			bollebasj['qs_taskwork_ids'] = tw_ids#','.join(map(str, tw_ids))

	merge_qs_rows(qs_rows, merged_rows, default_days_dict)

	# -------------------------------------------------------------------------

	for row in merged_rows.values():
		row['hello'] = 'kw2o02b2'
		row['entity_type'] = c.QCLOCK_DATA
		for day in row['days'].values():
			day['user'] = qshot._entity_hash(user)
			day['activity'] = {
				'label': row.qq_taskgroup_label,
				'category': row.qq_taskgroup_category
				}

	if hide_empty:
		merged_rows2 = []
		for row in merged_rows.values():
			if any([d.get('hours') for d in row['days'].values()]):
				merged_rows2.append(row)
		return merged_rows2
	return list(merged_rows.values())



def get_qs_hours(user_id, # type int | long
				 dates, # type: list[dt.datetime]
				 ):
	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
                                          'activity_number', 'activity_type')})

	from . import mega_shitball_query
	taskworks = mega_shitball_query.execute(
		start_date = dates[0],
		end_date = dates[-1],
		user_id = user_id
	) # type: list[MegaQueryRow]
	fetched = dt.datetime.now()

	# Do some cleaning so that we only return the data we may actually have
	# some use for in QClock. The queries above will be optimized so that we
	# don't fetch so much redundant data that we're just throwing away here0
	rows = []
	for entry in taskworks: # record = taskworks[0]
		#if MEGA_FUNKY_NEW_QUERY_HO_HEY: # entry: <MegaQueryRow 'spermageddon - Forarbeid / NEW EMPLOYEE SETUP / None (Karl, 2023-02-01)' at 0xd3c5f88L>
		is_qshot_task = entry.qq_created_by_str != 'Qore'  #{'qq_taskgroup_label': u'NEW EMPLOYEE SETUP', 'qqq_asset': {u'code': None, u'type': None, u'id': None}, 'qq_hours': 7.5, '_db_row': (u'Forarbeid', u'NEW EMPLOYEE SETUP', 212305L, 5715L, None, None, 0, u'Qore', 5715L, 109875L, u'Forarbeid - NEW EMPLOYEE SETUP', u'spermageddon\\Forarbeid\\NEW EMPLOYEE SETUP\\Karl\\2023-02-01', datetime.date(2023, 2, 1), u'Karl', u'', 7.5, u'', None, 1439L, u'spermageddon', u'Spermageddon', None, 395L, None, None, 967L, 37L, u'Karl', None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None), 'qqq_user': {u'shortname': u'Karl', u'tb': 37L, u'id': 967L}, '_name': u'spermageddon - Forarbeid / NEW EMPLOYEE SETUP / None (Karl, 2023-02-01)', 'qq_created_by_str': u'Qore', 'qq_id': 109875L, 'projectname': u'spermageddon', 'qq_project_name': u'Spermageddon', '_QUERY': 'SELECT\n    IF ( LENGTH(TaskGroup.category) > 0,\n\t     TaskGroup.category,\n\t\t TaskGroupDefault.category_label )\n\t\t AS "taskgroup.category",\n\tIF ( LENGTH(TaskGroup.label) > 0,\n\t     TaskGroup.label,\n\t\t TaskGroupDefault.label )\n\t\t AS "taskgroup.label",\n\tTaskGroupDefault.number AS "taskgroup.number",\n\tTaskGroup.id            AS "taskgroup.taskgroup_id",\n\tTaskGroup.start_date    AS "taskgroup.start_date",\n\tTaskGroup.end_date      AS "taskgroup.end_date",\n\tTaskGroup.ended         AS "taskgroup.ended",\n\n\tTaskWork.created_by_str,\n\tTaskWork.taskgroup_id,\n\tTaskWork.id,\n\tTaskWork.`code`,\n\tTaskWork.`name`,\n\tTaskWork.`date`,\n\tTaskWork.username,\n\tTaskWork.step,\n\tTaskWork.hours,\n\tTaskWork.comment,\n\tTaskWork._metadata,\n\n\tProject.id         AS "project.id",\n\tProject.`code`     AS "project.code",\n\tProject.`name`     AS "project.name",\n\tProject.tb         AS "project.tb",\n\tProject.fm         AS "project.fm",\n\tProject.start_date AS "project.start_date",\n\tProject.due_date   AS "project.due_date",\n\n\t`User`.id          AS "user.id",\n\t`User`.tb          AS "user.tb",\n\t`User`.shortname   AS "user.shortname",\n\n\tTask.id            AS "task.id",\n\tTask._thumbnail    AS "task.thumbnail",\n\tTask.`code`        AS "task.code",\n\tTask.step          AS "task.step",\n\tTask.retired       AS "task.retired",\n\tTask.`status`      AS "task.status",\n\tTask.bid_days      AS "task.bid_days",\n\tTask.days_adjust   AS "task.days_adjust",\n\tTask.worked        AS "task.worked",\n\tTask.remaining     AS "task.remaining",\n\tTask.link_type     AS "task.link_type",\n\n\tSequence.id        AS "sequence.id",\n\tSequence.`code`    AS "sequence.code",\n\n\tAsset.id           AS "asset.id",\n\tAsset.`code`       AS "asset.code",\n\tAsset.type         AS "asset.type"\n\nFROM `TaskWork`\n\tLEFT OUTER JOIN Project          ON Taskwork.project_id = Project.id\n\tLEFT OUTER JOIN `User`           ON Taskwork.user_id    = `User`.id\n\tLEFT OUTER JOIN Task             ON Taskwork.task_id    = Task.id\n\tLEFT OUTER JOIN Sequence         ON Task.sequence_id    = Sequence.id\n\tLEFT OUTER JOIN Asset            ON Task.asset_id       = Asset.id\n\tLEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id = TaskGroup.id\n\tLEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id\nWHERE\n    /*taskwork.retired = FALSE\n\tAND taskwork.`date` >= \'2020-02-27\'\n\tAND taskwork.`date` <= \'2023-03-05\'\n\tGROUP BY taskwork.id\nGROUP BY taskwork.id\nORDER BY TaskWork.`code` DESC*/\n\tTaskWork.retired = FALSE\n\tAND TaskWork.`date` >= \'2023-01-30\'\n\tAND TaskWork.`date` <= \'2023-02-05\'\n\tAND `User`.id = \'967\'\nGROUP BY taskwork.id\nORDER BY TaskWork.`code` DESC', 'qqq_taskgroup': {u'category': u'Forarbeid', u'end_date': None, u'number': 212305L, u'label': u'NEW EMPLOYEE SETUP', u'ended': 0, u'taskgroup_id': 5715L, u'start_date': None}, 'qq_task_id': None, 'status': None, 'qq_task_retired': None, 'data_type': 'Project Activities', 'qqq_project': {u'due_date': None, u'code': u'spermageddon', u'name': u'Spermageddon', u'fm': 395L, u'id': 1439L, u'tb': None, u'start_date': None}, 'step': u'', 'qqq_taskwork': {u'comment': u'', u'username': u'Karl', u'created_by_str': u'Qore', u'code': u'Forarbeid - NEW EMPLOYEE SETUP', u'date': datetime.date(2023, 2, 1), u'name': u'spermageddon\\Forarbeid\\NEW EMPLOYEE SETUP\\Karl\\2023-02-01', u'hours': 7.5, u'_metadata': None, u'step': u'', u'taskgroup_id': 5715L, u'id': 109875L}, 'qq_name': u'spermageddon\\Forarbeid\\NEW EMPLOYEE SETUP\\Karl\\2023-02-01', 'qqq_sequence': {u'code': None, u'id': None}, 'qq_date': datetime.date(2023, 2, 1), 'qq_taskgroup_category': u'Forarbeid', 'qq_project_code': u'spermageddon', 'qqq_task': {u'status': None, u'code': None, u'retired': None, u'days_adjust': None, u'bid_days': None, u'remaining': None, u'thumbnail': None, u'step': None, u'worked': None, u'id': None, u'link_type': None}, 'qq_comment': u''}
		if is_qshot_task and entry.qq_task_retired: # data_type in
			continue
		entry.update({
			'source':    'qshot',
			'fetched':   fetched,
			'day_name':  entry.qq_date.strftime('%a'),
			'qore_crap': None,
			'week':      entry.qq_date.isocalendar()[1]
		})
		rows.append(entry)
	return rows


def get_project_icon(qs_project, fm_project, activity=''):
	icon = None
	if qs_project:
		icon = api.project.get_project_logo(qs_project['code'])
	if not icon and fm_project:
		icon = api.project.get_project_logo(fm_project['name'] or fm_project['code'])
	if not icon and activity:
		icon = api.project.get_project_logo(activity)
	if not icon and (fm_project and fm_project['name']) or activity:
		prj = (fm_project['name'] or '').lower() + activity.lower()
		if 'pipeline' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\pipe.png")
		elif 'administrasjon' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\management2.png")
		elif 'sykdom' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\sick.png")

	return icon
