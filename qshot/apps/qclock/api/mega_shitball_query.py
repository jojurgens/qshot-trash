import datetime
from qshot.qsix import unicode, map2
from qshot.sql import session
from sqlalchemy.sql import text
import sqlalchemy.engine.base
import qshot.thumbnail
from .. import config
from .. import datatypes
from ..datatypes import TaskWorkEntry

QUERY = """
SELECT
    IF ( LENGTH(TaskGroup.category) > 0,
	     TaskGroup.category,
		 TaskGroupDefault.category_label )
		 AS "taskgroup.category",
	IF ( LENGTH(TaskGroup.label) > 0,
	     TaskGroup.label,
		 TaskGroupDefault.label )
		 AS "taskgroup.label",

	TaskGroupDefault.number AS "taskgroup.number",
	TaskGroup.id            AS "taskgroup.id",
	TaskGroup.start_date    AS "taskgroup.start_date",
	TaskGroup.end_date      AS "taskgroup.end_date",
	TaskGroup.ended         AS "taskgroup.ended",

	TaskWork.created_by_str,
	TaskWork.taskgroup_id,
	TaskWork.id,
	TaskWork.`code`,
	TaskWork.`name`,
	TaskWork.`date`,
	TaskWork.username,
	TaskWork.step,
	TaskWork.hours,
	TaskWork.comment,
	TaskWork._metadata,

	Project.id         AS "project.id",
	Project.`code`     AS "project.code",
	Project.`name`     AS "project.name",
	Project.tb         AS "project.tb",
	Project.fm         AS "project.fm",
	Project.start_date AS "project.start_date",
	Project.due_date   AS "project.due_date",

	`User`.id          AS "user.id",
	`User`.tb          AS "user.tb",
	`User`.shortname   AS "user.shortname",

	Task.id            AS "task.id",
	Task._thumbnail    AS "task.thumbnail",
	Task.`code`        AS "task.code",
	Task.step          AS "task.step",
	Task.retired       AS "task.retired",
	Task.`status`      AS "task.status",
	Task.bid_days      AS "task.bid_days",
	Task.days_adjust   AS "task.days_adjust",
	Task.worked        AS "task.worked",
	Task.remaining     AS "task.remaining",
	Task.link_type     AS "task.link_type",

	Sequence.id        AS "sequence.id",
	Sequence.`code`    AS "sequence.code",

	Asset.id           AS "asset.id",
	Asset.`code`       AS "asset.code",
	Asset.type         AS "asset.type"

FROM `TaskWork`
	LEFT OUTER JOIN Project          ON Taskwork.project_id = Project.id
	LEFT OUTER JOIN `User`           ON Taskwork.user_id    = `User`.id
	LEFT OUTER JOIN Task             ON Taskwork.task_id    = Task.id
	LEFT OUTER JOIN Sequence         ON Task.sequence_id    = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id       = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
WHERE
	TaskWork.retired = FALSE
	AND Task.retired = FALSE
	AND TaskWork.`date` >= :start_date
	AND TaskWork.`date` <= :end_date
	AND `User`.id = :user_id
GROUP BY taskwork.id
ORDER BY TaskWork.`code` DESC

""".strip()


def execute(
	query = QUERY, # type: str
	params=None,
	engine=None, # type: sqlalchemy.engine.base.Engine
	connection=None, # type: sqlalchemy.engine.base.Connection
	#as_dict=False,
	close=True,
	raw_data = False,
	**params_as_kwargs
):
	"""Much simplified query executer with less magic"""

	if not connection:
		if not engine:
			engine = session.get_engine()
		connection = engine.connect() # type: sqlalchemy.engine.base.Connection

	if params_as_kwargs:
		if params:
			raise ArithmeticError('bobpnbiososos')
		else:
			params = params_as_kwargs

	querystr = text(query)
	resultset = connection.execute(querystr, params)

	#if as_dict:
	#	result = resultset.mappings().all()
	#else:
	result = resultset.fetchall()
	result = map2(dict, result)
	if close:
		connection.close()

	for row in result:
		data = row

		data['code'] = '%s/%s/%s/%s' % (
			data['project.name'] or data['project.code'] or 'zzzZZZzzz',
			data['task.code'] or 'zzzZZZzzz',
			data['taskgroup.category'] or 'zzzZZZzzz',
			data['taskgroup.label'] or 'zzzZZZzzz'
		)

		if data['task.thumbnail']:
			data['task.thumbnail'] = \
				qshot.thumbnail.extract_thumbnail(data['task.thumbnail'])

		if not data['task.link_type'] or data['task.link_type'].lower()=='qore':
			if data['taskgroup.category'].lower() \
			   in ('administrasjon', 'administrasjon', 'it'):
				data['data_type'] = 'Studio Activities'
			else:
				data['data_type'] = 'Project Activities'
		else:
			data['data_type'] = '%s Tasks' %  data['task.link_type'].capitalize()

	if raw_data:
		response = result
	else:
		response = list(map(datatypes.TaskWorkEntry, result)) # type: list[TaskWorkEntry]

		if response:
			printable_query = \
				QUERY.replace(':start_date', "'%s'" % params['start_date'])\
					 .replace(':end_date', "'%s'" % params['end_date'])\
					 .replace(':user_id', "'%s'" % params['user_id'])

			for row in response:
				row._QUERY = datatypes.SqlQueryString(printable_query)

			if config.PRINT_SQL_QUERIES:
				print('-' * 100)
				print('/* mega_shitball_query.execute() */')
				#print('SELECT ... FROM ... WHERE%s\n' % printable_query.split('WHERE')[-1])
				print(printable_query)
				try:
					print('\n'.join(map(unicode, response)))
				except UnicodeEncodeError:
					print('FOUND %i SHiTHEADS' % len(response))
				print('-' * 100)
	return response # type list[TaskWorkEntry]

from qshot import sdict


if __name__=='__main__':
	res = execute(QUERY,
				  as_dict = True,
				  start_date = '2023-02-01',
				  end_date = '2023-02-05',
				  username = 'frode'
				  )
	for balle in res:
		print(balle)


