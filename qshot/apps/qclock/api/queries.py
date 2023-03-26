import time
from qshot import loggers
from qshot.sql.helpers import _sq_exe

LOG = loggers.getLogger(__name__)


try:
	from .. import config as qclock_config
	from ..datatypes import ActivityPanelProject, ActivityPanelTask, ActivityPanelTaskGroup
except:
	from qshot.apps.qclock.datatypes import ActivityPanelProject, ActivityPanelTask, ActivityPanelTaskGroup

_TEST_NEW_QUERY = False
def get_activity_tasks(project_id, # type: int
					   link_type, # type: str
					   step, # type: str
					   asset_type, # type: str
					   ):
	# ToDo:
	#  Optimize this query
	#  Filter by assigned user, status etc
	#  Maybe cache results.
	tm  = time.time()

	if _TEST_NEW_QUERY:
		from qshot.sql.model import Task, Asset
		query = Task.query(joined_load = [link_type.lower()])\
					.filter(Task.project_id == project_id,
							Task.link_type == link_type,
							Task.status != 'omt',
							Task.step == step)\
					.order_by(Task.code)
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
		if _TEST_NEW_QUERY:
			query = query.join(Task.asset)\
				         .filter(Asset.type.notin_(('char', 'set')))
	elif asset_type:
		querystr.append("    AND `Asset`.type = :asset_type")
		query = query.join(Task.asset)\
			         .filter(Asset.type==asset_type)

	querystr.append("ORDER BY Task.code")
	querystr = '\n'.join(querystr)
	tasks = _sq_exe(querystr,
					params = {
						'project_id': project_id,
						'link_type': link_type,
						'step': step,
						'asset_type': asset_type
					})
	if _TEST_NEW_QUERY:
		tasks_old = query.all()
		assert len(tasks) == len(tasks_old)
	return tasks