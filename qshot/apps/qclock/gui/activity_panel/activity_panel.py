# Mostly duplicate of qclock.app, but trying out a few things here. Will merge when done
# pyright: reportGeneralTypeIssues=true

from  __future__ import absolute_import
import time
import datetime as dt

import qshot
from qshot import loggers
import qshot.ui.icons.qrc
import qshot.ui.icons_gui.gui_qrc

try:
	from ...config import constants as const
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const # type: ignore


if qshot.TYPE_CHECKING:
    import qshot.api
    from ...datatypes import ActivityPanelTaskGroup, ActivityPanelProject, ActivityPanelTask

try:
	from ... import app_core
	from ... import api
except:
	from qshot.apps.qclock import app_core
	from qshot.apps.qclock import api


_LOGNAME = __name__.replace('activity_panel.activity_panel', 'activity_panel')


class ActivityApp(app_core.App):
	_name = 'ActivityApp'
	_version = 0.1
	_minor_version = 'a'
	_log = loggers.getLogger(_LOGNAME + '.ActivityApp')

	def __init__(self,
                 attach_errorlogger = False,
                 report_exceptions = 'dev' not in __file__.lower(),
                 parent_app = None,
                 running_gui = False,
                 **swallow):
		super(ActivityApp, self).__init__(
            attach_errorlogger = attach_errorlogger,
            report_exceptions = report_exceptions,
            parent_app = parent_app,
            running_gui = running_gui
        )
		self._fuckYourFace = None

	def set_context(self, context=None):
		if context:
			self.context = context
		else:
			tm = time.time()
			projects = api.taskgroups.get_projects()
			self.context = Context(projects, [], None) # type: Context
			msg = (u'Set Context `{}` in {:.1f} seconds'
				   .format(self.context, time.time()-tm))
			self._log.info(msg)
		self.push_context()

	def refresh_context(self,
						refresh_projects = False,
						refresh_activities = False,
						refresh_tasks = False,
						projects = None,  # type: list[ActivityPanelProject] | None
						activities = None, # type: list[ActivityPanelTaskGroup] | None
						tasks = None, # type: list[ActivityPanelTask] | None
						active_project = None, # type: ActivityPanelProject | None
						active_activity = None, # type: ActivityPanelTaskGroup | None
						active_tasks = None, # type: list[ActivityPanelTaskGroup] | None
						clear_tasks = False
						):
		"""Update or refetch data for an existing context. """
		self._log.debug('App refreshing context...')
		self._previous_context = self.context
		curr_ctx = self.context.copy()
		force_clear_tasks = False
		if activities:
			qshot.RAISE_HELL('aciviyeis')

		if refresh_projects:
			self._log.debug('Context: Refresh projects')
			active_project = curr_ctx.active_project
			projects = api.taskgroups.get_projects()
			force_clear_tasks = True

		if active_project and active_project != curr_ctx.active_project:
			# Project has changed, so clear the data that belonged to
			# previously selected project
			self._log.debug('Context: active_project has changed - clear context data for previous project')
			curr_ctx.activities, curr_ctx.tasks = [], []
			curr_ctx.active_activity, curr_ctx.active_tasks = None, None
			force_clear_tasks = True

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
			self._log.debug('context: Refresh activities')
			curr_ctx.activities, curr_ctx.tasks = [], []
			curr_ctx.active_tasks, curr_ctx.active_activity = None, None
			#assert active_project
			activities = api.taskgroups.get_taskgroups(
			    project = active_project,
			    week = self._parent_app.context.week,
			    user = self._parent_app.context.user
			)
			self._log.debug('context: Fetched %i activities' % len(activities))
##			refresh_tasks = True

		if refresh_tasks:
			# FixMe: When switching between activities, maybe we should try to
			# preserve which asset/seq is selected in the task panel, so that if
			# we're on the `char:model `activity and the `bobby_model` task is
			# selected, when we then jump to `char:rig`, the corresponding `bobby_rig`
			# task is selected if available
			self._log.debug('context: Refresh tasks')
			curr_ctx.tasks = []
			project  = active_project  or curr_ctx.active_project
			activity = active_activity or curr_ctx.active_activity
			if activity:
				tasks = api.taskgroups.get_tasks(project, activity)
			else:
				tasks = []
			self._log.debug('context: Fetched %i tasks' % len(tasks))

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

		self.context = Context(**args)
		self.push_context(force_clear_tasks)
		return self.context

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

	def message_from_child(self, what, args):
		"""
		Lazy ass alternative to passing signals from an widget all the way
		up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place.
		"""
		msg = ("App received message: '%s'" % what)
		if 'called_from' in args:
			msg += ' from %s' % args.pop('called_from')

		if what==const.ITEM_CLICKED:
			self._log.info(msg)
			#self._log.debug( + ' - call refresh_context() to refresh %s' % args['what'])
			if args['what'] == 'projects':
				self.refresh_context(
					active_project = args['value'],
					refresh_activities = True,
					clear_tasks = True
				)
			elif args['what'] == 'activities':
				activity = args['value'] # type: ActivityPanelTaskGroup

				if isinstance(activity, list):
					try:
						raise qshot.exc.HandledError('Activity is list')
					except:
						qshot.report_exception()
					if activity:
						activity = activity[0]

				if not activity:
					self.refresh_context(clear_tasks=True)
				else:
					self.refresh_context(
						active_activity = activity,
						refresh_tasks = activity.tgrp_is_qshot,
						clear_tasks = not activity.tgrp_is_qshot
					)
			elif args['what'] == 'tasks':
				self.refresh_context(active_tasks=args['value'])

			else:
				raise RuntimeError('You must have done something silly')

		elif what==const.REFRESH_PROJECTLIST:
			self._log.info(msg + ' - call refresh_context()')
			self.refresh_context(refresh_projects=True)

		elif what==const.ADD_ACTIVITY:
			self.add_activity()

		elif what==const.SHOW_CREATE_ACTIVITIES_DIALOG:
			#self._parent_app.message_from_child(const.SHOW_CREATE_ACTIVITIES_DIALOG)

			if not self._fuckYourFace or 'dev' in __file__.lower():
				from qshot.apps.qclock.gui.create_activity_panel import create_activity_panel
				self._fuckYourFace = create_activity_panel.make_dialog(self.window, self,
				                                                       dont_close=True)
			self._fuckYourFace.show()
				##self._activitiesDialog._restoreSelectionOnLoad()
                #
				## Move dialog away from main QClock window, so that we can see it
				## behind the ActivityDialog. Makes it clearer to user that activities are added t main gui
				## when doing it in ActivityDialog
				#x, y = self.pos().x() + 200, self.pos().y() + 200
				#resolution = QtGui.QDesktopWidget().screenGeometry()
				#if resolution.width() < (x + self._activitiesDialog.width()):
				#	x = resolution.width() - self._activitiesDialog.width() - 50
				#if resolution.height() < y + self._activitiesDialog.height():
				#	y = resolution.height() - self._activitiesDialog.height() - 50
				#self._activitiesDialog.move(x, y)



		elif what in (const.ADD_RECENT_TASK,
                      const.ADD_USER_TASK):
			self._log.debug(msg + ' - pass up to parent')
			self._parent_app.message_from_child(what, tasks=args['tasks'])

		elif what==const.COPY_PREVIOUS_WEEK:
			self._log.debug(msg + ' - pass up to parent')
			self._parent_app.message_from_child(what)

		elif what=='set_project_is_qshot':
			# hackballz
			prj = qshot.api.find_one('Project', id=args['project'].pp_id)
			prj.setattr('qshot', args['yeah'])
			prj.commit()
			self.refresh_context(refresh_projects=True)


		else:
			raise RuntimeError('No idea what to do about this')

	def add_activity(self):
		# kick message upstairs to parent app
		activity = self.context.active_activity or {} # type: ActivityPanelTaskGroup # type: ignore
		if not activity:
			self.show_warning('Nothing selected', 'Please select an activity')
			return
		args = {
			'taskgroup': activity,
			'tasks': self.context.active_tasks,
			#'create_missing_tasks': not activity.get('_is_qshot')
		}

		if not self.context.active_project:
			self.show_warning('Nothing selected',
							  'Please select a project and an activity')
		elif activity.get('_is_qshot') and not self.context.active_tasks:
			self.show_warning('Nothing selected',
							  'Please select a Qshot task')
		elif not activity:
			self.show_warning('Nothing selected',
							  'Please select an activity')
		else:
			# FixMe: Maybe doing this through parent app is clunky
			if self._parent_app:
				if 0:
					self._parent_app.add_weekview_activity # navigation helper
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

	def __init__(self,
				 projects, # type: list[ActivityPanelProject]
				 activities, # type: list[ActivityPanelTaskGroup]
				 tasks,
				 active_project=None,
				 active_activity=None,
				 active_tasks=None
				 ):
		#self._context_created = dt.datetime.now()
		self.projects        = projects or []
		self.activities      = activities or [] # type: list[ActivityPanelTaskGroup]
		self.tasks           = tasks or []
		self.active_project  = active_project
		self.active_activity = active_activity # type: ActivityPanelTaskGroup | None
		self.active_tasks    = active_tasks or []
		assert isinstance(self.active_tasks, list)
		self._log.debug(str(self))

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

def make_dialog(parent, parent_app, dont_close=False):
	from .gui import ActivityDialog

	app = ActivityApp(parent_app=parent_app, running_gui=True)
	dialog = ActivityDialog(parent, app, dont_close=dont_close)
	dialog.resize(650, 500)
	app.window = dialog # type: ActivityDialog # type: ignore

	app.set_context()
	dialog._restoreListSelections()
	return dialog