import time
if __name__=='__main__':
	from qshot.apps.qclock.api.queries import fetch_raw_taskworks
	tw = fetch_raw_taskworks(start_date='2023-03-03', end_date='2023-03-03', user_id=945)
	sys.exit(0)

import qshot
from qshot import Path
from qshot.qsix import map2
from qshot import loggers
from qshot.sql.helpers import _sq_exe
from qshot.thumbnail import extract_thumbnail
from ... import config as qclock_config
from ...api import _sqlite_check

LOG = loggers.getLogger(__name__)

TASKWORK_QUERY = Path(Path(__file__).parent, 'taskwork_query.sql').read().strip()

def _megaquery_sqla_test():
	from sqlalchemy import func
	from qshot.sql.model import (Project, User, TaskGroupDefault, TaskGroup, TaskWork,
								 Task, Asset, Sequence)

	def get_columns(table, columnnames, label=False):
		columns = []
		for col in columnnames:
			attribute = getattr(table, col)
			if label:
				attribute = attribute.label(table.__tablename__.lower() + '.category')
			columns.append(attribute)
		return columns

	columns = [
		func.if_(func.length(TaskGroup.c.category) > 0,
				 TaskGroup.c.category,
				 TaskGroup.c.category_label
				 ).label('taskgroup.category'),
		func.if_(func.length(TaskGroup.c.label) > 0,
				 TaskGroup.c.label,
				 TaskGroup.c.label
				 ).label('taskgroup.label'),
		TaskGroupDefault.number.label('taskgroup.number')
	]
	columns.extend(
		get_columns(TaskGroup, ('number', 'id', 'start_date', 'end_date', 'ended'), False) + \
		get_columns(TaskWork, ('created_by_str', 'taskgroup_id', 'id', 'code',
							   'name', 'date', 'username', 'step', 'hours',
							   'comment', '_metadata'), False) + \
		get_columns(Project, ('id', 'code', 'name', 'tb', 'fm',
							  'start_date', 'due_date'), True) + \
		get_columns(Project, ('id', '_thumbnail', 'code', 'step', 'retired',
							  'status', 'bid_days', 'days_adjust', 'worked',
							  'remaining', 'link_type'), True) + \
		get_columns(User, ('id', 'tb', 'shortname'), True) + \
		get_columns(Sequence, ('id', 'code'), True) + \
		get_columns(Asset, ('id', 'code'), True)
	)


	# Build the query
	query = (
		TaskWork.query(*columns) \
		.outerjoin(Project, TaskWork.project_id == Project.id)
		.outerjoin(User, TaskWork.user_id == User.id)
		.outerjoin(Task, TaskWork.task_id == Task.id)
		.outerjoin(Sequence, Task.sequence_id == Sequence.id)
		.outerjoin(Asset, Task.asset_id == Asset.id)
		.outerjoin(TaskGroup, TaskWork.taskgroup_id == TaskGroup.id)
		.outerjoin(TaskGroupDefault, TaskGroup.taskgroupdefault_id == TaskGroupDefault.id)
		.filter(TaskWork.retired == False,
				Task.retired == False,
				TaskWork.date >= start_date,
				TaskWork.date <= end_date,
				User.id == user_id)
		.group_by(TaskWork.id)
		.order_by(TaskWork.code.desc())
	)


if qshot.database_config().sqlite:
	TASKWORK_QUERY  = TASKWORK_QUERY.replace('IF', 'IIF')

from qshot.sql import session
from sqlalchemy.sql import text

def fetch_raw_taskworks(start_date = None, # type: dt.date | dt.datetime | str | None
						end_date = None,   # type: dt.date | dt.datetime | str | None
						user_id = None,    # type: int | None
						engine=None,       # type: sqlalchemy.engine.base.Engine | None
						connection=None,   # type: sqlalchemy.engine.base.Connection | None # type: ignore
						close=True,        # Close the database connection after the query is executed
						exclude_ammefri = False,
						qshot_filters   = None,
						return_query = False

				  ):
	LOG.debug("fetch_raw_taskworks(start_date='{start_date}', end_date='{end_date}',"
			 " user_id={user_id})".format(**locals().copy()))

	# FixMe: Do some cleaning so that we only return the data we may actually have
	# some use for in QClock. The queries above will be optimized so that we
	# don't fetch so much redundant data that we're just throwing away here
	if qshot.database_config().sqlite:
		# Raise if sqlite version is < 3.32.0
		_sqlite_check()

	if qshot_filters:
		# This is a bit of a mess - QClock only passes specific parameters,
		# while we need to uuse full QShot api filters for the TaskWork page.
		# Will clean this up soon(ishly)
		from qshot.api import find
		taskworkFind = find('TaskWork', qshot_filters)
		where = taskworkFind._queryset.format_query().split('WHERE ')[-1]
		querystr = (
			u'{megaquery} WHERE {qshot_clauses}'
			.format(
				megaquery = TASKWORK_QUERY.split('WHERE')[0],
				qshot_clauses = taskworkFind._queryset.format_query().split('WHERE')[-1]
			)
		)
		params = {}
	else:
		querystr = TASKWORK_QUERY
		params = {
			'start_date': start_date,
			'end_date': end_date,
			'user_id': user_id
		}
		if exclude_ammefri:
			querystr = querystr.replace(
				'AND User.id = :user_id',
				'AND User.id = :user_id AND TaskWork.project_id != 1630'
			)

	# If no connection is specified, get one from SqlAlchemy
	if connection is None:
		if engine is None:
			engine = session.get_engine()
		connection = engine.connect() # type: sqlalchemy.engine.base.Connection

	# Convert the query string to a SQLAlchemy text object
	# and execute the query with the given parameters
	resultset = connection.execute(text(querystr), params)  # type: ignore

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
				qshot.thumbnail.extract_thumbnail(row['task.thumbnail'], minimal=True)

	if return_query:
		return querystr, result
	else:
		return result # type: list[dict]
	#print('\n'.join(['%s: %s' % (x['id'], x['code']) for x in result]))
	#['%s: %s' % (x['id'], x['code']) for x in result]