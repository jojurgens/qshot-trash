import qshot
from qshot.qsix import map2
from qshot.sql import session
from sqlalchemy.sql import text
import sqlalchemy.engine.base
import qshot.thumbnail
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
	TaskWork.code,
	TaskWork.name,
	TaskWork.date,
	TaskWork.username,
	TaskWork.step,
	TaskWork.hours,
	TaskWork.comment,
	TaskWork._metadata,

	Project.id         AS "project.id",
	Project.code       AS "project.code",
	Project.name       AS "project.name",
	Project.tb         AS "project.tb",
	Project.fm         AS "project.fm",
	Project.start_date AS "project.start_date",
	Project.due_date   AS "project.due_date",

	User.id          AS "user.id",
	User.tb          AS "user.tb",
	User.shortname   AS "user.shortname",

	Task.id            AS "task.id",
	Task._thumbnail    AS "task.thumbnail",
	Task.code          AS "task.code",
	Task.step          AS "task.step",
	Task.retired       AS "task.retired",
	Task.status        AS "task.status",
	Task.bid_days      AS "task.bid_days",
	Task.days_adjust   AS "task.days_adjust",
	Task.worked        AS "task.worked",
	Task.remaining     AS "task.remaining",
	Task.link_type     AS "task.link_type",

	Sequence.id        AS "sequence.id",
	Sequence.code      AS "sequence.code",

	Asset.id           AS "asset.id",
	Asset.code         AS "asset.code",
	Asset.type         AS "asset.type"

FROM TaskWork
	LEFT OUTER JOIN Project          ON Taskwork.project_id = Project.id
	LEFT OUTER JOIN User           ON Taskwork.user_id    = User.id
	LEFT OUTER JOIN Task             ON Taskwork.task_id    = Task.id
	LEFT OUTER JOIN Sequence         ON Task.sequence_id    = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id       = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
WHERE
	TaskWork.retired = FALSE
	AND Task.retired = FALSE
	AND TaskWork.date >= :start_date
	AND TaskWork.date <= :end_date
	AND User.id = :user_id
GROUP BY taskwork.id
ORDER BY TaskWork.code DESC

""".strip()

if qshot.database_config().sqlite:
	from . import _sqlite_check
	_sqlite_check()
	QUERY = QUERY.replace('IF', 'IIF')


def execute(
	query = QUERY, # type: str
	params=None, # type: dict | None # Parameters to pass to the SQL query
	engine=None, # type: sqlalchemy.engine.base.Engine | None
	connection=None, # type: sqlalchemy.engine.base.Connection | None # type: ignore
	close=True, # Close the database connection after the query is executed
	raw_data = False, # Return the raw result instead of processing it
	**params_as_kwargs # Additional parameters passed as keyword arguments
):
	"""The big one"""

	# If no connection is specified, get one from SqlAlchemy
	if connection is None:
		if engine is None:
			engine = session.get_engine()
		connection = engine.connect() # type: sqlalchemy.engine.base.Connection

	# If additional parameters are passed as keyword arguments, use them instead
	# of the "params" argument
	if params_as_kwargs:
		if params:
			raise ArithmeticError('bobpnbiososos')
		else:
			params = params_as_kwargs

	# Convert the query string to a SQLAlchemy text object
	# and execute the query with the given parameters
	querystr = text(query)
	resultset = connection.execute(querystr, params)  # type: ignore

	# Fetch the results and convert them to a dictionary format
	result = resultset.fetchall()
	result = map2(dict, result)

	# Close the database connection if requested
	if close:
		connection.close()

	# Process the result to add additional information
	for row in result:
		data = row

		# Generate a code based on project, task, task group information
		data['code'] = '%s/%s/%s/%s' % (
			data['project.name'] or data['project.code'] or 'zzzZZZzzz',
			data['task.code'] or 'zzzZZZzzz',
			data['taskgroup.category'] or 'zzzZZZzzz',
			data['taskgroup.label'] or 'zzzZZZzzz'
		)

		# Extract thumbnail information from the task data
		if data['task.thumbnail']:
			data['task.thumbnail'] = \
				qshot.thumbnail.extract_thumbnail(data['task.thumbnail'])

		# Determine the data type based on task and task group information
		if not data['task.link_type'] or data['task.link_type'].lower()=='qore':
			if data['taskgroup.category'].lower() \
			   in ('administrasjon', 'administrasjon', 'it'):
				data['data_type'] = 'Studio Activities'
			else:
				data['data_type'] = 'Project Activities'
		else:
			data['data_type'] = '%s Tasks' %  data['task.link_type'].capitalize()

	# Return the result in raw format if requested, otherwise convert each row TaskWorkEntry
	# instances and add additional information
	if raw_data:
		response = result
	else:
		response = list(map(datatypes.TaskWorkEntry, result)) # type: list[TaskWorkEntry]

		# Add the query information to each object in the response
		if response:
			printable_query = \
				QUERY.replace(':start_date', "'%s'" % params['start_date'])\
					 .replace(':end_date', "'%s'" % params['end_date'])\
					 .replace(':user_id', "'%s'" % params['user_id'])

			for row in response:
				row._QUERY = datatypes.SqlQueryString(printable_query) # type: ignore
	return response

if __name__=='__main__':
	res = execute(QUERY,
				  start_date = '2023-02-01',
				  end_date = '2023-02-05',
				  username = 'frode'
				  )
	for balle in res:
		print(balle)


