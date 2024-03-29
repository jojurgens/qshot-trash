# -*- coding: utf-8 -*-
# pyright: reportOptionalMemberAccess=false
# pyright: reportIncompatibleMethodOverride=false
# pyright: reportAssignmentType=false
# pyright: reportArgumentType=false
# TODO:
# Retire TaskWork when retiring task

from __future__ import division

if __name__=='__main__':
	import qshot.apps.qclock.__main__ as booboo
	booboo.run()

import sys, time
import datetime as dt
import pprint
_total_time = time.time()

import qshot
import _qshot_bootstrap

qshot._RUNNING_QCLOCK = True

from qshot.qsix import basestring, range2
if qshot._API2:
	import qshot.api2 as qshot_api
	from qshot.api2 import taskwork as api_taskwork
	from qshot.api2.taskgroup import create_studio_task
else:
	import qshot.api as qshot_api  # api2 ok
	from qshot.api import taskwork as api_taskwork  # api2 ok
	from qshot.api.taskgroup import create_studio_task  # api2 ok

import qshot.lib.helpers as h
from qshot.core import app_2022

from . import __version__, __minor_version__
from . import config
from .config import columnkeys as _
from . import api as api
from .api import write
from .config import constants as const, events
from .api.query_thread import RequestThread

from qshot import loggers
LOG = loggers.getLogger(__name__)

if qshot.TYPE_CHECKING:
	from qshot._typing import Optional
	import qshot._typing as tp

	from .gui import window as qclock_window
	from .gui import window as qclock_window
_LOGGING = True

class QClock(app_2022.CoreApp):
	# Note: The order of methods is a bit stupid, but we're keeping it for
	# now in order to preserve Git blame
	_name = 'QClock'
	_version = __version__
	_minor_version = __minor_version__
	_request_thread = None # type: RequestThread | None
	_log = loggers.getLogger(__name__ + '.QClock')

	def __init__(
		    self,
		    user = None, # type: tp.User | tp.UserEntity | dict | int | str | None
		    date = None, # type: dt.datetime | None
		    week = None, # type: int | None
		    attach_errorlogger = _qshot_bootstrap.ERRORLOGGER,
		    report_exceptions = _qshot_bootstrap.ERRORLOGGER,
		    parent_app = None, # type: app_2022.CoreApp | None
		    running_gui = False,
		    **swallow
		):
		"""
		* `user` - The user to show hours for. Usually the same
		   as the logged in user, though not necessarily.
		* `date` - Kind'a redundant, since we usually operate with weeks here
		* `week` - The week to show initially in the gui. Defaults to current week.
		* `attach_errorlogger` - Attach errorlogger to `sys.stderr`
		* `report_exceptions` - Report any exceptions to eror logging system
		* `parent_app` - The parent application, if any.
		* `running_gui` - True iff app is ruinning withn a gui context

		The user, date and week args don't work properly. Set the context after
		initing the app instead.
		"""
		super(QClock, self).__init__(
			attach_errorlogger = attach_errorlogger,
			report_exceptions = report_exceptions,
			parent_app = parent_app,
			running_gui = running_gui
		)
		if isinstance(date, basestring):
			self.date = dt.datetime.strptime(date, '%Y-%m-%d').date # type: ignore
		else:
			self.date = dt.date.today()

		self.week = week or self.date.isocalendar()[1]
		self.hide_empty = None

		if user:
			user_record = qshot_api.resolve_user(user)
		else:
			try:
				user_record = qshot.LoggedInUser.data
			except:
				user_record = {}
		self.user = qshot._entity_hash(
			user_record, extra_columns=['payment_type', 'tb']
		)

		# Compatibility hacks
		self.app_id = self._id
		self.preferences2018 = None
		self._disable_flex_hours_thread = False
		self.global_config = qshot.sdict(
			app_id=self._id, preferences2018=None, savedQsettings={'qgrid': {}}
		)

		msg = 'Started QClock %s' % qshot.__version__
		if sys.platform != 'win32':
			msg += ' (%s)' % sys.platform

		self.report_message(
			msg, level='debug',
			extra_data={
				'user':    qshot.USERNAME,
				'version': qshot.__version__,
				'python':  sys.version.split(' ')[0],
		})
		self._log.info(msg)

		# Help type hinter figure things out
		self.window = None # type: qclock_window.QClockWindow | None



	if qshot._NAVIGATION_HELPER:
		def ____CONTEXT___________________________________________________(self):
			pass

	def set_date(
			self,
			year_or_date, # type: int | dt.date | dt.datetime
			month=None, # type: int | None
			day=None, # type: int | None
			week=None # type: int | None
		):
		date = None
		if isinstance(year_or_date, (dt.date, dt.datetime)):
			date = year_or_date
		elif month:
			day = day or 1
			date = dt.date(year_or_date, month, day)

		elif week:
			date = dt.datetime.strptime('%i-%i-1' % (year_or_date, week), "%Y-%W-%w")
		else:
			raise ValueError('Invalid date')

		if self.context.date != date:
			self._set_qclock_context(why='set_date()', date=date, force=True)

	def set_user(self, user):
		self._set_qclock_context(why='set_user()', user=user)

	_set_qclock_context = lambda slf, *x, **xx: slf.set_context(secret='foo', *x, **xx)

	def set_context(
		    self,
		    why = '',
		    week = None, # type: Optional[int]
		    date = None, # type: Optional[dt.datetime]
		    user = None, # type: Optional[tp.ResolvableUser]
		    qclock_entries = None, # type: Optional[ list[tp.QClockRow] ]
		    tasks = None, # type: list # type: ignore
		    force = False,
			secret = ''
		):
		"""
		Sets the current context for the QClock app, including the current date,
		user, week and tasks. The ``force`` parameter specifies
		whether the context should be updated even if the current date and user
		are the same as before.

		If the ``tasks``, ``qclock_entries``, ``recent_tasks``, and
		``user_tasks`` parameters are provided, these will be used. Any of these
		parameters that are NOT provided will be fetched from the database.
		"""
		if not why:
			qshot.RAISE_HELL('Tell me, tell me!')
		if not secret:
			qshot.RAISE_HELL('Debug hollaballoo!')

		LOG.debug('refresh context %s' % why)
		assert isinstance(why, basestring)
		assert isinstance(week, int) or week is None
		tm = time.time()

		# Store the current context before changing it. We use this for detecting
		# changes that should be pushed to subscribers
		self._previous_context = self.context

		if week:
			if date:
				raise qshot.exc.ArgumentError('Cannot pass both week and date')
			from qshot.lib.helpers import days_in_week
			dates = days_in_week(None, week)
			self.date = dates[0]
			self.week = week
		else:
			self.date = date or self.date
			self.week = self.date.isocalendar()[1]


		user2 = user or self.user
		if 'payment_type' not in user2:
			# We need complete user data, not just the basic stuff that may
			# be returned from UserMenu
			from qshot.entities.user.find import CachedQueries
			# This is cluncky as FUCK:
			usercache = CachedQueries()
			cached_user = usercache.users_dict[user2['id']]
			if 'payment_type' not in cached_user:
				usercache.get_users(extra_columns=['payment_type', 'tb'])
			user2 = usercache.users_dict[user2['id']]

		self.user = qshot._entity_hash(
			user2, extra_columns=['payment_type', 'tb']
		)
		self.tidsbanken = TidsBanken(self, self.window)
		update_flex = self.tidsbanken.fetch_flex_1()
		update_flex = self.tidsbanken.fetch_flex_1()
		data = {
			'date': self.date,
			'user': self.user,
			'week': self.week,
			'qclock_entries': qclock_entries,
			'tasks': tasks
		}

		# Fetch data from QCore and/or Qshot database if the relevant context
		# values have changed. These are expensive operations, so we can't do
		# it on every context change
		if not force and (
			not self.context
			or self.context.date!=self.date
			or self.context.user!=self.user
		):
			force = True


		self.tidsbanken.fetch_flex_2(update_flex, data)

		if force or qclock_entries is None:
			data['qclock_entries'] = api.taskworks.get_taskworks(
				user = self.user,
				week = self.week,
				year = self.date.year,
				hide_empty = self.hide_empty
			)
		data.update({'tasks': [], 'recent_tasks': [], 'user_tasks': []})

		wrongness = []
		for k, v in data.items():
			if k != 'flex_hours' and v is None:
				wrongness.append(k)
		if wrongness:
			raise Exception('Missing data for %s' % ', '.join(wrongness))

		self.context = Context(
			week           = data['week'],
			date           = data['date'],
			user           = data['user'],
			qclock_entries = data['qclock_entries'],
			tasks          = data['tasks'],
			user_tasks     = data['user_tasks'],
			recent_tasks   = data['recent_tasks'],
			flex_hours     = data['flex_hours']
		)

		self.ctx = self.context
		msg = u'[context] Set Context `{}` in {:.1f} seconds'.format(
			self.context, time.time() - tm
		)

		self._context_changes = {}
		if self._previous_context:
			for k, v in self.context.__dict__.items():
				if self._previous_context[k] != v:
					self._context_changes[k] = (self._previous_context[k], v)

		self._log.info(msg)
		self.push_context()
		self.window.somethingHappened.emit(
			events.context_replaced, {'why': why, 'context': self.context}
		)

	def refresh_context(
		    self,
		    tasks = False,
		    qclock_entries = False,
		    user_tasks = False,
		    recent_tasks = False,
		    flex_hours = 0.0,
		    why = ''
		):
		"""
		Refreshes the context for the QClock app with new or updated values.

		Parameters:
		- tasks: If True, tasks will be re-fetched from the database, and `qclock_entries` is set to True so that TaskWorks are re-fetched as well.
		- qclock_entries: If True, TaskWorks are re-fetched from the database.
		- user_tasks: Not implemented.
		- recent_tasks: Not implemented.
		- flex_hours: Update current context with flex hours fetched from tidsBanken'.
		"""
		self._log.debug(
			'[context] Refresh Context - tasks: {tasks}, qclock: {qclock_entries},'
			' usrtasks: {user_tasks}, recent:{recent_tasks}'.format(**locals())
		)
		tm = time.time()
		if tasks:
			qclock_entries = True
		data = {
			'why': why,
			'tasks': None if tasks else self.context.tasks,
			'qclock_entries': None if qclock_entries else self.context.qclock_entries
		}

		self._set_qclock_context(**data)
		self._log.debug(
			'[context] Refreshed context in {:.1f} seconds'.format(time.time() - tm)
		)
		self.window.somethingHappened.emit(events.context_refreshed, self.context)


	def update_context(self, what, value):
		if self.context:
			self.context[what] = value
			if what=='flex_hours':
				# Somehow the whole grid gets refreshed, which may cause crashing if
				# user is currently editing it. Deal with in 2024
				widgets = [c for c in self._children if 'SummaryWidget' in str(c)]
				if widgets:
					widgets[0].contextChanged(self.context)
			else:
				self.push_context()

	def register_widget(self, objectName, widget, *x, **xx):
		"""
		Same as ``App.connect()``. Provided for backwards compatibility with
		widgets that also need to work with the Qshot version of this class"""
		self._app_connect(widget)

	def subscribe(self, widget, keys):
		if isinstance(keys, basestring):
			keys = [keys]
		self._subscribers.append((widget, keys))

	if qshot._NAVIGATION_HELPER:
		def ____COMMANDS__________________________________________________(self):
			pass

	def message_from_child(self, action, *args, **kwargs):
		"""
		Lazy ass alternative to passing signals from a widget all the
		way up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place.
		"""
		self._log.debug('[app] Received message %s' % action)
		if args:
			assert len(args)==1
			assert isinstance(args[0], dict)
			assert not kwargs
			kwargs = args[0]

		if action=='disable_flex_hours_thread':
			self._disable_flex_hours_thread = kwargs['state']
			return
		if action=='sentRequest' and self._disable_flex_hours_thread:
			self._log.warning('Cancel %s' % kwargs['operation'])
			return

		if action in (
			const.SHOW_ADD_ACTIVITIES_DIALOG,
			'subTabs_lazyWidgetBuilt',
		):
			_assert_running_gui(self)

		dingdangdong = {
			const.RETIRED_WORK:          lambda: self.refresh_context(why=action, tasks=True),
			const.COPY_PREVIOUS_WEEK:    lambda: self.copy_previous_week(),
			const.ADD_WEEKVIEW_ACTIVITY: lambda: self.add_taskgroup(**kwargs),
			'subTabs_lazyWidgetBuilt':   lambda: self.window._formBuilt(**args[0]), # type: ignore
			const.SET_TASK_STATUS:       lambda: self.set_task_status(**kwargs),
			'refresh_user_flexi_hours':  lambda: self._show_flex_hours(self.context.user, self.context.week),
			'failRequest':               lambda: self._log.warning('failRequest: %s' % kwargs),
			const.SHOW_ADD_ACTIVITIES_DIALOG: lambda: self.window.showAddActivitiesDialog(), # type: ignore
		}
		if 'dev' in __file__.lower():
			if action in dingdangdong:
				dingdangdong[action]()
				return

		if action in (
			const.POPUP_COMMENT_CHANGED,
			const.EDIT_WEEKVIEW,
			const.FORM_SAVED,
			):
			self.save_taskwork(
				what = args[0].get('what', 'hours'),
				value = args[0]['value'],
				daystr = args[0]['column'],
				rows = [args[0]['rows'][0]]
			)

			"""
		elif action==const.WEEK_CHANGED:
			if kwargs['week'] != self.week:
				self._set_qclock_context(why=action, week=kwargs['week'], force=True)
		elif action==const.DATES_CHANGED:
			if kwargs['start'] != self.date:
				# Stupid date changed signal being emitted while date/week is being set.
				# Long story, cant be bothered to explain
				if self.date >= kwargs['start'] <= kwargs['end']:
					if not kwargs.get('stupidFooberBangBang'):
						qshot._BREAKPOINT
					pass
			else:
				self._set_qclock_context(why=action, date=kwargs['start'], force=True)
			"""
		elif action==const.HIDE_EMPTY_CHANGED:
			self.hide_empty = kwargs['hide_empty']
			self.refresh_context(why=action, qclock_entries=True)

		elif action==const.RETIRED_WORK:
			self.refresh_context(why=action, tasks=True)

		elif action==const.COPY_PREVIOUS_WEEK:
			return self.copy_previous_week()

		elif action==const.SHOW_ADD_ACTIVITIES_DIALOG:
			self.window.showAddActivitiesDialog()

		elif action==const.ADD_WEEKVIEW_ACTIVITY:
			self.add_taskgroup(**kwargs)

		#elif action in (const.ADD_RECENT_TASK, const.ADD_USER_TASK):
		#	self.add_taskgroup(activity=None, tasks=kwargs['tasks'])
		#	self.refresh_context(why=action, tasks=True)

		elif action=='subTabs_lazyWidgetBuilt':
			self.window._formBuilt(**args[0])

		elif action==const.SET_TASK_STATUS:
			self.set_task_status(**kwargs)

		elif action=='sentRequest':
			if kwargs['operation']=='refresh_user_flexi_hours':
				self._show_flex_hours(kwargs)

		elif action=='refresh_user_flexi_hours':
			self.tidsbanken._refresh_user_flex_hours(
				self.context.user, self.context.week
			)
		elif action=='failRequest':
			print('failRequest', kwargs)

		elif action=='force_tidsbanken_sync':
			day = kwargs['day']
			from qshot.sql.model import TidsBiffen
			tb = TidsBiffen(
					code = u'{pname}/{code}/{uname}/{date}/FORCE'.format(
					pname = day.__dict__.get('tw_project_code') or '<unknown project>',
					code = day.tw_code,
					uname = self.context.user['shortname'] or '<unknown user>',
					date=kwargs['day'].tw_date,
				),
				column = 'FORCE SYNC',
				value = "FORCE SYNC",
				taskwork_id = day.tw_id,
				user_id = self.context.user['id'],
			)
			tb.add_to_session(commit=True)
		else:
			raise Exception('Unknown operation: %s' % action)

	something_happened = message_from_child
	execute_command = message_from_child

	def _gui_date_changed(self, start, end):
		start, end = h.to_date(start), h.to_date(end)
		self.date = h.to_date(self.date) # just to be on the safe side
		if  start <= self.date  and self.date <= end:
			# Only change date if the current value is outside he start/end range
			pass
		else:
			self.set_date(start)

	def add_taskgroup(
		    self,
			taskgroup,  # type: tp.ActivityPanelTaskGroup
			tasks=None, # type: list[tp.ActivityPanelTask] | None
			create_missing_tasks=False
		):
		"""
		Assign current user to given taskgroup (activity).

		If `create_missing_tasks` is True, missing studio tasks are created if the
		given task group is a studio activity. Default is False. Not sure why...
		"""
		# FixMe: This probably should be on ActivityApp, but keeping it here for now
		# to preserve blame and to not make any too drastic changes.

		assert const.ADD_WEEKVIEW_ACTIVITY

		# Abort if the taskgroup has ended
		if self._check_taskgroup_ended(taskgroup):
			self._log.debug('Abort creating taskgroup; activity has ended')
			self.window.showWarning('Activity has ended')
			return

		# Abort if the tb not set on project
		if not taskgroup.tgrp_project_tb:
			self.show_warning(
				'Project has not been added to Tidsbanken yet. Please tell your boss.'
			)
			return

		# For Qshot TaskGroups, abort if no task specified
		# FixMe: Maybe auto create those tasks as well - but we'll need to modify
		#        Activity gui to show missing tasks first
		if taskgroup[_.is_qshot] and not tasks:
			self._log.debug('Abort creating taskgrouop; no Qshot task selected')
			self.show_warning('No tasks selected')
			return

		self._log.debug('/START app.add_taskgroup')
		"""
		# Determine the date to add the TaskWork to.
		today = dt.date.today()
		if (self.context.date.year, self.context.week) == (today.year, today.isocalendar()[1]):
			# Context.week is same as current week, so add a TaskWork entry for today
			date = dt.date.today()
			self._log.nag('Using current week/date: %s' % date)
		else:
			# Using another week than the current one, so just add a TaskWork record for Monday in that week
			datestr = '%i-%i-1' % (self.context.date.year, self.context.week)
			date = dt.datetime.strptime(datestr, "%Y-%W-%w")
			self._log.nag('Using context week/date: %s/%s' % (self.context.week, date))
		"""

		#	'Begin adding/updating %i TaskWork entr%s on %s'
		if not tasks:
			# If given TaskGroup is a studio activity (meaning it's not connected
			# to any production entities asset, sequence etc), we will create the
			# corresponding studio task if it doesn't exist.
			# For production activities, QClock only supports adding timelogs to tasks
			# that already exist, though this may change in the future
			self._log.nag('No tasks passed - calling create_studio_tasks')
			tasks = [self.create_studio_tasks(taskgroup, tasks)]
		else:
			# ugly hacking necessitated by ugly column naming - fix later
			self._log.nag('Tasks passed from caller resolve the suckers')
			from qshot.sql.model import Task

			_task_ids = [ts['tt_id'] for ts in tasks]
			if qshot.REST:
				tasks = qshot._api_request('qclock/find', {
					"filters": [
						["id", "is", _task_ids]
					],
					"type": "Task"
				}) # type: ignore
			else:
				tasks = Task.find(Task.id.in_(_task_ids))
			LOG.debug('Using tasks %s' % tasks)

		taskworks, params = [], {}
		for task in tasks:
			params = {
				'user': qshot._entity_hash(self.context.user),
				'task': qshot._entity_hash(task),
				'date': self.date.strftime('%Y-%m-%d'),
				'taskgroup': {
					'entity_type': 'TaskGroup',
					'id': taskgroup.tgrp_id,
					'code': taskgroup.tgrp_code,
					'projectname': taskgroup.tgrp_project_code
				}
			}
			if not qshot.REST: # FUCK me
				params["taskgroup_id"] = taskgroup.tgrp_id

				try:
					params['_taskgroup_data'] = {
						k: taskgroup._data[k] for k in [
							'id', 'tg_code', 'tdef_code', 'category', 'label', 'number',
						]
					}
				except Exception as err:
					params['_taskgroup_data'] = 'ERROR: ' + repr(err)

			# Fetch or create TaskWork entries for given tasks
			self._log.nag('Doing task: %s' % pprint.pformat(task))
			if qshot.REST: # use the intewebz
				self._log.debug('Create TaskGroup on the internetz')
				result = qshot._api_request('qclock/find_or_create_taskwork', params)
			else: # Use direct db connection
				self._log.debug('Create TaskGroup directly')
				from .api import write
				result = write.find_or_create_taskwork(**params)
			taskworks.append(result)

		count = len(tasks)
		self._log.debug(
			'Finished creating %i TaskWork entr%s' % (count, 'y' if count==1 else 'ies')
		)
		self._log.debug('/END app.add_taskgroup')
		print(pprint.pformat(taskworks))

		params['taskwork'] = qshot._entity_hash(taskworks)
		self.window.somethingHappened.emit(events.added_taskgroup,  params)

		self.refresh_context(
			why=const.ADD_WEEKVIEW_ACTIVITY, qclock_entries=True
		)
		return taskworks

	def _check_taskgroup_ended(self, activity): # type: (datatypes.TaskGroupDataData) -> bool
		# type: (tp.TaskGroupDataData) -> bool
		if activity and activity.tgrp_ended:
			self.window.showError(
				"TaskGroup (prosjektlinje) '%s' has ended. \nPlease talk"
				" to Linje if you believe this is wrong."
				% activity.tgrp_code.capitalize()
			)
			return True
		return False

	def create_studio_tasks(self, taskgroup, tasks):
		# type: (datatypes.TaskGroupDataData, list[datatypes.ActivityPanelTask]) -> dict
		"""
		Actually creates either studio or project tasks - meaning tasks that
		aren't linked to any production entities (Asset, Sequence, Shot).
		Project tasks are linked to normal QShot projects, whereas studio tasks are
		linked to various back orifice projects.
		"""
		params = {
			'user':      self.context.user,
			#'taskgroup': taskgroup.tgrp_id,
			#'project':   taskgroup.tgrp_project_id
			'taskgroup':   {'entity_type': 'TaskGroup', 'code': taskgroup.tgrp_code, 'id': taskgroup.tgrp_id},
			'project':     {'entity_type': 'Project', 'code': taskgroup.tgrp_project_code, 'id': taskgroup.tgrp_project_id},
		}
		def miserableFailure(text):
			from qshot.qt.widgets.dialogs import TextDialog2
			TextDialog2(
				self.window,
				title='Miserable Failure',
				text = text
			).exec_()

		if qshot.REST:
			result = qshot._api_request('qclock/create_studio_task', **params)
		else:
			result = create_studio_task(
				error_callback=miserableFailure, **params
			)
		return result

	def set_task_status(self, taskworks, status): # type: (list[tp.QClockRow], str) -> None
		"""Set status on the task that is linked to given TaskWorks"""

		task_ids = [tw.qr_task['id'] for tw in taskworks]
		tasks = qshot_api.find('Task', id=task_ids, map_entity=True)
		for ts in tasks:
			ts.setattr('status', status)
		tasks[0].commit()
		self.refresh_context(why='set_task_status', tasks=True)

	def copy_previous_week(self):
		assert const.COPY_PREVIOUS_WEEK # navigation helper
		params = {
			'user': self.context.user['id'],
			'week': self.context.week,
			'year': self.context.date.year
		}

		if qshot.REST:
			result = qshot._api_request('qclock/copy_previous_week', params)
		else:
			result = api_taskwork.copy_previous_week(**params)

		if result['new']:
			self.refresh_context(why='copied previous week', qclock_entries=True)
		if self._running_gui:
			message_text = ''
			if result['ended']:
				ended = [
					'{category}/{label}'.format(**qclockrow.qr_taskgroup)
					for qclockrow in result['ended']
				]
				message_text = (
					'Could not copy some tasks. The corresponding\n'
					'Activit{ies} {has} been locked:\n   {activities}'.format(
						ies='y' if len(ended)==1 else 'ies',
						has='has' if len(ended)==1 else 'have',
						activities='\n   '.join(ended),
					)
				)
				self.show_warning('Closed activities', message_text)

			elif (result['new'], result['exist'])==(None, None):
				self.show_warning('Nothing found')

			elif not result['new']:
				self.window.showPopupMessage('All activities have already been added')

			else:
				self.window.showPopupMessage(
					'Added %i activit%s'
					% (len(result['new']), 'y' if len(result['new'])==1 else 'ies')
				)
		self.window.somethingHappened.emit(events.copied_previous_week, result)
		return result['new'] + result['exist']

	def delete_qclock_rows(self, rows):
		# type: (list[tp.QClockRow]) -> None
		none_zero, ids = [], []

		for row in rows:
			for daystr in row.qr_days.keys():
				day = row.qr_days[daystr] # type: tp.TaskWorkEntry | dict
				if not day.get('placeholder'):
					ids.append(day.tw_id)
					if day.tw_hours:
						none_zero.append(row.qr_taskgroup['id'])
		if none_zero:
			count = len(set(none_zero))
			self.window.showWarning(
				"{count} {entries} {has} hours added. Please remove any hours first.".format(
					count=count,
					entries='row' if count==1 else 'rows',
					has='has' if count==1 else 'have',
				)
			)
			return
		else:
			if not self.window.showQuestion('You sure about this?'):
				return
		if ids:
			if qshot.REST:
				qshot.request('qclock/retire', {'entity_type': 'TaskWork', 'ids': ids})
			else:
				qshot_api.retire('TaskWork', ids)
		self.window.somethingHappened.emit(events.retired_taskworks, ids)
		self.refresh_context(why=events.retired_taskworks, qclock_entries=True)

	def zero_rows(self, rows): # type: (list[tp.QClockRow]) -> None
		_assert_running_gui(self)
		for row in rows:
			for daystr, daydata in row.qr_days.items():
				if not daydata.get('placeholder'):
					self.save_taskwork(
						what='hours', daystr=daystr, value=0, rows=[row]
					)
					self.window.newGui.grid.VIEW.repaint()

	def batch_set_value(
		    self,
		    rows, # type: list[tp.QClockRow]
		    day, # type: tp.TaskWorkEntry | tp.DayPlaceHolder
		    gui=False
		):
		"""Display the Batch Edit dialog"""
		# type: (...) -> None
		_assert_running_gui(self)
		from .gui.widgets import BatchSetValue

		self._batchDialog = BatchSetValue(self.window, self, rows, day)
		self._batchDialog.goForItBaby.connect(
			lambda operation, value: self._do__batch_set_value(
				rows, day, operation, value
			)
		)
		self._batchDialog.exec_()

	def _do__batch_set_value(
		    self,
		    rows, # type: list[tp.QClockRow]
		    day, # type: tp.TaskWorkEntry | tp.DayPlaceHolder
		    operation, # type: str
		    value # type: float
		):
		"""Batch apply value to multiple rows. Usually called when user saves in the Batch Edit dialog"""
		# type: (...) -> None
		# FixMe: Warning when updating locked activities
		if operation=='divide':
			value = value / len(rows)
		self.save_taskwork(what='hours', daystr='mon', value=value, rows=rows)
		self.window.newGui.grid.VIEW.repaint()

	def _show_flex_hours(self, kwargs):
		self.update_context('flex_hours', kwargs['response']['balance'])

	if qshot._NAVIGATION_HELPER:
		def ____GUI_MESSAGES_____________________________________________(self):
			pass

	def show_message(self, text='', timeout=2000):
		"""
		Shows given text in a popup box when running in gui (not a QmessageBox!),
		or just prints the message text if running headless."""
		if self._running_gui:
			self.window.showPopup(text, timeout=timeout, parent=self.window.header)
		else:
			print(text)

	def show_error(self, text, dialog_title=''):
		if self._running_gui:
			self.window._showMessagebox('error', dialog_title, text)
		else:
			raise Exception(text)

	def show_warning(self, text='', dialog_title='', none_gui='warn'):
		if self._running_gui:
			self.window._showMessagebox('warn', dialog_title, text)
			print('WARNING: ' + text)
		else:
			if none_gui=='raise':
				raise RuntimeError(text)
			else:
				self._log.warn(text)
				print('WARNING: ' + text)

	# ..................................................................................

	if 0:
		def ____SAVE_____________________________________________________________(self): # noqa
			pass


	def save_taskwork(self, what, value, daystr, rows):
		# type: (str, float|str, str, list[tp.QClockRow]) -> None
		"""
		Various checks, validations, and actions to perform the edit
		operation, including communicating with the database or REST API,
		handling errors, triggering sync operations, and refreshing the UI. This
		is a disgusting load of shit screaming fora refactor.
		"""
		# eg ('hours', 2.0, 'mon', [<QClockRow 'kutoppen3 / Tester / TESTER/DELIVERIES - Jo (2023-08-28)'>])
##		self.context = self.context  # hack
		user = self.context.user
		if not user or user['code'] == 'unknown_user':
			raise Exception('Unknown user')

		row = rows[0]
		#self._log.debug(u'[tw save] %s changed to %s on %s' % (what, value, daystr))

		# The activity/day we're actually syncing
		dayEntry = row.qr_days[daystr]  # type: tp.TaskWorkEntry
		_debug_day = dayEntry.__dict__  # type: ignore

		if not dayEntry['activity']:
			# Error if missing TaskGroup
			msg = 'This timelog entry has no connected activity. Please tell pipe!'
			self.show_error(msg)
			LOG.error('[tw save]' + msg)
			return

		if dayEntry[_.tw_status] in ('chk', 'apr'):
			# Error if missing TaskGroup
			msg = (
				'Cannot change hours with status Review or Approved.'
				'\nAsk your production manager or line producer if you really need to!'
			)
			self.app.show_error(msg)
			LOG.error('[tw save]' + msg)
			return

		if not dayEntry['tw_project']['tb']:
			msg = 'Project has not been added to TidsBanken. Please tell your supervisor!'
			LOG.warn('[tw save]' + msg)
			self.show_error('Annoying Error', msg)
			return

		params, work = self._do_save_taskwork(what, user, value, rows, daystr, row)
		self._after_save_taskwork(rows, what, daystr, value, params, work)

	def _do_save_taskwork(self, what, user, value, rows, daystr, row):
		# Args that will be passed to QClock api for saving the TaskWork
		params = {
			'what':      what,
			'user':      qshot._entity_hash(user or self.context.user['id']),
			'value':     value,
			'task':      qshot._entity_hash(rows[0].qr_task),
			'date':      rows[0].qr_days[daystr].tw_date.strftime('%Y-%m-%d'),
			'taskgroup': row.qr_taskgroup['id']
		}

		if qshot.REST:
			# Send a request to save using REST API
			work = qshot.request('qclock/save_taskworks', params)
		else:
			# Save directly to database
			work = write.save_taskworks(**params)
		return params, work

	def _after_save_taskwork(self, rows, what, daystr, value, params, work):
		if work:
			# HAPPY
			LOG.debug('[tw save] Saved %i' % work['id'])

			self.window.somethingHappened.emit(
				events.saved_taskworks, {'params': params, 'taskwork': work}
			)
			# Tell QApi to run TidsBanken sync
			self.tidsbanken._trigger_tidsbanken_sync(params)
		else:
			# DISAPPOINTED
			LOG.critical('[tw save] Not happy... NOT happy at ALL!')
			# Show a popup message indicating that something went wrong
			self.window.showPopup(
				'Something went wrong...', timeout=3000, parent=self.window.header
			)
			# Refresh the context - in this case we will actually
			# reload data to make sure it's in sync with db
			self.app.refresh_context(why='Shit got sick', tasks=True)

		# Show a popup message telling how things went
		if rows[0].qr_data_type in ('Asset Tasks', 'Sequence Tasks'):
			message = u"Saved '{qr_projectname} / {qr_task[code]}'".format(**rows[0])
		else:
			message = (
				u"Saved '{qr_projectname} / {qr_taskgroup_label}'".format(**rows[0])
			)
		self.window.showPopup(message, timeout=3000, parent=self.window.header)

		# Refresh the grid after saving the task work
		self._refresh_grid_after_save(what, daystr, value, rows)

		# Used to refresh flexhours here after each edit, but it may cause Qt crashes
		# if another edit widget is currently active in the grid
		## self.tidsbanken._refresh_user_flex_hours(self.context.user, self.context.week)

	def _refresh_grid_after_save(self, what, daystr, value, rows):
		# Inject changed values directly into the context data
		changed_row_ids = [x['id'] for x in rows]
		for i, row in enumerate(self.context.qclock_entries):
			if row['id'] in changed_row_ids:
				taskweekrow = self.context.qclock_entries[i] # type: QClockRow
				day_entry = taskweekrow.qr_days[daystr] # type: TaskWorkEntry

				if day_entry.get('placeholder'):
					# Hack - this is the first time current entry is edited boom boom
					self._log.info('New entry - force context reload')
					self.refresh_context(
						why='refresh_grid_after_save', qclock_entries=True
					)
					return
				self._log.debug(
					'[tw save] Set %s on %s for %s'
					% (what, daystr.capitalize(), taskweekrow)
				)
				if what=='hours':
					day_entry.tw_hours = value
				if what=='comment':
					day_entry.tw_comment = value
		self.push_context()


class TidsBanken(object):
	"""
	Bucketfull of evil hacks. I fuckin hate this
	"""
	_log = loggers.getLogger(__name__ + '.TidsBanken')

	def __init__(self, app, window): # type: (QClock, win.QClockWindow) -> None
		self.app = app # type: QClock
		self.window = window # type: win.QClockWindow

	def _trigger_tidsbanken_sync(self, params):
		# type: (dict) -> None
		if self.app._request_thread:
			self.app._request_thread.add_request(
				'trigger-tidsbanken-sync', params.copy()
			)

	def fetch_flex_1(self):
		# I can no longer remember how this works (but it does) and don't really
		#want to know. Just moved it here from app.set_context() to avoid making
		# that method way too long and confusing
		app = self.app
		update_flex = False
		previous_user = (
			app._previous_context.user if app._previous_context else None
		)
		if app.user and (not previous_user or app.user != previous_user):
			update_flex = True
		elif app._previous_context and app.week != app._previous_context.week:
			update_flex = True

		if app.user and (not previous_user or app.user != previous_user):
			update_flex = True
		if update_flex:
			self._refresh_user_flex_hours(app.user, app.date)
		return update_flex

	def fetch_flex_2(self, updating, data):
		if updating:
			data['flex_hours'] = None
		if self.app._previous_context:
			# Flex hours are fetched by a separate thread, and are carried over between each new context
			# fixme, clear on user change
			data['flex_hours'] = self.app._previous_context.flex_hours
		else:
			data['flex_hours'] = None

	def _refresh_user_flex_hours(self, user, date_or_week):
		# type: (dict, dt.date | int) -> None
		if isinstance(date_or_week, int):
			week = date_or_week
			year = dt.date.today().year
		else:
			week = date_or_week.isocalendar()[1]
			year = date_or_week.year

		last_day_in_week = h.days_in_week(year, week)[1]
		if self.app._request_thread:
			if not user['tb']:
				print('No tb set on user', user)
				self.app.update_context('flex_hours', -1)
			else:
				self.app._request_thread.add_request(
					'refresh_user_flexi_hours',
					{'user_tb': user['tb'], 'date': last_day_in_week}
				)

	def _refresh_grid_after_save(self, what, daystr, value, rows):
		self.context = self.app.context # hack
		if config.RELOAD_AFTER_SAVE:
			##datatype_changed = rows[0]['source']
			self.refresh_context(why='RELOAD_AFTER_SAVE', tasks=True)
		else:
			# We used to do a full refresh (see above) but it's much too slow,
			# so we need to inject changed values directly into the context data
			# self.update_context(what, user, day, value, rows)
			changed_row_ids = [x['id'] for x in rows]
			for i, row in enumerate(self.context.qclock_entries):
				if row['id'] in changed_row_ids:
					taskweekrow = self.context.qclock_entries[i] # type: tp.QClockRow
					day_entry = taskweekrow.qr_days[daystr] # type: tp.TaskWorkEntry

					if day_entry.get('placeholder'):
						# Hack - this is the first time current entry is edited boom boom
						self._log.info('New entry - force context reload')
						self.refresh_context(
							why='refresh_grid_after_save', qclock_entries=True
						)
						return
					self._log.debug(
						'[tw save] Set %s on %s for %s'
						% (what, daystr.capitalize(), taskweekrow)
					)
					if what=='hours':
						day_entry.tw_hours = value
					if what=='comment':
						day_entry.tw_comment = value
			self.push_context()

	def push_context(self):
		self.app.push_context()

	def report_message(self, *args, **kwargs):
		self.app.report_message(*args, **kwargs)

	def refresh_context(self, *args, **kwargs):
		self.app.refresh_context(*args, **kwargs)


class Context(object):
	_count = 0

	def __init__(
		    self,
		    week,                  # type: int
		    date,                  # type: dt.datetime
		    user,                  # type: dict | qshot.api.UserEntity
		    qclock_entries = None, # type: list[QClockRow] | None
		    tasks = None,          # type: list[datatypes.ActivityPanelTask] | None
		    user_tasks = None,     # type: list[dict] | None
		    recent_tasks = None,   # type: list[dict] | None
		    flex_hours = None
		):
		"""
		Holds contextual information for the QClock app, such as current week, date, user,
		taskworks, tasks, and other relevant information.
		"""
		# self._context_created = dt.datetime.now()
##		self._date = None # type: dt.datetime # type: ignore
		self.user = user
		self.qclock_entries = qclock_entries
		if tasks or user_tasks or recent_tasks:
			qshot.RAISE_HELL('yeah okay then')
		self.tasks = tasks
		self.user_tasks = user_tasks
		self.recent_tasks = recent_tasks
		self.week = week
		self.flex_hours = flex_hours
		self.__class__._count += 1

		week_start = h.days_in_week(date.year, week)[0]
		date_range = [week_start + dt.timedelta(days=d) for d in range2(7)]
		self._ddates = date_range # set by property setter rest of the time
		#self.__dict__['_dates'] = date_range

		# `date` may be passed explicitely, for example when loading a week where
		# the month changes in the middle AND we want to ensure that any new
		# activities end up in the correct month. If not, set it to the first day in week
		# - or to the current date if it falls within given timerange
		if date:
			self._date = date
		elif dt.date.today() >= self._dates[0] <= self._date[-1]:
			self._date = dt.date.today()
		else:
			self._date = date or week_start

		if date:
			self.date = date
		elif dt.date.today() >= self._dates[0] <= self._date[-1]:
			self.date = dt.date.today()
		else:
			self.date = self._dates[0]


	def __str__(self):
		text = '{name} - {date} - {count} tasks'.format(
			name = self.user['shortname'].encode(errors='replace'),
			date = self.date.strftime('%A, %b %d'),
			count = len(self.tasks)
		)
		return text

	def __repr__(self):
		return '<Context %i %s at %s>' % (
			self._count, self.__str__(), hex(int(id(self)))
		)

	def __getitem__(self, key):
		if key=='date':
			return self._date
		if key=='_dates':
			return self._ddates
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def simplified_data(self):
		data = {
			'date': self.date.strftime('%Y-%m-%d'),
			'daterange': [
				self._dates[0].strftime('%Y-%m-%d'),
				self._dates[-1].strftime('%Y-%m-%d')
			],
			'week': self.week,
			'user': '{shortname}/{id}'.format(**self.user),
			'flex_hours': self.flex_hours,
			'qclock_entries': [
				u'{code}/{id}'.format(**x.__dict__).replace('\n', ' ')
				for x in self.qclock_entries
				],
			#'tasks': ['{code}/{id}'.format(**x.__dict__) for x in context.tasks],
			#'recent_tasks': ['{code}/{id}'.format(**x.__dict__) for x in context.recent_tasks],
			#'user_tasks': ['{code}/{id}'.format(**x.__dict__) for x in context.user_tasks],
		}
		return data

	# Setter and getter properties - to make it easier to track when exactly changes are made
	@property
	def date(self):
		return self._date

	@date.setter
	def date(self, date):
		self._date = date

	@property
	def _dates(self):
		return self._ddates

	@_dates.setter
	def _dates(self, dates):
		self._ddates = dates
		if not self._date or self._date < dates[0] > dates[-1]:
			self.date = dates[0]


def get_app(widget, require_app=True):
	i = 0
	while 1:
		app = getattr(widget, 'app', None)
		if app: # and isinstance(app, QClock):
			return app
		widget = widget.parent()
		if widget is None:
			if require_app:
				raise RuntimeError('Could not get app from parent')
			return None

		i += 1
		if i==100:
			if require_app:
				raise RuntimeError('Could not get app from parent')
			else:
				return None


def _argparser():
	# Experimental
	def remove_argument(parser, arg):
		for action in parser._actions:
			opts = action.option_strings
			if (opts and opts[0]==arg) or action.dest==arg:
				parser._remove_action(action)
				break

		for action in parser._action_groups:
			for group_action in action._group_actions:
				if group_action.dest==arg:
					action._group_actions.remove(group_action)
					return

	import _qshot_bootstrap

	parser = _qshot_bootstrap.global_argparse([
		'gui', 'database', 'logging', 'debug'
	])
	parser.add_argument('-user', type=str)
	parser.add_argument('-date', type=str)

	[remove_argument(parser, arg) for arg in ('page', 'entity')]
	return parser


def _assert_running_gui(app):
	if not app._running_gui:
		raise RuntimeError('Not running in gui')
	return True


def show_qclock_window(
	    parent = None,
	    user = '',      # type: User | UserEntity | dict | int | str | None
	    date = None,    # type: dt.datetime | None
	    week = None,    # type: int | None
	    filters = None, # type: list | dict | None
	    parent_app = None, # type: app_2022.CoreApp
	    attach_errorlogger = True,
	    report_exceptions = _qshot_bootstrap.ERRORLOGGER,
	    exec_ = True,
	    show = True
	):
	"""
	Initializes and displays the QClock window. Handles the complete setup
	of the QClock app and window, including the creation of the window, the
	application, connections to signals, debugging hotkeys, and more. It also
	handles the initialization and starting of the api request thread.

	Args:
	parent: The parent widget to which the QClock window belongs, if any.
	attach_errorlogger: Logger to attach for handling errors.
	report_exceptions: Logger to use for reporting exceptions.
	exec_ (bool): Whether to execute the application. Default is True.
	show (bool): Whether to show the window. Default is True.

	`user`, `date`, `week` and `filters` arguments are not fully supported

	Returns the QClock application and Qt window.
	"""
	from  .gui import window as qclock_window
	tm = time.time()
	from qshot.qt import QtGui
	from qshot.qt import style
	from .gui import window as qclock_window

	if not parent:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		if qshot._MAC:
			import qshot.icons2 as qicons
			qapp.setWindowIcon(qicons.launcher.clock.QIcon)

	if parent is None:
		# Ignore sys.argv if QClock is parented to another gui (usually QShot window),
		args = _argparser().parse_args().__dict__ # experimental
	else:
		args = {}
	args.update({'user': user, 'date': date, 'week': week})

	qclock_app = QClock(
		report_exceptions = report_exceptions,
		attach_errorlogger = attach_errorlogger,
		running_gui = True,
		parent_app = parent_app,
		**args
	)

	if not parent:
		style.applyQshotStyle()

	window = qclock_window.QClockWindow(parent, qclock_app)
	window.app = qclock_app
	qclock_app.window = window
	window.dateChangedSignal.connect(
		lambda x: qclock_app._set_qclock_context(why='window.dateChangedSignal', date=x)
	)
	window.userChangedSignal.connect(
		lambda x: qclock_app.set_user(x)#(why='window.userChangedSignal', user=x)
	)
	window.resize(900, 700)

	# Create a thread for sending requests. Parent it to window and make it accessible to app
	qclock_app._request_thread = RequestThread(window)

	def _sent_request(operation, response, params, time):
		qclock_app.message_from_child('sentRequest', locals())

	qclock_app._request_thread.sentRequest.connect(_sent_request)

	qclock_app._request_thread.failRequest.connect(
		lambda op, exc, args, tm: qclock_app.message_from_child(
			'failRequest', {'operation': op, 'exception': exc, 'params': args, 'time': tm}
		)
	)
	qclock_app._request_thread.start()

	if filters:
		window.load(filters)

	from qshot.lib.qdebug import widgets
	widgets.make_debug_hotkeys(window)

	if show:
		window.show()

	qclock_app._set_qclock_context(why='Initial load') # force loading gui with current date/user

	if 'dev' not in __file__.lower():
		qshot.report_message(
			'Started QClock', 'info',
			extra_data={
				'user':   qshot.USERNAME,
				'qshot':  qshot.__version__,
				'qclock': '%s.%s' % (__version__, __minor_version__),
				'python': sys.version.split(' ')[0],
			}
		)

	print('Started QClock in {:.1f} seconds'.format(time.time() - tm))
	print('Total time: {:.1f} seconds'.format(time.time() - _total_time))

	from qshot.startup import save_hostinfo
	save_hostinfo(window, set_qclock=True)

	if not parent and exec_:
		qapp.exec_() # type: ignore
	return qclock_app, window
