# -*- coding: utf-8-*-
# pyright: reportRedeclaration=false
# pyright: reportOptionalMemberAccess=false
# pyright: reportAttributeAccessIssue=false

from datetime import date

if __name__=='__main__':
	import sys
	from qshot.sql.model import TaskGroup
	taskgroups = TaskGroup.find(joined_load=['taskgroupdefault'])
	foo = ('*******************************', '', None)
	for tg in taskgroups:
		tdef = tg.taskgroupdefault
		if not tg._nfi_category:
			print()

		if tg._nfi_category not in foo and tg._nfi_category != tdef.category:
			print("mismatch category: %s: '%s' > '%s'" % (tg.code, tg._nfi_category, tdef.category))
		if tg._nfi_name not in foo and tg._nfi_name != tdef.code:
			print("mismatch code: %s: '%s' > '%s'" % (tg.code, tg._nfi_name, tdef.code))
		if tg._nfi_number != tdef.number:
			print('mismatch number:', tg.code, tg._nfi_number, tdef.number)
		if '*' in tg.code:
			if tg.code.replace('*', '') != tdef.code:
				tg
		taskgroups
	taskgroups
	sys.exit(0)

import datetime as dt
import pprint
import qshot
from qshot import loggers
from qshot.lib import qdebug
from qshot.sql.helpers import replace_sessions
from qshot.sql.model import Task, TaskGroup, User
from . import _base

from .find import _gui_find_one
from . import taskgroup_debug
from ._base import resolve

if qshot.TYPE_CHECKING:
	import qshot._typing as tp
	#from qshot._typing import TaskGroupDefault


LOG = loggers.getLogger(__name__)

def create(
        taskgroupdefault_id,  # type: int
        project_id,  # type: int
        category = '',
        label = '',
        qshot_type = '',
        asset_type = '',
        step = '',
        start_date = None,  # type: Optional[date]
        end_date = None,  # type: Optional[date]
        ended = False,
        billable = True,
        add_to_session = True,
        commit = True,
        return_type = 'entity',
		secret = ''
    ):
	if 0:
		# Main functions that call this:
		from qshot.apps.qclock.gui.create_activity_panel.create_activity_panel import CreateActivityApp
		CreateActivityApp.create_taskgroup
		# Actually, I think that's pretty much it...
	if not secret:
		qshot.RAISE_HELL('Use _create_taskgroup')

	tdef = _base.resolve('TaskGroupDefault', taskgroupdefault_id, precommit=False)
	project = _base.resolve('Project', project_id, precommit=False)

	if all([x in list('01234567890 ') for x in category[:3]]):
		# hack: Category names MAY have the NFI number in front of them, which we don't need
		category = category[3:]

	# Some values are inherited by default from TaskGroupDefault and will
	# remain empty if they're the same as the original.
	# FixMe:
	#   * Possibly do the same for qshot type, asset type, step, etc?
	#   * Set these values BACK to empty if they're changed to something that
	#     matches the original TaskGroupDefault value
	if category.lower() == tdef.category_label.lower():
		# Don't set category if it's the same as the NFI default
		category = ''
	if label.lower() == tdef.label.lower():
		# Don't set label if it's the same as the NFI default
		label = ''

	# Set the taskGroup code. This formatting needs to be improved - it was
	# just chosen randomly while porting everything from Qore
	formatting_values = {
        'pname':  project.code,
        'catnum': tdef.category.split(' ')[0],
        'cat':    (category or tdef.category_label).capitalize(),
        'label':  (label or tdef.label).capitalize(),
        'number': tdef.number,
    }
	code = u'{catnum}: {cat} / {label} ({number}))'.format(**formatting_values)
	"""
	#code ='{catnum} {cat} / {label} ({number}))'.format(**formatting_values)
	#taskgroup_name = (
	#    '%s %s / %s (%s)'
	#    % ((tw['tdef.category'] or '').split(' ')[0],
	#       (tw['taskgroup.category'] or '?'),
	#       (tw['taskgroup.label'] or '?'),
	#       (tw['tdef.number'] or '?')))

	# FIX THIS:
	# Check if a taskgroup with this name already exists
	# Find the taskgroup with the given code.
	#taskgroup = _gui_find_one('TaskGroup',
	#                          [['code', 'is', code],
	#                           ['project_id', 'is', project.id]])
	"""

	taskgroup  =  TaskGroup(
        code = code,
        category = category,
        label = label,
        _nfi_name = tdef.code,
        _nfi_category = tdef.category,
        _nfi_number = tdef.number,
        qshot_type = qshot_type,
        asset_type = asset_type,
        step = step,
        start_date = start_date,
        end_date = end_date,
        ended = ended,
        billable = billable,
        taskgroupdefault = tdef,
        project = project
    )
	new = True

	if add_to_session or commit:
		taskgroup.add_to_session(commit)

	# We have multiple return types, this will be lifted to a utility function
	if return_type == 'declarative':
		return taskgroup
	elif return_type == 'entity':
		if not commit:
			raise Exception('Cannot return entity when `commit` is False')
		return _gui_find_one('TaskGroup', id=taskgroup.id, map_entity=True)#, new

	qshot.RAISE_HELL('other return_type')

	if return_type == 'entity/new':
		return _gui_find_one('TaskGroup', id=taskgroup.id, map_entity=True), new
	elif return_type == 'dict/new':
		return _gui_find_one('TaskGroup', id=taskgroup.id, map_entity=False), new
	elif return_type == 'dict':
		return _gui_find_one('TaskGroup', id=taskgroup.id, map_entity=False)
	else:
		raise qshot.exc.ArgumentError("Unknown return type '%s'" % return_type)

_create_taskgroup = lambda *x, **xx: create(secret='slkjdsjds', *x, **xx) # type: ignore

def merge_default_taskgroups(merge_from, merge_to, commit=True):
	merge_from = _base.resolve_entities('TaskGroupDefault', merge_from) # type: list[tp.TaskGroupDefault]
	merge_to   = _base.resolve_one('TaskGroupDefault', merge_to)   # type: tp.TaskGroupDefault
	move_taskgroups = [] # type: list[TaskGroup]
	for tgdef in merge_from:
		move_taskgroups.extend(tgdef.taskgroups)

	for tg in move_taskgroups:
		tg.taskgroupdefault = merge_to
		tg.code          = tg.code.replace(    tgdef.code,     merge_to.code)
		tg.category      = tg.category.replace(tgdef.category, merge_to.category)
		tg.label         = tg.label.replace(   tgdef.label,    merge_to.label)
		tg._nfi_name     = tg._nfi_name     = merge_to.code
		tg._nfi_category = tg._nfi_category = merge_to.category
		tg._nfi_number   = tg._nfi_number   = merge_to.number
		tg.commit()

	for tgdef in merge_from:
		tgdef.taskgroup_count = 0
	merge_to.taskgroup_count = len(merge_to.taskgroups)
	merge_to.commit()


def create_studio_task(
	    user, # type: ResolvableUser
	    taskgroup, # type: ResolvableEntity
	    project, # type: ResolvableProject # rendundant!
	    error_callback = None, # type: Callable
		return_type = 'simpledict'
	):
	"""
	Creates either studio or project tasks - meaning tasks that
	aren't linked to any production entities (Asset, Sequence, Shot).

	Does an insane amount of error checking due to ONE ugly gui bug that has
	been resolved. Most of the error checking will be simplified or removed.
	"""

	project = resolve('Project', project, precommit=False) # type: Project
	user = resolve('User', user, precommit=False) # type: User
	taskgroup = resolve('TaskGroup', taskgroup, precommit=False) # type: TaskGroup

	# ..................................................................................
	# Logging
	_initial_args = qdebug.locals_to_dict(locals(), 'error_callback')
	_function_call_text = (
	    '# %s - qshot.api.taskgroup.create_studio_task(**{\n %s\n})'
	    % (dt.datetime.now(), pprint.pformat(_initial_args, indent=4)[1:-1])
	)
	print(_function_call_text)
	LOG.debug('/START create studio tasks')
	try:
		LOG.info(
		    u'create_studio_task(user={user}, taskgroup={taskgroup}, project={project},'
		    .format(**locals())
		)
	except UnicodeDecodeError: # øl bæsj ål
		qshot.report_exception()

	_debug_data = {
	    'initial_args': _initial_args,
	    'command':     _function_call_text,
	    'user':        qshot._entity_hash(user),
	    'taskgroup':   qshot._entity_hash(taskgroup),
	}
	del _initial_args, _function_call_text
	# ..................................................................................


	# Find task for current user that are linked to given TaskGroup.
	# There should only be ONE task for each user/taskgroup combination
	#
	#    SELECT Task.id, Task.code, Task.projectname FROM Task
	#        INNER JOIN x_Task_User AS x_Task_User_1 ON Task.id = x_Task_User_1.Task_id
	#        INNER JOIN User ON User.id = x_Task_User_1.User_id
	#        INNER JOIN TaskGroup ON Task.taskgroup_id = TaskGroup.id
	#        INNER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
	#    WHERE Task.retired = false
	#        AND User.id = 43
	#        AND TaskGroup.id = 1253

	task_query = (
	    Task.query(
	        Task.id
	        ).join(
	            Task.users, Task.taskgroup, TaskGroup.taskgroupdefault
	            ).filter(
	                User.id==user.id,
	                TaskGroup.id==taskgroup.id
	            )
	)
	tasks = task_query.all()
	_taskrecords = Task.find(Task.id.in_([t.id for t in tasks]))
	_debug_data['tasks'] = qshot._entity_hash(_taskrecords, update_entity=False)

	if tasks:
		if len(tasks) > 1:
			# Deal with evil bugs
			main_task = taskgroup_debug._handle_dupe_task_errors(
			    tasks, error_callback, _debug_data
			)
			taskdata = {
			    'entity_type': 'Task',
			    'id': main_task.id,
			    'code': main_task.code,
			    'projectname': main_task.project.code,
			    'new': False
			}
		else:
			taskdata = {
			    'entity_type': 'Task',
			    'id': tasks[0][0],
			    'code': tasks[0][1],
			    'projectname': tasks[0][2],
			    'new': False
			}
		try:
			LOG.debug('Found existing task: %s ' % taskdata)
		except UnicodeDecodeError: # æøå
			LOG.debug('Found existing task  %s' % taskdata['id'])

	else:
		args = {
			'code': '{category} - {label}'.format(
				category = taskgroup.category or taskgroup.taskgroupdefault.category,
				label = taskgroup.label or taskgroup.taskgroupdefault.label
			),
			'taskgroup': taskgroup,
			'users': [user],
			'usernames': user.shortname,
			'project': project,
			'link_type': 'Qore',
			#'status' : 'fin' if taskgroup_ended else 'ip'
		}
		try:
			LOG.info(
			    u"Creating new task: '{code}' for {usernames} on project '{project[code]}'"
			    .format(**args)
			)
		except UnicodeDecodeError: # æøå
			LOG.info('Creating new task')

		task = Task(**args)
		task.add_to_session()
		task.commit()
		LOG.info('Created task %i' % task.id)

		if return_type=='simpledict':
			taskdata = qshot._entity_hash(task)
		else:
			taskdata = task

		if not qshot.DEBUGMODE:
			taskdata['new'] = True # do we need this?

	LOG.debug('/END create studio tasks')
	return taskdata
