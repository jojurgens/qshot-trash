"""
Most of the queries made by the QClock gui and TaskWork and Work pages.
Queries to Qore/Filemaker can be found in apps/fmsync/filemaker.py, and sync_hours.py
"""
from __future__ import division
import qshot
from qshot import api
from qshot.apps.qclock_old import qore_readers

from qshot import loggers
LOG = loggers.getLogger(__name__)

def taskwork_steps(entity_type, project, asset_type, query_name=''):
	qshot.RAISE_HELL('old qclock poop')
	LOG.debug('taskwork_steps %s %s %s'
			  % (entity_type, project['code'], asset_type))
	if qshot._RUNNING_QCLOCK and not query_name:
		qshot.RAISE_HELL('query name')
	activities = qore_readers.get_activities(project['fm'],
											 entity_type=entity_type,
											 asset_type=asset_type,
											 sort_steps=True,
											 ended=False)
	# [(ac['Name'],ac['label']) for ac in activities]
	steps = []
	stepnames = []
	for ac in activities:
		if ac['qs_step'] not in stepnames:
			steps.append(ac['step_obj'])
			stepnames.append(ac['qs_step'])
	return steps

def recent_tasks(user_id, query_name=''): # still in use, 2023
	LOG.debug('Get recent tasks for user %i (%s)'
			  % (user_id, query_name))
	if qshot._RUNNING_QCLOCK and not query_name:
		qshot.RAISE_HELL('query name')
	from qshot.sql.model import TaskWork
	recent = api._gui_find('TaskWork', user_id=user_id,
						   qq_group_by=[TaskWork.task_id])

	# Remove tasks whose corresponding Qore activity has ended
	# This needs to be lifted up, but it's a bit of pain since we're
	# dealing with two different databases
	activities = []
	for ac in qore_readers.get_activities(qshot_activities=True): # fixme: cache this
		if not ac['ended_task']:
			activity_key = (ac['project_id'], ac['qs_step'])
			activities.append(activity_key)

	active_recent = []
	closed = [] # debug
	for tw in recent:
		activity_key = (tw['project']['fm'], tw['step'])
		if activity_key in activities:
			active_recent.append(tw)
		else:
			closed.append(tw)
	return sorted(active_recent, key = lambda t: t['code'])

def user_tasks(user_id, query_name=''):
	qshot.RAISE_HELL('old qclock poop')
	LOG.debug('Get user tasks for user %i (%s)'
			  % (user_id, query_name))
	if qshot._RUNNING_QCLOCK and not query_name:
		qshot.RAISE_HELL('query name')
	querystr = """
SELECT tsk.code, tsk.id, tsk.usernames, tsk.projectname, prj.fm AS project_fm_id,
       tsk.status, tsk.step, usr.shortname, tsk.project_id
FROM   task AS tsk
       JOIN `x_task_user` X
         ON tsk.id = x.task_id
       JOIN `user` AS usr
         ON x.user_id = usr.id
       JOIN Project AS prj
         ON prj.id = tsk.project_id
WHERE  usr.id = %i
       AND tsk.status NOT IN ( 'wtg', 'apr', 'fin', 'omt' )
	   AND tsk.shot_id IS NULL
       AND tsk.retired = 0
       AND prj.status = 'Active'""".strip() % user_id
	tasks = api.execute_query(querystr)

	if not tasks:
		return []

	# Remove tasks whose corresponding Qore activity has ended, or that
	# have no corresponding activity
	# This needs to be lifted up, but it's a bit of pain since we're
	# dealing with two different databases
	valid_activities = []
	activities = qore_readers.get_activities(qshot_activities=True)
	activities2_fuckthis = {}
	for ac in activities: # fixme: cache this
		if not ac['ended_task']:
			activity_key = (str(ac['project_id']), ac['qs_step'])
			valid_activities.append(activity_key)
			activities2_fuckthis[activity_key] = ac

	active_recent = []
	for t in tasks:
		activity_key = (str(t['project_fm_id']), t['step'])
		if activity_key in valid_activities:
			active_recent.append(t)
	return sorted(active_recent, key = lambda t: t['code'])

def get_fmhours_normalized(filters, query_name=''):
	qshot.RAISE_HELL('old qclock poop')
	if qshot._RUNNING_QCLOCK and not query_name:
		qshot.RAISE_HELL('query name')

	LOG.debug('Filemaker loading hack')
	for clause in filters.get('conditions', {}).get('conditions', []):
		filtrs = clause['conditions']
		for entry in filtrs:
			if isinstance(entry, (tuple, list)):
				if entry[0]=='fm_activity_label':
					entry[0] = 'activity_label'
				if entry[0]=='fm_activity_ended':
					entry[0] = 'activity_label'
				elif entry[0]=='fm_project_name':
					entry[0] = 'project_name'
				elif entry[0]=='fm_username':
					# Whatever.. deal with this later, man
					stupidquery = ("SELECT fm FROM User"
						           " WHERE fm_nickname IN ('%s')"
						           % "', '".join([x for x in entry[2]]))
					fm_id_hack = api.execute_query(stupidquery)
					if fm_id_hack:
						entry[0] = 'sheet_employee_id'
						entry[2] = [x['fm'] for x in fm_id_hack]

	args = {
	    'filters': filters.get('conditions'),
	    'use_test_db': filters.get('use_test_db'),
	    'filter_days': filters.get('filter_days'),
		'add_missing_days': filters.get('add_missing_days'),
	    'qshot_activities': filters.get('qshot_activities'),
		'query_name': query_name
	}
	hours = qore_readers.normalize_hours(**args)
	for hr in hours:
		hr['id'] = hr['fm'] + (hr['day'] // 100)
		#hr['id'] = (hr['fm'] * 100000) + hr['day']

	if qshot._STOPWATCH_DB:
		add_stopwatch_offset(hours)
	return hours

if qshot._STOPWATCH_DB:
	def add_stopwatch_offset(hours):
		stw = m.StopWatch
		watches = m.StopWatch.find(stw.user_id==15,
		                           stw.day=='{year}-{month:2}-18',
		                           stw.started != None,
		                           #stw.stopped==None
		                           )
		# Match any watch entries to passed hours entries
		if len(watches)>1:
			qshot.RAISE_HELL('Too many watches')
		if watches:
			fm_hours = [h for h in hours if h['fm']==watches[0].fm_hours_id]
			fm_hour_value = fm_hours[0]['hours']
			fm_hours[0]['stopwatch'] = watches[0]
