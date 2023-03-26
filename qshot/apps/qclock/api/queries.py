import time
import qshot
from qshot.qsix import map2
from qshot import loggers
from qshot.sql.helpers import _sq_exe
from .. import config as qclock_config
from ..api import _sqlite_check

LOG = loggers.getLogger(__name__)

_TEST_NEW_QUERY = False

TASKGROUP_QUERY = """
SELECT /* hello: 23djk028 */
	tgdef.version AS "version",
	IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "category",
	tgdef.code AS tdef_code,
	tg.code AS tg_code,
	IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "label",
	tgdef.number,
	tg.qshot_type AS taskgroup_type,
	tg.asset_type,
	tg.qshot_type,
	tg.step,
	tg.ended,
	tg.id
FROM
	taskgroup AS tg
	LEFT JOIN taskgroupdefault AS tgdef ON  tg.taskgroupdefault_id = tgdef.id
	LEFT JOIN project AS prj  ON  tg.project_id = prj.id
WHERE prj.id=:project_id
ORDER BY tgdef.category, tgdef.label
""".strip()

if qshot.database_config().sqlite:
	TASKGROUP_QUERY = TASKGROUP_QUERY.replace('IF', 'IIF')


TASKWORK_QUERY = """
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
	LEFT OUTER JOIN User             ON Taskwork.user_id    = User.id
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

##if qshot.database_config().sqlite:
##	from . import _sqlite_check
##	_sqlite_check()
##	QUERY = QUERY.replace('IF', 'IIF')

from qshot.sql import session
from sqlalchemy.sql import text

def get_taskworks(start_date = None, # type: dt.date | dt.datetime | str | None
				  end_date = None,   # type: dt.date | dt.datetime | str | None
				  user_id = None,    # type: int | None
				  engine=None,       # type: sqlalchemy.engine.base.Engine | None
				  connection=None,   # type: sqlalchemy.engine.base.Connection | None # type: ignore
				  close=True,        # Close the database connection after the query is executed
				  ):
	# FixMe: Do some cleaning so that we only return the data we may actually have
	# some use for in QClock. The queries above will be optimized so that we
	# don't fetch so much redundant data that we're just throwing away here
	if qshot.database_config().sqlite:
		# Raise if sqlite version is < 3.32.0
		_sqlite_check()

	params = {
	    'start_date': start_date,
	    'end_date': end_date,
	    'user_id': user_id
	}
	# If no connection is specified, get one from SqlAlchemy
	if connection is None:
		if engine is None:
			engine = session.get_engine()
		connection = engine.connect() # type: sqlalchemy.engine.base.Connection

	# Convert the query string to a SQLAlchemy text object
	# and execute the query with the given parameters
	querystr = text(TASKWORK_QUERY)
	resultset = connection.execute(querystr, params)  # type: ignore

	# Fetch the results and convert them to a dictionary format
	result = resultset.fetchall()
	result = map2(dict, result)

	# Close the database connection if requested
	if close:
		connection.close()

	for row in result:
		# Extract thumbnail information from the task data
		if row['task.thumbnail']:
			row['task.thumbnail'] = \
				qshot.thumbnail.extract_thumbnail(row['task.thumbnail'])

	return result # type: list[dict]


def get_activity_taskgroups(project_id):
	if qshot.database_config().sqlite:
		# Raise if sqlite version is < 3.32.0
		_sqlite_check()

	if qclock_config.PRINT_SQL_QUERIES:
		print(TASKGROUP_QUERY.replace(':project_id', project_id))

	data = _sq_exe(TASKGROUP_QUERY, {'project_id': project_id})
	for row in data:
		row['project_id'] = project_id
	return data

def get_activity_tasks(project_id, # type: int
					   link_type, # type: str
					   step, # type: str
					   asset_type, # type: str
					   ):
	# FixMe:
	#  Optimize this query
	#  Filter by assigned user, status etc
	#  Maybe cache results.
	querystr = [
		'SELECT Task.id,',
		'       Task.projectname,',
		'       Task.code,',
		'       Task.step,',
		'       Task.status,',
		'       Task.link_type,',
		'       Task.taskgroup_id',
		]
	if link_type=='Asset':
		querystr.append('       , Asset.code AS link_name')
	elif link_type=='Sequence':
		querystr.append('       , Sequence.code AS link_name')

	querystr.extend([
		'FROM Task',
		(
			'LEFT OUTER JOIN {other_table}'
			' ON {other_table}.id = Task.{other_id}'
			).format(other_table = link_type,
					 other_id = link_type.lower() + '_id'),

		'WHERE Task.retired = false',
		'    AND Task.project_id = :project_id',
		'    AND Task.link_type = :link_type',
		'    AND Task.status != "omt"',
		'    AND Task.step = :step'
	])

	assert qclock_config.REPLACE_UNKNOWN_ASSET_TYPE
	if str(asset_type).lower()=='prop':
		# Painful hack that has cost so much pain: All other asset types
		# (vehicles, setdress, etc) count as props
		querystr.append("    AND `Asset`.type NOT IN ('char', 'set')")
	elif asset_type:
		querystr.append("    AND `Asset`.type = :asset_type")

	querystr.append("ORDER BY Task.code")
	querystr = '\n'.join(querystr)
	tasks = _sq_exe(querystr,
					params = {
						'project_id': project_id,
						'link_type': link_type,
						'step': step,
						'asset_type': asset_type
					})
	return tasks