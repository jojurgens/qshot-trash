import sys
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
import time
from qshot.sql import events
from qshot.sql.helpers import replace_sessions, _sq_exe
events.NO_EVENTS2 = True
from qshot.api import find, execute_query

ENTITY_TYPES = ('Asset', 'Sequence', 'Shot', 'Version', 'Note', 'Task', 'TaskGroup',
                'TaskWork', 'ProjectFile', 'PublishEvent')
QUERYSTR = """
SELECT Project.code, Project.id, COUNT(balls.id) AS count
    FROM Project
    INNER JOIN %s AS balls ON balls.project_id=Project.id
    WHERE balls.retired=0
      AND Project.retired=0
    GROUP BY Project.id
"""

#def set_entity_count(entity_types: List[str] = ENTITY_TYPES, project_ids: List[int] = None) -> None:
def set_entity_count(entity_types=ENTITY_TYPES, project_ids=None):
	"""
	Set the count of entities of the specified types in each project.

	Args:
	    entity_types (list of str): The types of entities to count.
	    project_ids (list of int): The IDs of the projects to update. Default is None, in which case ALL projects will be updated
	"""
	total_time = time.time()

	# Find all projects, and add cistom columns (this will include the count columns)
	projects = {p.code: p for p in find('Project', add_custom_columns=True)}

	qshot_project_ids = []
	for typ in entity_types:
		tm = time.time()

		# Create the query string based on the entity type and - optionally - project IDs
		if project_ids:
			if isinstance(project_ids, (int, tuple)):
				project_ids = [project_ids]
			querystr = QUERYSTR.replace('Project.retired=0',
                                        ('Project.retired=0\n'
                                         '      AND Project.id IN {}'
                                         .format(tuple(project_ids))
                                         .replace(',)', ')')))
		else:
			querystr = QUERYSTR
		querystr = querystr % typ

		# Execute the query and update the counts in each project
		count = execute_query(querystr)
		for entry in count:
			project = projects[entry['code']]
			project.setattr('count_%ss' % typ.lower(), entry['count'])
			if entry['count'] and typ not in ('ProjectFile', 'PublishEvent'):
				qshot_project_ids.append(int(entry['id']))
		project.commit()
		print('Updated {typ} in {duration:.1f} seconds ({num} projects)'
			  .format(typ=typ, duration=time.time()-tm, num=len(count)))

	# Set Project.qshot to 1 for projects that have at least one entity of the specified types
	if qshot_project_ids:
		qshot_project_ids = sorted(set(qshot_project_ids))
		qshot_project_ids_str = str(tuple(qshot_project_ids)).replace(',)', ')')
	_sq_exe('UPDATE Project SET qshot=0')
	_sq_exe('UPDATE Project SET qshot=1 WHERE id IN %s' % qshot_project_ids_str)

	print('Updated %i projects in %i seconds' % (len(qshot_project_ids), time.time()-total_time))


def set_taskgroup_count(entity_types=ENTITY_TYPES, project_ids=None):
	"""
	Set ``taskgroup_count`` on ``TaskGroupDefault``.
	"""
	countquery = """SELECT /* hello: 2ee21 */
	tgdef.version AS code,
	tgdef.id as id,
	tgdef.code as code,
	count(tg.id) as count
FROM
	taskgroup AS tg
	left outer JOIN taskgroupdefault AS tgdef ON  tg.taskgroupdefault_id = tgdef.id
group by tgdef.id"""
	count = execute_query(countquery)

	execute_query('UPDATE TaskGroupDefault SET taskgroup_count=0')
	for c in count:
		if c['id']:
			update_stmnt = ('UPDATE TaskGroupDefault SET taskgroup_count=%i WHERE id=%i'
							% (c['count'], c['id']))
			execute_query(update_stmnt)

def set_taskwork_count(entity_types=ENTITY_TYPES, project_ids=None):
	"""
	Set ``taskwork_count`` on ``TaskGroup``.
	"""
	tm = time.time()

	countquery = (
		'SELECT taskgroup_id, count(*) AS count, sum(hours) as total'
		' FROM TaskWork'
		' WHERE retired=0 AND taskgroup_id IS NOT NULL'
		' GROUP BY taskgroup_id'
	)
	count = execute_query(countquery)
	print('Fetched {} taskgroups in {:.1f} seconds'.format(len(count), time.time()-tm))

	tm = time.time()
	execute_query('UPDATE TaskGroup SET taskwork_count=0, taskwork_total=0')
	print('Reset taskgroups in {:.1f} seconds'.format(time.time()-tm))

	tm = time.time()
	for c in count:
		c['total'] = c['total'] or 0
		c['count'] = c['count'] or 0
		update_stmnt = (
			'UPDATE TaskGroup'
			' SET taskwork_count={count}, taskwork_total={total:.3f}'
			' WHERE id={taskgroup_id}'
		).format(**c)
		execute_query(update_stmnt)

	print('Updated {} taskgroups in {:.1f} seconds'
		  .format(len(count), time.time()-tm))



if __name__=='__main__':
	while 1:
		replace_sessions()
		try:
			set_taskwork_count()
			set_taskgroup_count()
			set_entity_count()
		except:
			print('FUCKFAIL')
			time.sleep(30)
			set_taskwork_count()
			set_taskgroup_count()
			set_entity_count()
		time.sleep(600)