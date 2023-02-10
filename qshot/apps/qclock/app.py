# -*- coding: utf-8 -*-

## This disables all FUCKING ANNOYING PyLance warnings about various
## perceived errors related to argument types. Why? Because getting
## everything to look correct to PyLance is more work than porting Qshot
## from Python 2 to Python 3, and in 15 years of programming Python,
## I have NEVER found wrong argument types to be a big problem
## It also disables messages about Qt modules, thank you Lord
# pyright: reportGeneralTypeIssues=false

# TODO:
# Retire TaskWork when retiring task

from __future__ import print_function, absolute_import, division
from qshot.qsix import basestring, unicode, range2, reload
import six

import os, sys, time
import datetime as dt
import imp


if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	_here = os.path.dirname(__file__)
	if _here == '':
		_here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)
	module = imp.find_module('startup', [_x])
	imp.load_module('startup', *module).startup()

	import qshot
	import qshot.apps.qclock_beta # type: ignore # pyw files can't be imported on Linux, but work fine on Windows
	qshot._SHOW_OLD_QCLOCK_PAGE = False
	qshot._SHOW_NEW_QCLOCK_PAGE = True
	_x = qshot.apps.qclock_beta._showSplashScreen()
	qshot.apps.qclock_beta.run()
	sys.exit(1)

_total_time = time.time()

import qshot
qshot._RUNNING_QCLOCK = True
qshot._QCLOCK_VERSION = 3
qshot._DEPRECATE_QORE = True

import qshot.api
import qshot.lib.helpers as h
try:
	from qshot.qt import QtGui # type: ignore
	from qshot.qt import QtCore # type: ignore
	from qshot.qt import Qt # type: ignore
	import qshot.lib.helpers as h
except ImportError:
	try:
		from PySide2 import QtWidgets as QtGui
	except:
		QtGui = None
from . import config
from . import __version__, __minor_version__

if qshot._SHOW_OLD_QCLOCK_PAGE:
	from .api import api_old as api
else:
	from . import api
from .config import constants as const
from qshot import loggers
LOG = loggers.getLogger(__name__)



class QClock(object):
	"""The main app"""
	_name = 'QClock'
	_version = __version__
	_minor_version = __minor_version__
	_log = loggers.getLogger(__name__ + '.QClock')

	def __init__(self, user=None, date=None, week=None,
				 report_exceptions=True, running_gui=False, **swallow):
		self._id = (self._name, self._version)
		self._version_str = '%s %s-beta%s' % (self._name, self._version,
											  self._minor_version)
		self._running_gui = running_gui
		# Setup logging to RollBar
		# FixMe> Make child apps inherit from main app (QClock > ActivityApp)
		from qshot.lib.qdebug import Reporter
		self.reporter = Reporter(project = self._name.lower(),
								 environment = '%s-b%s' % (self._version,
														   self._minor_version))

		if report_exceptions:
			self.reporter.attach_rollbar(raise_exceptions=True)

		self._children = []

		if config.SUBSCRIBE:
			self._subscribers = []

		if isinstance(date, basestring):
			self.date = dt.datetime.strptime(date, '%Y-%m-%d') # type: ignore
		else:
			self.date =  dt.date.today()
		self.week = week or self.date.isocalendar()[1]
		self.hide_empty = None

		if user:
			user_record = qshot.api.resolve_user(user)
		else:
			try:
				user_record = qshot.LoggedInUser.data
			except:
				user_record = {}
		self.user = qshot._entity_hash(user_record)

		self.context = None # type: Context
		#if 1:
		#	self.context = Context()#1, dt.datetime.now(), 1, 1, 1, 1, 1, 1) # type: ignore # empty placeholder just so that PyLance will shut the fuck up

		self.window = None # type: qshot.apps.qclock.gui.window.QClockWindow2
		self.logged_in_user = qshot.startup.LoggedInUser.user._HASH

		self.api = api.Api(self.report_message)

		# Compatibility hacks
		self.app_id = self._id
		self.preferences2018 = None
		self.global_config = qshot.sdict(app_id=self._id,
										 preferences2018 = None,
										 savedQsettings = {'qgrid': {}})

		self.report_message('Started QClock %s-alpha%s' % (self._version, self._minor_version),
							level = 'debug',
							payload_data={'file': __file__})

	def set_context(self, date=None, user=None, week=None, force=False,
					tasks=None, activities=None, qclock_entries=None,
					recent_tasks=None, user_tasks=None):
		"""
		Sets the context for the QClock object, including the current date,
		user, week, tasks, and activities. The ``force`` parameter specifies
		whether the context should be updated even if the current date and user
		are the same as before. The ``tasks``, ``activities``, ``qclock_entries``,
		``recent_tasks``, and ``user_tasks`` parameters specify the data for these
		fields and will be used instead of fetching the data from other sources
		if they are provided.
		""" # ai doc

		tm = time.time()

		if config.SUBSCRIBE:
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

		self.user = user or self.user
		self.syncer = CallbackHell(self, self.api, self.window)

		data = {
		    'date': self.date,
		    'user': self.user,
		    'week': self.week,
			'qclock_entries': qclock_entries,
		    'activities': activities,
		    'tasks': tasks
		}

		# Fetch data from QCore and/or Qshot database if the relevant context
		# values have changed. These are expensive operations, so we can't do
		# it on every context change
		if not force and (not self.context
						  or self.context.date != self.date
						  or self.context.user != self.user):
			force = True
		if qshot._SHOW_NEW_QCLOCK_PAGE and (force or qclock_entries is None):
			data['qclock_entries'] = \
				self.api.get_weekview_entries(self.user, self.week, self.hide_empty)

		if qshot._SHOW_OLD_QCLOCK_PAGE:
			if force or activities is None:
				data['activities'] = self.api.get_activitity_hours(None, self.user,
																   date=self.date)

			if force or tasks is None:
				data['tasks'] = self.api.get_task_hours(user=self.user,
														date=self.date)

			if not self.context or self.user != self.context.user: # or force?
				data['recent_tasks'] = self.api.get_recent_tasks(self.user['id'])
				data['user_tasks'] = self.api.get_user_tasks(self.user['id'])
			else:
				data['recent_tasks'] = self.context.recent_tasks
				data['user_tasks'] = self.context.user_tasks
		if 1:
			data.update({'activities': [], 'tasks': [],
						 'recent_tasks': [], 'user_tasks': []})

		wrongness = [k for k,v in data.items() if v is None]
		if wrongness:
			if wrongness==['qclock_entries'] and not qshot._SHOW_NEW_QCLOCK_PAGE:
				pass
			else:
				raise Exception('Missing data for %s' % ', '.join(wrongness))
		self.context = Context(week           = data['week'],
							   date           = data['date'],
							   user           = data['user'],
							   qclock_entries = data['qclock_entries'], # type: ignore
							   activities     = data['activities'],
							   tasks          = data['tasks'],
							   user_tasks     = data['user_tasks'],
							   recent_tasks   = data['recent_tasks'])
		self.ctx = self.context
		msg = (u'Set Context `{}` in {:.1f} seconds'
			   .format(self.context, time.time()-tm))
		self._log.info(msg)
		self.push_context()

	def refresh_context(self, activities=False, tasks=False, qclock_entries=False,
						user_tasks=False, recent_tasks=False):
		LOG.debug('refresh_context actv: {activities}, tasks: {tasks}, qclock: {qclock_entries},'
				  ' usrtasks: {user_tasks}, recent:{recent_tasks}'
				  .format(**locals()))
		tm = time.time()
		if activities or tasks:
			qclock_entries = True
		data = {
			'qclock_entries' : None if qclock_entries else self.context.qclock_entries,
			'activities'     : None if activities     else self.context.activities,
			'tasks'          : None if tasks          else self.context.tasks
		}
		self.set_context(**data)
		self._log.debug('Refreshed context in {:.1f} seconds'.format(time.time()-tm))

	def push_context(self):
		"""
		Each time context changes, we iter through all child objects that have
		registered themselves with the app by calling app.connect().
		Any object that has a method named either ``contextChanged`` or
		``context_changed`` are called with the context. It is then up to each
		individual widget to update itself with the relevant data
		"""
		self._log.debug('Push context `%s`' % self.context)
		for child in self._children:
			func = getattr(child, 'contextChanged', getattr(child, 'context_changed', None))
			if func:
				blocked = None
				if hasattr(child, 'blockSignals'):
					# For Qt widgets, we need to avoid infinite signal loops
					# by blocking signals on it before calling ``contextChanged``.
					# In cases where we do want the child's signals to be emitted,
					# that needs to be handled in the child's method.
					blocked = child.signalsBlocked()
					child.blockSignals(True)

				# Call the contextChanged/context_changed method
				try:
					func(self.context)
				except Exception as err:
					if 'dev' in __file__:
						func(self.context)
					print('CONTEXT FAIL: ' + repr(err))

				if blocked is not None:
					# Restore signals where applicable
					child.blockSignals(blocked)
		if config.SUBSCRIBE:
			self._push_to_subscribers()

	if config.SUBSCRIBE:
		def _push_to_subscribers(self):
			for child, properties in self._subscribers:
				if not properties:
					continue
				if isinstance(properties, basestring):
					properties = [properties]
				data = {}
				for prop in properties:
					if (not self._previous_context
						or self.context[prop] != self._previous_context[prop]):
						data[prop] = self.context[prop]
				if data:
					if hasattr(child, 'blockSignals'):
						blocked = child.signalsBlocked()
						child.blockSignals(True)
					else:
						blocked = None

					data['_pushed'] = dt.datetime.now()

					child.propsChanged(data)

					if blocked is not None:
						child.blockSignals(blocked)

	def connect(self, child):
		if child not in self._children:
			self._log.debug('Connected child %s to app' % child)
			self._children.append(child)
		return self
	_app_connect = lambda slf, *x: slf.connect(*x)

	def register_widget(self, objectName, widget, *x, **xx):
		"""
		Same as ``App.connect()``. Provided for backwards compatibility with
		widgets that also need to work with the Qshot version of this class"""
		self._app_connect(widget)

	if config.SUBSCRIBE:
		def subscribe(self, widget, keys):
			if isinstance(keys, basestring):
				keys = [keys]
			self._subscribers.append((widget, keys))

	def message_from_child(self, action, *args, **kwargs):
		"""
		Lazy ass alternative to passing signals from a widget all the
		way up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place.
		"""
		self._log.debug(action)
		if args:
			assert len(args)==1
			assert isinstance(args[0], dict)
			assert not kwargs
			kwargs = args[0]

		if action=='killQore':
			qshot._DEPRECATE_QORE = kwargs['kill']
			self.refresh_context(tasks=True, activities=True)
			return

		if action in (const.POPUP_COMMENT_CHANGED,
					  const.EDIT_WEEKVIEW,
					  const.FORM_SAVED):

			row = args[0]['rows'][0]

			daystr = args[0]['column']
			value = args[0]['value']

			if row['source']=='qore' and row['days'][daystr].get('placeholder'):
				if qshot._DEPRECATE_QORE:
					qshot.RAISE_HELL('bitch')
				# Auto create new activity for new month when user has edited one of the days in that new month in gui
				if not value:
					return
				else:
					self.add_weekview_activity_PLEASE_KILL_ME_NOW(daystr, row)
					self.refresh_context(activities=True)
					row = [x for x in self.context.qclock_entries if row['id']==x['id']][0]

			if row['source']=='qore' and qshot._DEPRECATE_QORE:
				self.refresh_context(activities=True)
			else:
				self.syncer._weekview_edited(what = args[0].get('what', 'hours'),
										 daystr = daystr,
										 value = args[0]['value'],
										 rows = [row])

		elif action==const.WEEK_CHANGED:
			if kwargs['week'] != self.week:
				self.set_context(week=kwargs['week'], force=True)

		elif action==const.HIDE_EMPTY_CHANGED:
			self.hide_empty = kwargs['hide_empty']
			self.refresh_context(qclock_entries=True)

		elif action==const.RETIRED_WORK:
			self.refresh_context(tasks=True)

		elif action==const.COPY_PREVIOUS_WEEK:
			return self.copy_previous_week()

		elif action==const.SHOW_ADD_ACTIVITIES_DIALOG:
			_assert_running_gui(self)
			self.window.showAddActivitiesDialog()

		elif action==const.ADD_WEEKVIEW_ACTIVITY:
			self.add_weekview_activity(**kwargs)

		elif action in (const.ADD_RECENT_TASK,
						const.ADD_USER_TASK):
			self.add_weekview_activity(fm_project=None, activity=None,
									   tasks=kwargs['tasks'])
			self.refresh_context(tasks = True)

		elif action=='subTabs_lazyWidgetBuilt':
			_assert_running_gui(self)
			self.window._formBuilt(**args[0])

		else:
			raise Exception('Unknown operation: %s' % action)

	something_happened = message_from_child
	execute_command = message_from_child

	def _check_activity_ended(self, activity):
		if activity and activity['ended_task']:
			self.window.showError("Activity '%s' has ended."
								  "\nPlease talk to the production department"
								  " if you believe this is wrong."
								  % activity['label'].capitalize())
			return True
		return False

	def add_weekview_activity_PLEASE_KILL_ME_NOW(self, daystr, row):
		"""
		Refactoring the previous stupid `App.add_weekview_activity()` so it doesnt
		just add at activities at beginning of week, which is usless for weeks
		where the month changes in the middle of the week"""
		qshot.RAISE_HELL('qore hate')
		if self._check_activity_ended(row['activity']):
			return

		if daystr:
			date = row['days'][daystr]['date']
		elif self.context.week==dt.date.today().isocalendar()[1]:
			# Context is current week, so just create a TaskWork entry for today
			date = dt.date.today()
		else:
			# Get the first day of active week
			datestr = '%i-%i-1' % (dt.date.today().year, self.context.week)
			date = dt.datetime.strptime(datestr, "%Y-%W-%w")

		from .api import qore_activities
		self._log.debug('Adding new activity')

		activity = qore_activities.add_fm_activity_hours_row(
			project = row['fm_project'],
			activity = row['activity'],
			user = self.context.user,
			year = date.year,
			month = date.month
		)
		self._log.info(u'Added %s' % activity)

	def add_weekview_activity(self, fm_project, activity, tasks):
		"""Create row for given activity in qa_hours table on current user/month

		TODO:

		* Assert that current user is allowed to add given activity.
		  I don't think this supported in Qore, so we'll need to roll our own.
		"""
		if self._check_activity_ended(activity):
			return

		# Just create activities on current day - or first day of selected week
		if self.context.week==dt.date.today().isocalendar()[1]:
			# Context is current week, so just create a TaskWork entry for today
			date = dt.date.today()
		else:
			# Get the first day of active week
			datestr = '%i-%i-1' % (dt.date.today().year, self.context.week)
			date = dt.datetime.strptime(datestr, "%Y-%W-%w")

		if tasks:
			count = len(tasks)
			self._log.debug('Start creating %i TaskWork entr%s'
					  % (count, 'y' if count==1 else 'ies'))
			assert isinstance(tasks, (list, tuple))
			for task in tasks:
				qshot.api.taskwork.find_or_create(user = self.context.user,
												  task = task, date = date)
			self._log.debug('Finished creating %i TaskWork entr%s'
							% (count, 'y' if count==1 else 'ies'))
		else:
			#raise NotImplementedError('add_weekview_activity')
			from .api import qore_activities
			self._log.debug('Adding new activity')

			qore_activities.add_fm_activity_hours_row(project = fm_project,
													  activity = activity,
													  user = self.context.user,
													  year = date.year,
													  month = date.month)
		self.refresh_context(qclock_entries=True)

	def copy_previous_week(self):
		assert const.COPY_PREVIOUS_WEEK # navigation helper
		import qshot.api.taskwork as tw

		new_entries, messages = tw.copy_previous_week(self.context.user)

		if new_entries:
			self.refresh_context(qclock_entries=True)

		message_text = ''
		if messages.get('ended'):
			ended = ['%s/%s' % ac for ac in messages['ended']]
			message_text = ('Could not copy some tasks. The corresponding\n'
							'Qore activit{ies} {has} been locked:\n   {activities}'
							).format(ies = 'y' if len(ended)==1 else 'ies',
									 has = 'has' if len(ended)==1 else 'have',
									 activities = '\n   '.join(ended))
			self.show_warning('Closed Activities', message_text)
		elif messages.get('nothing_found'):
			message_text = messages['nothing_found']
			self.show_warning('Nothing Found', message_text)
		return new_entries

	def delete_qclock_rows(self, rows):
		from qshot.qt import QtGui
		from qshot.api.retire import retire
		none_zero, ids = [], []

		for row in rows:
			for day in row['days'].values():
				if not day.get('placeholder'):
					ids.append(day['qs_taskwork_id'])
					if day['hours']:
						none_zero.append(day)
		if none_zero:
			self.show_warning("Can only delete rows when all days have zero hours",
							  none_gui='raise')
			return

		if self._running_gui:
			# Show question in gui. If not running gui, we'll just go anhead
			# and delete the rows
			reply = self.window.showMessageBox2022(
				'question', 'Delete entries',
				'Are you sure you want to delete selected rows?',
				buttons=('Yes', 'Cancel'), defaultButton='Yes'
			)
			if reply=='Cancel':
				return
		if ids:
			retire('TaskWork', ids)
		self.refresh_context(qclock_entries=True)

	def zero_rows(self, rows):
		_assert_running_gui(self)
		for row in rows:
			for daystr, daydata in row['days'].items():
				if not daydata.get('placeholder'):
					self.syncer._weekview_edited(what = 'hours',
												 daystr = daystr,
												 value = 0,
												 rows = [row])
					self.window.newGui.grid.VIEW.repaint()

	def report_message(self, msg, extra_data=None, payload_data=None,
					   level='info', prefix=''):
		payload_data = payload_data or {}
		payload_data.update({
			'version': self._version_str,
			'qclock-user': self.user.get('shortname'),
			'date': self.date.strftime('%Y-%m-%d'),
		})
		if prefix:
			msg = prefix + msg

		args = {
			'message': msg, 'level': level,
			'extra_data': extra_data,
			'payload_data': payload_data
		}
		self.reporter.report_message(**args)

	def show_message(self, text, timeout=2000):
		"""
		Shows given text in a popup box when running in gui (not a QmessageBox!),
		or just prints the message text if running headless."""
		if self._running_gui:
			self.window.showPopup(text, timeout=timeout,
								  parent=self.window.header)
		else:
			print(text)

	def show_error(self, text, dialog_title=''):
		if self._running_gui:
			self.window.showMessageBox2022('error', dialog_title, text)
		else:
			raise Exception(text)

	def show_warning(self, text='', dialog_title='', none_gui='warn'):
		if self._running_gui:
			self.window.showMessageBox2022('warn', dialog_title, text)
			print('WARNING: ' + text)
		else:
			if none_gui=='raise':
				raise RuntimeError(text)
			else:
				self._log.warn(text)
				print('WARNING: ' + text)



class CallbackHell(object):
	"""
	Bucket full of evil hacks. This will be competely refactored or
	removed once we're done with Qore"""
	_log = loggers.getLogger(__name__ + '.CallbackHell')

	def __init__(self, app, api, window):
		self.app, self.api, self.window = app, api, window

	def _weekview_edited(self, what, value, daystr, rows):
		self.context = self.app.context # hack
		user = self.context.user
		row = rows[0]
		if row['source']=='qore' and qshot._DEPRECATE_QORE:
			qshot.RAISE_HELL('qore')
		self._log.debug(u'%s %s %s' % (what, value, daystr))
		# The activity/day we're actually syncing
		current_activity = row['days'][daystr]

		if not current_activity['activity']:
			try:
				self.sync_tasks(force_error='Unknown or closed activity')
			except:
				# The above should always fail, but we need to refresh before
				# we can raise the error, in order to avoid an infinite save/fail
				# loop when call to save comes from form
				self.refresh_context(qclock_entries=True)
				six.reraise(*sys.exc_info())

		args = dict(what = what,
					user = user or self.context.user,
					day = daystr,
					value = value,
					rows = rows)
		result = self.api.save_weekview_entries(#callback=callback,
												#sync_tasks = False,
												**args)

		self.window.showPopup(result['message'], timeout=3000,
							  parent=self.window.header)
		if row['source']=='qshot':
			if qshot._DEPRECATE_QORE:
				# Just refresh
				self._refresh_grid_after_save(what, daystr,
											  value, rows)
			else:
				# Sync to Qore
				refresh_callback = \
					lambda: self._refresh_grid_after_save(what, daystr,
														  value, rows)
				self.sync_tasks(user_id = current_activity['user']['id'],
								date = current_activity['date'],
								current_activity = current_activity,
								refresh_callback = refresh_callback)
		else:
			self._refresh_grid_after_save(what, daystr, value, rows)

	def _refresh_grid_after_save(self, what, daystr, value, rows):
		self.context = self.app.context # hack
		if config.RELOAD_AFTER_SAVE:
			datatype_changed = rows[0]['source']
			self.refresh_context(activities = datatype_changed=='qore',
									 tasks = datatype_changed=='qshot')
		else:
			# We used to do a full refresh (see above) but it's much too slow,
			# so we need to inject changed values directly into the context data
			#self.update_context(what, user, day, value, rows)
			changed_row_ids = [x['id'] for x in rows]
			for i, row in enumerate(self.context.qclock_entries):
				if row['id'] in changed_row_ids:
					context_entry = self.context.qclock_entries[i]['days'][daystr]
					if context_entry.get('placeholder'):
						# Hack - this is the first time current entry is edited boom boom
						self._log.info('New entry - force context reload')
						self.refresh_context(qclock_entries=True)
						return
					self.context.qclock_entries[i]['days'][daystr][what] = value
			self.push_context()

	if 1 or not qshot._DEPRECATE_QORE:
		def sync_tasks(self, user_id=None, date=None,
					   current_activity=None,
					   refresh_callback=None,
					   force_error = None,
					   **xx
					   ):
			"""
			Calls ``self.api.sync_tasks`` with currenht context, which then calls
			``sync_hours.ShitShakerSync``. Shows dialogs on errors or warnings.
			This needs some improving
			"""
			if qshot._DEPRECATE_QORE:
				if refresh_callback:
					refresh_callback()
				return
			self._log.info('Syncing tasks')
			self.context = self.app.context # hack
			tm = time.time()
			args = {
				'user_id': user_id or self.context.user['id'],
				'date': date or self.context.date,
				'ignore_errors': True
				}

			if self.app._running_gui:
				try:
					syncer = self.api.sync_tasks(**args)
					print(syncer.report(detailed=True))
				except Exception as err:
					QtGui.QMessageBox.critical(self.window, err.__class__.__name__, repr(err))
					self.refresh_context(qclock_entries=True)
					six.reraise(*sys.exc_info())
			else:
				# Just let any exception be raised right away when running outside gui
				syncer = self.api.sync_tasks(**args)
				print(syncer.report(detailed=True))

			self._sync_tasks_handle_errors(syncer, current_activity,
										   refresh_callback, force_error)#W, error_callback)
			if refresh_callback:
				refresh_callback()

		def _sync_tasks_handle_errors(self, syncer, current_activity,
									  refresh_callback, force_error=''):#, error_callback):
			errors, silent_errors = [], []
			for i, syncrow in enumerate(syncer.syncers):
				if current_activity:
					# If user was editing a particular activity/day, only show error
					# if it applies to that specific activity
					if (current_activity['activity']
						and (syncrow['fm']['activity'] or {}).get('id') == current_activity['activity']['id']):
						errors.extend(syncrow.errors)
				else:
					silent_errors.extend(syncrow.errors)

			def extract_debug_data():
				_SYNCER = syncer.__dict__.copy()
				_SYNCERS = []
				for x in syncer.syncers:
					_SYNCERS.append(x.__dict__)
					_SYNCERS[-1]['fm'] = x.fm.__dict__
				return _SYNCER, _SYNCERS

			if errors or silent_errors or force_error:
				# extract some data so that we have access to it in RollBar
				if errors or force_error:
					errrr = (errors or [])
					if force_error:
						errrr.append(force_error)
					self._log.warn('%i errors occurred when syncing tasks' % len(errrr))
					errrr = 'Some tasks could not be synced to Qore:\n\n' + '\n'.join(errrr)
					if self.app._running_gui:
						from qshot.qt.widgets.dialogs import TextDialog
						dlg = TextDialog(self.window, 'Sync to Qore',
										 headerText=errrr,
										 text=u'<pre>%s</pre>' % unicode(syncer.report()),
										 html=True,
										 cancelButton=False)
						dlg.resize(900, 400)
						dlg.exec_()

					_SYNCER, _SYNCERS = extract_debug_data()
					if refresh_callback:# and not force_error:
						refresh_callback()
					from . import SyncError
					if force_error:
						raise SyncError(force_error)
					else:
						raise SyncError(' - '.join(errors))

				if silent_errors:
					_SYNCER, _SYNCERS = extract_debug_data()
					self._log.warn('Sync task silent errors: ' + ' - '.join(silent_errors))
					self.report_message('Sync error', level='error',
										 payload_data={'errors': silent_errors,
													   'syncer': _SYNCER,
													   'syncers': _SYNCERS})

	def push_context(self, *args, **kwargs):
		self.app.push_context(*args, **kwargs)

	def report_message(self, *args, **kwargs):
		self.app.report_message(*args, **kwargs)

	def refresh_context(self, *args, **kwargs):
		self.app.refresh_context(*args, **kwargs)


class Context(object):
	_count = 0
	def __init__(self,
				 week, # type: int
				 date, # type: dt.datetime
				 user, # type: dict
				 qclock_entries, # type: list
				 activities, # type: list
				 tasks, # type: list
				 user_tasks, # type: list
				 recent_tasks # type: list
				 ):
		#self._context_created = dt.datetime.now()
		self.date = date
		self.user = user
		self.qclock_entries = qclock_entries
		self.activities = activities
		self.tasks = tasks
		self.user_tasks = user_tasks
		self.recent_tasks = recent_tasks
		self.week = week
		self.__class__._count += 1
		week_start = h.days_in_week(config.YEAR, week)[0]
		self._dates = [week_start + dt.timedelta(days=d) for d in range2(7)]

	def __str__(self):
		text = u'%s - %s - %i tasks, %i activities' % (self.user['shortname'],
													   self.date.strftime('%A, %b %d'),
													   len(self.tasks),
													   len(self.activities))
		return text

	def __repr__(self):
		try:
			return u'<Context %i %s at %s>' % (self._count, self.__str__(),
											   hex(int(id(self))))
		except UnicodeEncodeError:
			return u'<Context %i at %s>' % (self._count, hex(int(id(self))))

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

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
			if (opts and opts[0] == arg) or action.dest == arg:
				parser._remove_action(action)
				break

		for action in parser._action_groups:
			for group_action in action._group_actions:
				if group_action.dest == arg:
					action._group_actions.remove(group_action)
					return

	import _qshot_bootstrap
	parser = _qshot_bootstrap.global_argparse(['gui', 'database', 'logging'])
	parser.add_argument('-user', type=str)
	parser.add_argument('-date', type=str)

	[remove_argument(parser,arg) for arg in ('page', 'entity', 'gui_options')]
	return parser

def _assert_running_gui(app):
	if not app._running_gui:
		raise RuntimeError('Not running in gui')
	return True

def window_factory(parent = None,
				   filters = None,
				   splashscreen = True,
				   report_exceptions = 'dev' not in __file__.lower(),
				   exec_ = True,
				   show = True):
	from qshot.qt import QtGui, QtCore, Qt
	from qshot.qt import style
	from .gui import window as win

	if qshot._SHOW_NEW_QCLOCK_PAGE is None or qshot._SHOW_OLD_QCLOCK_PAGE is None:
		raise Exception('qshot._SHOW_NEW_QCLOCK_PAGE is None or qshot._SHOW_OLD_QCLOCK_PAGE is None')

	if not parent:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	args = _argparser().parse_args().__dict__ # experimental

	qclock_app = QClock(report_exceptions=report_exceptions,
						running_gui=True,
						**args) # type: QClock
	style.applyQshotStyle()

	window = win.QClockWindow2(parent, qclock_app)
	window.app = qclock_app
	qclock_app.window = window
	window.dateChangedSignal.connect(lambda x: qclock_app.set_context(date=x))
	window.userChangedSignal.connect(lambda x: qclock_app.set_context(user=x))
	window.submitSignal.connect(lambda x: qclock_app.sync_tasks())

	if qshot._SHOW_NEW_QCLOCK_PAGE and qshot._SHOW_OLD_QCLOCK_PAGE:
		window.resize(1250, 800)
		window.centerOnScreen()
	elif qshot._SHOW_NEW_QCLOCK_PAGE:
		window.resize(780, 600)

	if filters:
		window.load(filters)

	from qshot.lib.qdebug import widgets
	widgets.make_debug_hotkeys(window)

	if show:
		window.show()
	qclock_app.set_context() # force loading gui with current date/user

	if not parent and exec_:
		qapp.exec_() # type: ignore
	return qclock_app, window
