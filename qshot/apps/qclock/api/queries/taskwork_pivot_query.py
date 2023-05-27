import time
if __name__=='__main__':
	from qshot.apps.qclock.api.queries.taskwork_pivot_query import get_taskworks_pivot
	tw = get_taskworks_pivot(year=2023, month=4)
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

TASKGROUP_PIVOT_QUERY = Path(Path(__file__).parent, 'taskwork_pivot_query.sql').read().strip()


if qshot.database_config().sqlite:
	TASKGROUP_PIVOT_QUERY  = TASKGROUP_PIVOT_QUERY.replace('IF', 'IIF')

from qshot.sql import session
from sqlalchemy.sql import text

def fetch_taskworks_pivot(year, month,
                          user_id = None,    # type: int | None
                          engine=None,       # type: sqlalchemy.engine.base.Engine | None
                          connection=None,   # type: sqlalchemy.engine.base.Connection | None # type: ignore
                          close=True,        # Close the database connection after the query is executed
                          exclude_ammefri = False
                          ):
	#LOG.debug("get_taskworks(start_date='{start_date}', end_date='{end_date}',"
	#		 " user_id={user_id})".format(**locals().copy()))

	# FixMe: Do some cleaning so that we only return the data we may actually have
	# some use for in QClock. The queries above will be optimized so that we
	# don't fetch so much redundant data that we're just throwing away here
	if qshot.database_config().sqlite:
		# Raise if sqlite version is < 3.32.0
		_sqlite_check()

	#querystr = TASKGROUP_PIVOT_QUERY
	#params = {
	#    'start_date': start_date,
	#    'end_date': end_date,
	#    'user_id': user_id
	#}
	#if exclude_ammefri:
	#	querystr = querystr.replace(
	#		'AND User.id = :user_id',
	#		'AND User.id = :user_id AND TaskWork.project_id != 1630'
	#	)
    #
	# If no connection is specified, get one from SqlAlchemy
	if connection is None:
		if engine is None:
			engine = session.get_engine()
		connection = engine.connect() # type: sqlalchemy.engine.base.Connection

	# Convert the query string to a SQLAlchemy text object
	# and execute the query with the given parameters
	querystr = text(TASKGROUP_PIVOT_QUERY.format(year=year, month='%02d' % month))
	resultset = connection.execute(querystr)#, params)  # type: ignore

	# Fetch the results and convert them to a dictionary format
	result = resultset.fetchall()
	result = map2(dict, result)

	# Close the database connection if requested
	if close:
		connection.close()

	for row in result:
		row['entity_type'] = 'TaskWorkPivot'
	#	# Extract thumbnail information from the task data
	#	if row['task.thumbnail']:
	#		row['task.thumbnail'] = \
	#			qshot.thumbnail.extract_thumbnail(row['task.thumbnail'], minimal=True)
    #
	return result # type: list[dict]
