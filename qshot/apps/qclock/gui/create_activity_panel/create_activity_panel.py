# Mostly duplicate of qclock.app, but trying out a few things here. Will merge when done
# pyright: reportGeneralTypeIssues=true

from  __future__ import absolute_import
import time
import datetime as dt

import qshot
from qshot import loggers

try:
	from ... import app_core
	from ... import api
	from ...config import constants as const
except:
	# This error usually occurs when running app directly, rather than from QClock
	from qshot.apps.qclock import app_core
	from qshot.apps.qclock import api
	from qshot.apps.qclock.config import constants as const # type: ignore


if qshot.TYPE_CHECKING:
	import datetime
	import qshot.api
	from ...datatypes import ActivityPanelTaskGroup, ActivityPanelProject, ActivityPanelTask

_ACTIVITY_PAGE = False
_LOGNAME = __name__.replace('activity_panel.activity_panel', 'activity_panel')


class CreateActivityApp(app_core.App):
	_name = 'CreateActivityApp'
	_version = 0.1
	_minor_version = 'a'
	_log = loggers.getLogger(_LOGNAME + '.CreateActivityApp')

	def __init__(
		self,
		attach_errorlogger = False,
		report_exceptions = 'dev' not in __file__.lower(),
		parent_app = None,
		running_gui = False,
		**swallow
		):
		super(CreateActivityApp, self).__init__(
            attach_errorlogger = attach_errorlogger,
            report_exceptions = report_exceptions,
            parent_app = parent_app,
            running_gui = running_gui
        )

		if _ACTIVITY_PAGE:
			# Compatibility hacks
			self.app_id = self._id
			self.preferences2018 = {}
			self.global_config = qshot.sdict(app_id=self._id,
											 preferences2018 = None,
											 savedQsettings = {'qgrid': {}})

	def set_context(self, context=None):
		if context:
			self.context = context
		else:
			tm = time.time()
			categories = api.taskgroups.get_taskgroup_categories()
			self.context = Context(categories, [], None) # type: Context
			msg = (u'Set Context `{}` in {:.1f} seconds'
				   .format(self.context, time.time()-tm))
			self._log.info(msg)
		self.push_context()

	def refresh_context(
		self,
		refresh_projects = False,
		refresh_activities = False,
		refresh_tasks = False,
		categories = None,  # type: list[ActivityPanelProject] | None
		activities = None, # type: list[ActivityPanelTaskGroup] | None
		project_taskgroups = None, # type: list[ActivityPanelTask] | None
		active_category = None, # type: ActivityPanelProject | None
		active_taskgroup_default = None, # type: ActivityPanelTaskGroup | None
		active_tasks = None, # type: list[ActivityPanelTaskGroup] | None
		active_project = None, # type: ProjectEntity | None
		):
		"""Update or refetch data for an existing context. """
		self._log.debug('App refreshing context...')
		self._previous_context = self.context
		curr_ctx = self.context.copy()

		if activities:
			qshot.RAISE_HELL('aciviyeis')

		if refresh_projects:
			self._log.debug('Context: Refresh categories')
			active_category = curr_ctx.active_category
			categories = api.taskgroups.get_projects()

		if active_category and active_category != curr_ctx.active_category:
			# Project has changed, so clear the data that belonged to
			# previously selected project
			self._log.debug('Context: active_category has changed - clear context data for previous project')
			curr_ctx.activities = []
			curr_ctx.active_taskgroup_default = None

		if refresh_activities:
			# When the user clicks a project in the ProjectList widget in the gui,
			# it calls `app.message_from_child()` with the selected project.
			# That method calls `refresh_context()` with `active_category` set to
			# the project that was selected in gui, and `refresh_activities=True`.
			# We then fetch the activities that belong to that project

			# FixMe: Try to preserve Activity selection when jumping between
			# categories. If project1 and project2 both have an activity named 'foo',
			# it should remain selected in the TaskGroupDefaultList. Makes life easier for
			# the user
			self._log.debug('context: Refresh activities')
			curr_ctx.activities = []
			curr_ctx.active_taskgroup_default = None
			#assert active_category
			activities = api.taskgroups.get_taskgroupdefaults(active_category.category_number)
			self._log.debug('context: Fetched %i activities' % len(activities))

		#if active_taskgroup_default != curr_ctx.active_taskgroup_default:
		#
		#
		#if refresh_tasks:
		#	# FixMe: When switching between activities, maybe we should try to
		#	# preserve which asset/seq is selected in the task panel, so that if
		#	# we're on the `char:model `activity and the `bobby_model` task is
		#	# selected, when we then jump to `char:rig`, the corresponding `bobby_rig`
		#	# task is selected if available
		#	self._log.debug('context: Refresh project_taskgroups')
		#	curr_ctx.project_taskgroups = []
		#	project  = active_project or curr_ctx.active_project
		#	project_taskgroups = api.taskgroups.get_taskgroups(project)
		#	self._log.debug('context: Fetched %i project_taskgroups' % len(project_taskgroups))

		args = {}
		data = (
            ('categories',          categories,          curr_ctx.categories),
			('activities',          activities,          curr_ctx.activities),
			('project_taskgroups',  project_taskgroups,  curr_ctx.project_taskgroups),
			('active_category',     active_category,     curr_ctx.active_category),
			('active_tasks',        active_tasks,        curr_ctx.active_tasks),
			('active_project',      active_project,      curr_ctx.active_project),
			('active_taskgroup_default', active_taskgroup_default, curr_ctx.active_taskgroup_default),
		)
		for key, passed, previous in data:
			if passed is None:
				args[key] = previous
			else:
				args[key] = passed

		self.context = Context(**args)
		self.push_context()
		return self.context

	##def push_context(self):
	##	if force_clear_tasks:
	##		# I admit defeat
	##		tasklist = [x for x in self._subscribers if 'TaskList' in str(x)][0][0]
	##		tasklist.blockSignals(True)
	##		data = {
	##			'_pushed': dt.datetime.now(),
	##			'project_taskgroups': []
	##		}
	##		tasklist.propsChanged(data)
	##		tasklist.blockSignals(False)
	##	super(CreateActivityApp, self).push_context()

	if _ACTIVITY_PAGE:
		def register_widget(self, objectName, widget, *x, **xx):
			"""
			Same as ``App.connect()``. Provided for backwards compatibility with
			widgets that also need to work with the Qshot version of this class"""
			self._app_connect(widget)

	def message_from_child(self, what, args): # type: (str, dict) -> None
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
			if args['what'] == 'categories':
				self.refresh_context(
					active_category = args['value'],
					refresh_activities = True,
				)
			elif args['what'] == 'activities':
				self.refresh_context(
					active_taskgroup_default = args['value'][0] if args['value'] else [],
				)
			elif args['what'] == 'project_taskgroups':
				self.refresh_context(active_tasks=args['value'])

			else:
				raise RuntimeError('You must have done something silly')

		elif what=='projectSelEcTed':
			self.refresh_context(refresh_tasks=True, active_project=args['project'])

		else:
			# hacky schmacky
			values = self.window.taskList.widget._getFormWidgetValues(
				schemaShitOnly=False, force=True
			)

			self.create_taskgroup(**values)
			self.window.showPopup(
				"Created Activity '%s'. Please reload the Activity list in QShot"
				% values['code']
			)

	def create_taskgroup(self,
		category, # type: str
		label, # type: str
		qshot_type, # type: str
		asset_type, # type: str
		step, # type: str
		start_date, # type: datetime.date
		end_date, # type: datetime.date
		ended, # type: bool
		billable, # type: bool
		**swallow
		):
		self._log.debug('create_taskgroup() called')

		from qshot.api import taskgroup as api_taskgroup


		shitfuck = api_taskgroup._create_taskgroup(
			taskgroupdefault_id = self.context.active_taskgroup_default.id,
			project_id = self.context.active_project['id'],
			category = category,
			label = label,
			qshot_type = qshot_type,
			asset_type = asset_type,
			step = step,
			start_date = start_date,
			end_date = end_date,
			ended = ended,
			billable = billable,
		)
		if self._parent_app:
			# HAckBalzzz. Need to figure out a way of passingthis up to a parent
			self._parent_app.something_happened('created_taskgroup', {'taskgroup': shitfuck})
		return shitfuck
	"""
	def add_activity(self):
		# kick message upstairs to parent app
		activity = self.context.active_taskgroup_default or {} # type: ActivityPanelTaskGroup # type: ignore
		if not activity:
			self.show_warning('Nothing selected', 'Please select an activity')
			return
		args = {
			'taskgroup': activity,
			'project_taskgroups': self.context.active_tasks,
			#'create_missing_tasks': not activity.get('_is_qshot')
		}

		if not self.context.active_category:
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
			##	active_category = self.context.active_category,
			##	refresh_activities = True)
	"""

class Context(qshot.sdict):
	_log = loggers.getLogger(_LOGNAME + '.Context')

	def __init__(self,
				 categories, # type: list[ActivityPanelProject]
				 activities, # type: list[ActivityPanelTaskGroup]
				 project_taskgroups,
				 active_category=None,
				 active_taskgroup_default=None,
				 active_tasks=None,
				 active_project=None
				 ):
		#self._context_created = dt.datetime.now()
		self.categories         = categories or []
		self.activities         = activities or [] # type: list[ActivityPanelTaskGroup]
		self.project_taskgroups = project_taskgroups or []
		self.active_category    = active_category
		self.active_taskgroup_default    = active_taskgroup_default # type: ActivityPanelTaskGroup | None
		self.active_tasks       = active_tasks or []
		self.active_project     = active_project or []
		assert isinstance(self.active_tasks, list)
		self._log.debug(str(self))

	def __str__(self):
		text = (u'Context (%i categories, %i activities, %i project_taskgroups)'
                % (len(self.categories), len(self.activities), len(self.project_taskgroups)))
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
	app = None # type: CreateActivityApp # type: ignore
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
	return app # type: CreateActivityApp

def make_dialog(parent, parent_app, dont_close=False, **dialogArgs):
	from .gui import ActivityDialog

	app = CreateActivityApp(parent_app=parent_app, running_gui=True)
	dialog = ActivityDialog(parent, app, dont_close=dont_close, **dialogArgs)
	dialog.resize(1000, 900)
	app.window = dialog # type: ActivityDialog # type: ignore

	app.set_context()
	dialog._restoreListSelections()
	return app, dialog
