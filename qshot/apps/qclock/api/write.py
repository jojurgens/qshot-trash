# -*- coding: utf-8-*-
import os
import datetime as dt
import pprint
import qshot
from qshot.lib import qdebug
from qshot.api import resolve
from qshot import loggers
from qshot.sql.model import Task, TaskGroup, User
from qshot.api import taskwork as api_taskwork
if qshot.api.USE_API2:
	from qshot.api2.rest import util as rest_util
else:
	from qshot.api.rest import util as rest_util
from qshot.sql.helpers import replace_sessions

if qshot.TYPE_CHECKING:
	from qshot.sql.model import Project, User, TaskGroup
	from qshot.api.typehint_helpers import ResolvableProject, ResolvableUser, ResolvableEntity
LOG = loggers.getLogger(__name__)


def find_or_create_taskwork(
	    user,  # type: ResolvableUser
	    task = None,  # type: ResolvableTask | None
	    taskgroup = None,  # type: ResolvableEntity | None
	    date = None, # type: dt.date
	    return_type = 'dict',
	    **kwargs
	):
	args = qdebug.locals_to_dict(locals())
	LOG.nag(
		u'Creating taskwork, ho hey, for {user} on {taskgroup}/{task}'.format(**locals())
	)
	if any([x is None for x in (user, task, taskgroup, date)]):
		raise TypeError('Required argument is None')

	result = api_taskwork.find_or_create(**args)
	return rest_util.cleanup_entities([result])[0]

def _log_save_taskworks(what, user, value, task, date, taskgroup):
	if 1:
		LOG.debug('[tw save] START')
		msg = (
			u"[tw save] save_taskworks(what='{what}', user={usr},"
			u" value='{value}', task={task}, date={date}, taskgroup={taskgroup})".format(
				usr={'id': user['id'], 'login': user['login']} if user else None,
				tsk={'id': task['id'], 'login': task['code']} if task else None,
				**locals()
			)
		)
		LOG.info(msg)

		msg2 = '\n'.join((
			u"save_taskworks(",
			u"    what = '{what}',",
			u"    user = {usr},",
			u"    value = {val},",
			u"    task = {task},",
			u"    date = '{date}',",
			u"    taskgroup={taskgroup})"
		))
		print(msg2.format(
			val = value if what=='hours' else "'%s'" % value,
			usr={'id': user['id'], 'login': user['login']} if user else None,
			tsk={'id': task['id'], 'login': task['code']} if task else None,
			**locals()
		))
##	except:
##		qshot.report_exception()
##		print(pprint.pformat(locals()))

def save_taskworks(
	    what, # type: str
	    user, # type: dict
	    value, # type: float | str
	    task, # type: dict
	    date, # type: dt.date
	    taskgroup, # type: dict | int
	    callback=None
	):
	# FixMe: Maybe move this back into app, but we're also calling this function from QApi
	_log_save_taskworks(what, user, value, task, date, taskgroup)
	replace_sessions('save_taskworks')

	if os.getenv('QSHOT_SQLITE') and isinstance(date, str):
		date = dt.datetime.strptime(date, '%Y-%m-%d').date()

	# Fetch existing TaskWOrk for given activity/user/date if one exists - or create it
	work = api_taskwork.find_or_create(
		user = user,
		task = task,
		taskgroup = taskgroup,
		date = date,
		add_to_session = True,
		return_type = 'declarative',
		commit = True
		) # type: qshot.sql.model.TaskWork

	if what=='hours':
		LOG.notice('[tw save] Set hours=%s on %s' % (value, work))
		api_taskwork.update_taskwork(work, hours=value, callback=callback)
	else:
		LOG.notice('[tw save] Set comment on %s' % work)
		api_taskwork.update_taskwork(work, hours=value, callback=callback)
	work.commit()

	has_id = work.id is not None
	if not has_id:
		LOG.debug('[tw save] Added and committed new TaskWork %s' % work.id)
	else:
		LOG.debug('[tw save] Updated TaskWork %s' % work.id)

	data = rest_util.cleanup_entities([work])[0]
	data.update({
	    'id':        work.id, # backwards compatibility hack
	    'taskwork':  qshot._entity_hash(work),
	    'task':      qshot._entity_hash(work.task),
	    'taskgroup': qshot._entity_hash(work.taskgroup),
	    'project':   qshot._entity_hash(work.project),
	    'user':      qshot._entity_hash(work.user)
	})
	LOG.debug('[tw save] END')
	return data