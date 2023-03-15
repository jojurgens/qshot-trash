# Mostly duplicate of qclock.app, but trying out a few things here. Will merge when done
# pyright: reportGeneralTypeIssues=true

from  __future__ import absolute_import
import time
import datetime as dt

import qshot
from qshot import loggers
if qshot.TYPE_CHECKING:
	from ...datatypes import TaskGroupData, ProjectData, TaskData

##def qshot_schema(entity_type):
##	from qshot.sql.schema import SCHEMA
##	schema = SCHEMA[entity_type.capitalize()]
##	for col, entry in schema.copy().items():
##		if col=='_thumbnail2':
##			continue
##		if entry is None:
##			schema.pop(col)
##		if entry.get('relationship'):
##			entry['relationship'].pop('primaryjoin')
##			entry['relationship'].pop('_primaryjoin')
##			for k, v in entry['relationship'].copy().items():
##				if v is None:
##					entry['relationship'].pop(k)
##		return schema
##qshot_schema('Shot')

try:
	from ...config import constants as const
except ValueError:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock.config import constants as const # type: ignore

from qshot.apps.qclock import app_core
_LOGNAME = __name__.replace('activity_panel.activity_panel', 'activity_panel')

from . import reader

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

		self.reader = reader.Reader()

	def set_context(self, context=None):
		if context:
			self.context = context
		else:
			tm = time.time()
			projects = self.reader.get_projects()
			self.context = Context(projects, [], None) # type: Context
			msg = (u'Set Context `{}` in {:.1f} seconds'
				   .format(self.context, time.time()-tm))
			self._log.info(msg)
		self.push_context()

	def refresh_context(self,
						refresh_projects = False,
						refresh_activities = False,
                        refresh_tasks = False,
						projects = None,  # type: list[ProjectData] | None
						activities = None, # type: list[TaskGroupData] | None
						tasks = None, # type: list[TaskData] | None
						active_project = None, # type: ProjectData | None
						active_activity = None, # type: TaskGroupData | None
						active_tasks = None, # type: list[TaskGroupData] | None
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
			projects = self.reader.get_projects()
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
			assert active_project
			activities = self.reader.get_taskgroups(project = active_project,
													week = self._parent_app.context.week,
													user = self._parent_app.context.user)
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
				tasks = self.reader.get_tasks(project, activity)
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
			print(msg)
			#self._log.debug( + ' - call refresh_context() to refresh %s' % args['what'])
			if args['what'] == 'projects':
				self.refresh_context(
					active_project=args['value'],
					refresh_activities=True,
					clear_tasks = True
				)
			elif args['what'] == 'activities':
				activity = args['value'] # type: TaskGroupData
				if not activity:
					self.refresh_context(clear_tasks=True)
				else:
					self.refresh_context(
						active_activity = activity,
						refresh_tasks = activity.tg_is_qshot,
						clear_tasks = not activity.tg_is_qshot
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

		elif what in (const.ADD_RECENT_TASK,
                      const.ADD_USER_TASK):
			self._log.debug(msg + ' - pass up to parent')
			self._parent_app.message_from_child(what, tasks=args['tasks'])

		elif what==const.COPY_PREVIOUS_WEEK:
			self._log.debug(msg + ' - pass up to parent')
			self._parent_app.message_from_child(what)

		else:
			raise RuntimeError('No idea what to do about this')

	def add_activity(self):
		# kick message upstairs to parent app

		activity = self.context.active_activity or {} # type: TaskGroupData # type: ignore

		args = {
			'activity': activity,
			'fm_project': self.context.active_project,
			'tasks': self.context.active_tasks,
			'create_missing_tasks': not activity.get('_is_qshot')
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
				self._parent_app.message_from_child(
					const.ADD_WEEKVIEW_ACTIVITY, args)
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

##	def show_warning(self, title, message):
##		if not self.window:
##			raise RuntimeError('%s - %s' % (title, message))
##		from qshot.qt import QtGui
##		QtGui.QMessageBox.warning(self.window, title, message,
##                                  QtGui.QMessageBox.Ok)


class Context(qshot.sdict):
	_log = loggers.getLogger(_LOGNAME + '.Context')

	def __init__(self,
				 projects, # type: list[ProjectData]
				 activities, # type: list[TaskGroupData]
				 tasks,
                 active_project=None,
				 active_activity=None,
				 active_tasks=None
				 ):
		#self._context_created = dt.datetime.now()
		self.projects        = projects or []
		self.activities      = activities or [] # type: list[TaskGroupData]
		self.tasks           = tasks or []
		self.active_project  = active_project
		self.active_activity = active_activity # type: TaskGroupData | None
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

	app = ActivityApp(parent_app=parent_app)
	dialog = ActivityDialog(parent, app, dont_close=dont_close)
	dialog.resize(650, 500)
	app.window = dialog # type: ActivityDialog # type: ignore

	app.set_context()
	dialog._restoreListSelections()
	return dialog