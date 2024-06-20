# Mostly duplicate of qclock.app, but trying out a few things here. Will merge when done

from  __future__ import absolute_import
import time
import datetime as dt

import qshot
from qshot import loggers
from qshot.core import app_2022

try:
	from ... import config
	from ...config import constants as const
	from ... import api
	from ...config import columnkeys as _
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock import config
	from qshot.apps.qclock.config import constants as const
	from qshot.apps.qclock import api
	from qshot.apps.qclock.config import columnkeys as _


if qshot.TYPE_CHECKING:
    import qshot.api
    from ...datatypes import ActivityPanelTaskGroup, ActivityPanelProject, ActivityPanelTask


_LOGNAME = __name__.replace('activity_panel.activity_panel', 'activity_panel')

class InconsistentData(Exception):
	pass
def _handle_error(message, local_values):
	try:
		raise qshot.exc.HandledError(message)
	except:
		qshot.report_exception()
		qshot.RAISE_HELL(message)



class ActivityApp(app_2022.CoreApp):
	_name = 'ActivityApp'
	_version = 0.1
	_minor_version = 'a'
	_log = loggers.getLogger(_LOGNAME + '.ActivityApp')

	def __init__(
	        self,
	        attach_errorlogger = False,
	        report_exceptions = 'dev' not in __file__.lower(),
	        parent_app = None, # type: qshot.app_core.App | None
	        running_gui = False,
	        **swallow
	    ):
		super(ActivityApp, self).__init__(
            attach_errorlogger = attach_errorlogger,
            report_exceptions = report_exceptions,
            parent_app = parent_app,
            running_gui = running_gui
        )
		self._createActivitiesDialog = None

	def set_context(self, context=None):
		# type: (Context | None) -> Context
		if context:
			self.context = context
		else:
			tm = time.time()
			projects = api.taskgroups.get_projects()
			self.context = Context(projects, [], None) # type: Context
			self._log.info(
			    u'[tg app] Set Context `{}` in {:.1f} seconds'
			    .format(self.context, time.time()-tm)
			)
		self.push_context()
		return self.context

	def refresh_context(
			self,
			refresh_projects = False,
			refresh_activities = False,
			refresh_tasks = False,
			projects = None,        # type: list[ActivityPanelProject] | None
			activities = None,      # type: list[ActivityPanelTaskGroup] | None
			tasks = None,           # type: list[ActivityPanelTask] | None
			active_project = None,  # type: ActivityPanelProject | None
			active_activity = None, # type: ActivityPanelTaskGroup | None
			active_tasks = None,    # type: list[ActivityPanelTask] | None
			clear_tasks = False,
	        secret = '' # stupid debug
		):
		# type: (...) -> Context
		"""Update or refetch data for an existing context. """
		"""
		# 1. **Checking for Active Project Changes Multiple Times**:
        #
		#    - The condition `if active_project and active_project != curr_ctx.active_project:`
		#    checks if the active project has changed. If this condition is true, it clears
		#    the relevant project-related  context data and forces a clearing of tasks.
        #
		#    - Later, `if refresh_projects` also sets the `force_clear_tasks` flag
		#    to true unconditionally if projects are being refreshed. This
		#    redundancy can be streamlined by consolidating task clearing logic
		#    when either the active project changes or when projects are refreshed
		#    generally.
        #
		# 2. **Setting `refresh_tasks` Inside `refresh_activities`**:
        #
		#    - There is a commented out line `## refresh_tasks = True` inside the
		#    block for `if refresh_activities`. If this line were active, it would
		#    imply that refreshing tasks should always follow refreshing
		#    activities. This is a logical decision that might be revisited
		#    depending on whether tasks always depend on activities. If they do,
		#    this redundancy could be managed by automatically setting
		#    `refresh_tasks` to true whenever `refresh_activities` is true outside
		#    of the commented context, ensuring tasks are always updated following
		#    an update to activities without requiring an explicit flag set each
		#    time.
        #
		# 3. **Repeated Clearing of Task Data**:
		#    - The code explicitly clears tasks multiple times under different conditions:
		# 	 - `force_clear_tasks` is set to true under multiple conditions.
		# 	 - There is explicit clearing of tasks and activities when projects
		#      or active projects change.
		# 	 - `clear_tasks` parameter also independently clears tasks.
		#    - This could be streamlined by establishing a single point in the
		#    code where task data is cleared based on the culmination of
		#    conditions earlier in the method, reducing the need to check and
		#    clear multiple times.
        #
		# 4. **Type Checking for Projects and Activities**:
        #
		# 5. **Context Copying and Argument Setting**:
        #
		#    - The method copies the current context `curr_ctx =
		#    self.context.copy()` early in the process but also repeatedly sets
		#    values based on conditions. It might be more efficient to determine
		#    all changes first and then apply a single update to the context,
		#    rather than adjusting `curr_ctx` incrementally.
        #
		# To improve these redundancies:
		# - Consolidate task clearing logic into a single decision point based on flags and
		#   conditions set throughout the method.
		# - Automate task refresh when activities are refreshed, if logically appropriate,
		#   to ensure data consistency.
		# - Simplify the handling of context updates by collecting all changes first and
		#   applying them in one go to reduce potential errors and improve clarity.
		"""
		#print('\n'.join([
		#    '\nrefresh_context',
		#    '    refresh_projects: {refresh_projects}',
		#    '  refresh_activities: {refresh_activities}',
		#    '       refresh_tasks: {refresh_tasks}',
		#    '      active_project: {active_project}',
		#    '     active_activity: {active_activity}',
		#    '        active_tasks: {active_tasks}',
		#]).format(**locals()))
		#print(refresh_projects, refresh_activities, refresh_tasks, active_project, active_activity, active_tasks)

		if projects:
			qshot.RAISE_HELL('received projects argument')
		if activities:
			qshot.RAISE_HELL('received activities argument')
		if tasks:
			qshot.RAISE_HELL('received tasks argument')

		if projects and not isinstance(projects[0], ActivityPanelProject):
			qshot.RAISE_HELL('TypeError projects > %s' % type(project[0]))
		if activities and not isinstance(activities[0], ActivityPanelTaskGroup):
			qshot.RAISE_HELL('TypeError projects > %s' % type(project[0]))

		self._log.nag('[tg app] App refreshing context...')
		self._previous_context = self.context
		curr_ctx = self.context.copy()
		force_clear_tasks = False



		if refresh_projects:
			self._log.debug('[tg app] Context: Refresh projects')
			active_project = curr_ctx.active_project
			projects = api.taskgroups.get_projects()
			force_clear_tasks = True
			if secret!='refreshing project':
				_handle_error('actvvityapp refresh_projects')

		if active_project and active_project != curr_ctx.active_project:
			# Project has changed, so clear the data that belonged to
			# previously selected project
			self._log.debug('[tg app] Context: active_project has changed - clear context data for previous project')
			curr_ctx.activities = []
			curr_ctx.tasks = []
			curr_ctx.active_activity = None
			curr_ctx.active_tasks = None
			force_clear_tasks = True
			if not refresh_activities:
				_handle_error('Wasn\'t told to refresh activities')
			refresh_activities = True
		#elif refresh_activities:
		#	#_handle_error('refresh_activities but not new project ', locals())
		#	self.clear_context()

		if refresh_activities:
			# When the user clicks a project in the ProjectList widget in the gui,
			# it calls `app.message_from_child()` with the selected project.
			# That method calls `refresh_context()` with `active_project` set to
			# the project that was selected in gui, and `refresh_activities=True`.
			# We then fetch the activities that belong to that project

			# FixMe: Try to preserve Activity selection when jumping between
			# projects. If project1 and project2 both have an activity named 'foo',
			# it should remain selected in the ActivityList. Makes life easier for
			# the user
			self._log.debug('[tg app] Context: Refresh activities')
			##curr_ctx.activities, curr_ctx.tasks = [], []
			##curr_ctx.active_tasks, curr_ctx.active_activity = None, None
			#assert active_project
			activities = api.taskgroups.get_taskgroups(
			    active_project, self._parent_app.context.week, self._parent_app.context.user
			)
			self._log.debug('[tg app] Context: Fetched %i activities' % len(activities))
##			refresh_tasks = True


		if refresh_tasks:
			# FixMe: When switching between activities, maybe we should try to
			# preserve which asset/seq is selected in the task panel, so that if
			# we're on the `char:model `activity and the `bobby_model` task is
			# selected, when we then jump to `char:rig`, the corresponding `bobby_rig`
			# task is selected if available
			self._log.nag('[tg app] Context: Refresh tasks')
			curr_ctx.tasks = []
			project  = active_project  or curr_ctx.active_project
			activity = active_activity or curr_ctx.active_activity
			if activity:
				tasks = api.taskgroups.get_tasks(project, activity)
			else:
				tasks = []
			self._log.nag('[tg app] Context: Fetched %i tasks' % len(tasks))

		args = {}
		data = (
            ('projects',        projects       , curr_ctx.projects),
			('activities',      activities     , curr_ctx.activities),
			('tasks',           tasks          , curr_ctx.tasks),
			('active_project',  active_project , curr_ctx.active_project),
			('active_activity', active_activity, curr_ctx.active_activity),
			('active_tasks',    active_tasks   , curr_ctx.active_tasks)
		)
		for key, passed, previous in data:
			if passed is None:
				args[key] = previous
			else:
				args[key] = passed

		if clear_tasks:
			args['tasks'] = []
			# FUCK ME:
			args['active_tasks'] = []

		self.context = Context(**args)
		self.push_context(force_clear_tasks)
		self._verify_no_stupid_stuff()
		return self.context

	def clear_context(self):
		self.context.clear()
		self.push_context(force_clear_tasks=True)
		self.window.activityList.listWidget.clear() # just to be on the safe side!
		self.window.taskList.listWidget.clear() # just to be on the safe side!

	def _verify_no_stupid_stuff(self):
		selected_projects   = self.window.projectList.listWidget.selectedData()  # type: dt.ActivityPanelProject
		selected_taskgroups = self.window.activityList.listWidget.selectedData() # type: dt.ActivityPanelTaskGroup
		selected_tasks      = self.window.taskList.listWidget.selectedData()     # type: dt.ActivityPanelTask

		if not selected_projects:
			if selected_taskgroups:
				raise InconsistentData('taskgroup list not cleared')
			if selected_tasks:
				raise InconsistentData('task list not cleared')

		if not selected_taskgroups:
			if selected_tasks:
				raise InconsistentData('task list not cleared')

		project_id = selected_projects[0].pp_id
		if selected_projects:
			from qshot.qt import Qt
			taskgroup_items = [
			    item for item in self.window.activityList.listWidget.traverseItems()]
			taskgroup_data = [
			    item.data(0, Qt.UserRole) for item in taskgroup_items
			    if item.data(0, Qt.UserRole)
			]
			wrong_taskgroups = [
			    x.tgrp_project_code for x in taskgroup_data if x.tgrp_project_id != project_id]
			if wrong_taskgroups:
				print('Wrong project on taskgroups')

		if selected_taskgroups:
			task_items = [
			    item for item in self.window.taskList.listWidget.traverseItems()]
			task_data = [
			    item.data(0, Qt.UserRole) for item in task_items
			    if item.data(0, Qt.UserRole)
			]
			wrong_tasks = [
			    x.tt_project_id for x in task_data if x.tt_project_id != project_id]
			if wrong_tasks:
				print('Wrong project on tasks')


	def push_context(self, force_clear_tasks=False):
		if force_clear_tasks:
			# I admit defeat
			tasklist = [x for x in self._subscribers if 'TaskList' in str(x)][0][0]
			tasklist.blockSignals(True)
			data = {
				'_pushed': dt.datetime.now(),
				'tasks': []
			}
			tasklist.propsChanged(data)
			tasklist.blockSignals(False)
		super(ActivityApp, self).push_context()

	def message_from_child(self, what, args, called_from=''):
		"""
		Lazy ass alternative to passing signals from an widget all the way
		up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place.
		"""
		import qshot # stupid Python

		msg = ("[tg app] App received message: '%s'" % what)
		called_from = args.pop('called_from', called_from)
		if called_from:
			msg += ' from %s' % called_from
		else:
			qshot.RAISE_HELL('hey, who\'s calling?')

		if what==const.REQUEST_AMMEFRI:
			# Call with `refresh_tasks`=True, since we will be loading the Ammefri tasks right away
			self.refresh_context(
			    active_project = {
			        'code': 'ferie_fravaer',
			        'id': config.TIME_OFF_PROJECT_ID
			    },
			    refresh_activities = True,
			    clear_tasks = True,
			    refresh_tasks = True
			)
			self.push_context()

		elif what==const.CLEAR_CONTEXT:
			self.clear_context()

		elif what==const.ITEM_CLICKED:
			# Call with `refresh_tasks`=False, since we will have to wait for
			# Activity/TaskGroup selection to have been made vbefore we can load
			# any tasks.
			self._log.info('Received itemClicked from %s' % called_from)
			#self._log.debug( + ' - call refresh_context() to refresh %s' % args['what'])
			if args[_.args_refreshWhat] == 'projects':
				self.refresh_context(
					active_project = args['value'],
					refresh_activities = True,
					clear_tasks = True,
				    secret = 'refreshing projects'
				)
			elif args[_.args_refreshWhat] == 'activities':
				activity = args['value'] # type: ActivityPanelTaskGroup

				if isinstance(activity, list):
					try:
						raise qshot.exc.HandledError('Activity is list')
					except:
						qshot.report_exception()
					if activity:
						activity = activity[0]

				if not activity:
					# No taskgroup/activity, so clear task list
					self.refresh_context(clear_tasks=True)
				else:
					# CLear task list if none-qshot taskgroup/activity selected, since
					# these don't have any tasks. If it IS a Qshot task, refresh the task list
					self.refresh_context(
						active_activity = activity,
						refresh_tasks = activity[_.is_qshot],
						clear_tasks = not activity[_.is_qshot], secret='refreshing taskgroups'
					)
			elif args[_.args_refreshWhat] == 'tasks':
				self.refresh_context(active_tasks=args['value'], secret='refreshing tasks')

			else:
				raise RuntimeError('You must have done something silly')

		elif what==const.REFRESH_PROJECTLIST:
			self._log.info(msg + ' - call refresh_context()')
			self.refresh_context(refresh_projects=True)

		elif what==const.ADD_ACTIVITY:
			self.add_activity()

		elif what==const.SHOW_CREATE_ACTIVITIES_DIALOG:
			import qshot.qt.window

			if not self._createActivitiesDialog or not qshot.qt.window._REUSE_EXISTING_WINDOWS:
				from qshot.apps.qclock.gui.create_activity_panel import create_activity_panel
				app, dialog = create_activity_panel.make_dialog(
				    self.window, self, hideOnClose=True,
				)
				self._createActivitiesDialog = dialog
				self.window._windowChildren.append(dialog)
			try:
				selectedProject = self.context.active_project
				if selectedProject:
					self._createActivitiesDialog.projectButton.setProject(selectedProject)
			except:
				qshot.report_exception()
			self._createActivitiesDialog.show()

		elif what in (const.ADD_RECENT_TASK,
                      const.ADD_USER_TASK):
			self._log.debug(msg + ' - pass up to parent')
			self._parent_app.message_from_child(what, tasks=args['tasks'])

		elif what==const.COPY_PREVIOUS_WEEK:
			self._log.debug(msg + ' - pass up to parent')
			self._parent_app.message_from_child(what)

		#elif what=='set_project_is_qshot':
		#	# hackballz
		#	prj = qshot.api.find_one('Project', id=args['project'].pp_id)
		#	prj.setattr('qshot', args['yeah'])
		#	prj.commit()
		#	self.refresh_context(refresh_projects=True, secret='set_project_is_qshot')

		else:
			raise RuntimeError('Unknown action: %s' % what)

	def add_activity(self):
		# kick message upstairs to parent app
		activity = self.context.active_activity or {} # type: ActivityPanelTaskGroup # type: ignore
		if not activity:
			self.show_warning(
			    dialog_title='Nothing selected',
			    text='Please select an activity',
			)
			return
		args = {
			'taskgroup': activity,
			'tasks': self.context.active_tasks,
			#'create_missing_tasks': not activity.get('_is_qshot')
		}

		if not self.context.active_project:
			self.show_warning(
			    dialog_title='Nothing selected',
			    text='Please select a project and an activity',
			)
		elif activity.get(_.is_qshot) and not self.context.active_tasks:
			self.show_warning(
			    dialog_title='Nothing selected',
			    text='Please select a Qshot task',
			)
		elif not activity:
			self.show_warning(
			    dialog_title='Nothing selected',
			    text='Please select an activity',
			)
		else:
			"""
			try:
				match = activity.tgrp_project_id == self.context.active_tasks[0].tt_project_id
				if not match:
					self.show_warning(
					    dialog_title='Task/Activity project mismatch',
					    text='Something went wrong. Try to open this window again',
					)
					try:
						raise Exception('Taskgroup Activity mismatch')
					except:
						qshot.report_exception(force=True, level='critical')
			except:
				pass
			"""
			# FixMe: Maybe doing this through parent app is clunky
			if self._parent_app:
				if qshot._NAVIGATION_HELPER:
					self._parent_app.add_weekview_activity # noqa
				self._parent_app.message_from_child(const.ADD_WEEKVIEW_ACTIVITY, args)
			else:
				raise NotImplementedError('add_activity')

			# FixMe: Not sure there's any point in refreshing activity list
			# after activities have been added and parent QClock gui has
			# updated list of TaskWork entries. Disabling it for now, since
			# it would clear the tasklist.

			# FixMe 2: Some kind of indication in tasklist that task has already been added
			##self.refresh_context(
			##	active_project = self.context.active_project,
			##	refresh_activities = True)


class Context(qshot.sdict):
	_log = loggers.getLogger(_LOGNAME + '.Context')

	def __init__(
		     self,
		     projects,             # type: list[ActivityPanelProject]
		     activities,           # type: list[ActivityPanelTaskGroup]
		     tasks,                # type: list[ActivityPanelTask]
		     active_project=None,  # type: ActivityPanelProject | None
		     active_activity=None, # type: ActivityPanelTaskGroup | None
		     active_tasks=None     # type: list[ActivityPanelTask] | None
		):
		#self._context_created = dt.datetime.now()
		self.projects        = projects or []
		self.activities      = activities or []
		self.tasks           = tasks or []
		self.active_project  = active_project
		self.active_activity = active_activity
		self.active_tasks    = active_tasks or []
		assert isinstance(self.active_tasks, list)
		self._log.info('[tg app] ' + str(self))

	def __str__(self):
		text = (u'Context (%i projects, %i activities, %i tasks)'
                % (len(self.projects), len(self.activities), len(self.tasks)))
		return text

	def __repr__(self):
		return u'<%s at %s>' % (self.__str__(), hex(int(id(self))))

	def copy(self):
		data = self.__dict__.copy()
		return self.__class__(**data)

	def __deepcopy__(self, memo):
		from copy import deepcopy
		return self.__class__(**deepcopy(self.__dict__))

	def __equals__(self, other):
		# just leaving this as a reminder
		raise NotImplemented('Context.__equals__')

	def clear(self):
		#self.projects        = projects or []
		self.activities      = []
		self.tasks           = []
		self.active_project  = None
		self.active_activity = None
		self.active_tasks    = []




def get_app(widget, require_app=True):
	i = 0
	app = None # type: ActivityApp # type: ignore
	while 1:
		i += 1
		app = getattr(widget, 'app', None) # type: ignore
		if app:
			break
		widget = widget.parent()
		if widget is None:
			break
		if i==100:
			break
	if not app and require_app:
		raise RuntimeError('Could not get app from parent')
	return app # type: ActivityApp

def make_dialog(parent, parent_app, hideOnClose=False):
	from .gui import ActivityDialog

	app = ActivityApp(parent_app=parent_app, running_gui=True)
	dialog = ActivityDialog(
	    parent, app, hideOnClose=hideOnClose,
	    defaultSize=(650, 500)
	)
	app.window = dialog # type: ActivityDialog # type: ignore

	app.set_context()
	dialog._restoreListSelections()
	return dialog
