import os, time
if __name__=='__main__':
	from qshot.apps.qclock.api.queries import get_taskworks
	tw = get_taskworks(start_date='2023-03-03', end_date='2023-03-03', user_id=945)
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

TASKGROUP_QUERY  = Path(Path(__file__).parent, 'taskgroup_query1.sql').read().strip()
TASKGROUP_QUERY2 = Path(Path(__file__).parent, 'taskgroup_query2.sql').read().strip()

if qshot.database_config().sqlite:
	TASKGROUP_QUERY = TASKGROUP_QUERY.replace('IF', 'IIF')

from qshot.sql import session
from sqlalchemy.sql import text



def get_activity_taskgroups(project_id):
	if qshot.database_config().sqlite:
		# Raise if sqlite version is < 3.32.0
		_sqlite_check()

	if qclock_config.PRINT_SQL_QUERIES:
		print(TASKGROUP_QUERY.replace(':project_id', project_id))

	data = _sq_exe(TASKGROUP_QUERY, {'project_id': project_id})
	for row in data:
		row['project_id'] = project_id
		try:
			row['category_number'] = int(row['tgdef_category'].split(' ')[0])
		except:
			row['category_number'] = -1

	return data

def get_taskgroups_with_filters(filters, api2=False):
	"""
	Get list of taskgroups for display in Qshot gui. This is a duplicate of
	``get_taskgroups()`` with added ability to use qshot.api filters.
	"""
	from qshot.api import find
	query = find(
		'TaskGroup', filters, query_name='get_taskgroups_with_filters', api2=1
	)
	where = query._queryset.format_query().split('WHERE ')[1]
	where = where.replace('`TaskGroup`', 'tg')
	combined_query = TASKGROUP_QUERY2 + ' WHERE ' + where

	if os.getenv('QSHOT_SQLITE'):
		# Need to use Python 3.11 here for IF statement to work
		combined_query = combined_query.replace(
			'IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "category",',
			'tgdef.category_label as category,'
		).replace(
			'IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "label",',
			'tgdef.label AS "label",'
		)
	data = _sq_exe(combined_query)

	for x in data:
		x['entity_type'] = 'TaskGroup'
		x['project'] = {
			'entity_type': 'Project',
			'name': x['project_name'],
			'code': x['project_code'],
			'id': x['project_id'],
		}
		if '*' in x['code']:
			x['code'] = ''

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
		'       Task.project_id,',
		'       Task.code,',
		'       Task.step,',
		'       Task.status,',
		'       Task.link_type,',
		'       Task.taskgroup_id,',
		]
	if link_type=='Asset':
		querystr.append('       Asset.code AS link_name')
	elif link_type=='Sequence':
		querystr.append('       Sequence.code AS link_name')
	else:
		querystr[-1] = querystr[-1][:-1]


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
	if link_type=='Asset':
		if str(asset_type).lower()=='prop':
			# Painful hack that has cost a lot of pain: All asset types other than
			# char, prop, set (like vehicles, setdress, etc) count as props
			querystr.append("    AND `Asset`.type NOT IN ('char', 'set')")
		elif asset_type:
			querystr.append("    AND `Asset`.type = :asset_type")

	querystr.append("ORDER BY Task.code")
	querystr = '\n'.join(querystr)
	tasks = _sq_exe(
		querystr,
		params={
			'project_id': project_id,
			'link_type': link_type,
			'step': step,
			'asset_type': asset_type,
		},
	)
	return tasks
