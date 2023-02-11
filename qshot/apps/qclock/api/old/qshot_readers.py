from __future__ import division
import qshot
from qshot import api

from qshot import loggers
LOG = loggers.getLogger(__name__)


def recent_tasks(user_id, query_name=''): # still in use, 2023
	from . import qore_readers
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
	return active_recent

def user_tasks(user_id, query_name=''):
	from . import qore_readers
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
	return active_recent