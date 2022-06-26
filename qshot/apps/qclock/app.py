# -*- coding: utf-8 -*-
"""
This supports both old and new QClock guis, which make for some quite
messy code in places. Once we feel good about the new weekview gui, all
the old old code will be removed.

On top of that, QClock still uses QOre for activities and Qshot for tasks,
which is just a bloody nightmare to deal with. The QOre support will be
completely removeded in QClock 2.

Ther are many ways this could be done better, but I just want to move on in my
life and be done with this Qore/Qshot mess. Therefore, please send any complaints
about code quality and the database schema to andreas.aanerud@microsoft.com
"""

# TODO:
# Retire TaskWork when retiring task

from __future__ import print_function, absolute_import, division

import os, sys, time
import datetime as dt
import imp
import six

if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	_here = os.path.dirname(__file__)
	if _here == '':
		_here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

	import qshot
	import qshot.apps.qclock_beta
	qshot._SHOW_OLD_QCLOCK_PAGE = False
	qshot._SHOW_NEW_QCLOCK_PAGE = True
	qshot.apps.qclock_beta.show_splashscreen()
	qshot.apps.qclock_beta.run()
	sys.exit(1)

_total_time = time.time()

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.lib.helpers as h
from . import config
from . import __version__, __minor_version__

if qshot._SHOW_OLD_QCLOCK_PAGE:
	from .api import api_old as api
else:
	from . import api
from .config import constants as const

qshot._RUNNING_QCLOCK2 = True

from qshot import loggers
LOG = loggers.getLogger(__name__)



class QClock(object):
	"""The main app"""
	_name = 'QClock'
	_version = __version__
	_minor_version = __minor_version__
	_log = loggers.getLogger(__name__ + '.QClock')

	def __init__(self, user=None, date=None, week=None,
				 report_exceptions=True, **swallow):
		self._id = (self._name, self._version)
		self._version_str = '%s %s-beta%s' % (self._name, self._version,
											  self._minor_version)

		# Setup logging to RollBar
		# FixMe> Make chi8ld apps inherit from main app (QClock > ActivityApp)
		from qshot.lib.qdebug import Reporter
		self.reporter = Reporter(project = self._name.lower(),
								 environment = '%s-b%s' % (self._version,
														   self._minor_version))

		if report_exceptions:
			self.reporter.attach_rollbar(raise_exceptions=True)

		self._children = []

		if isinstance(date, basestring):
			self.date = dt.datetime.strptime(date, '%Y-%m-%d')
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

		self.context = None
		self.logged_in_user = qshot.startup.LoggedInUser.user._HASH

		self.api = api.Api(self.report_message)

		# Compatibility hacks
		self.app_id = self._id
		self.preferences2018 = None
		self.global_config = qshot.sdict(app_id=self._id,
										 preferences2018 = None,
										 savedQsettings = {'qgrid': {}})

		self.report_message('Started QClock %s-%s' % (self._version, self._minor_version),
							level = 'debug',
							payload_data={'file': __file__})

	def set_context(self, date=None, user=None, week=None, force=False,
					tasks=None, activities=None, qclock_entries=None,
					recent_tasks=None, user_tasks=None, secret=''):
		tm = time.time()
		if not secret:
			raise Exception('missing secret')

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
		else:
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
							   qclock_entries = data['qclock_entries'],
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
		if activities or tasks:
			qclock_entries = True
		data = {
			'qclock_entries' : None if qclock_entries else self.context.qclock_entries,
			'activities'     : None if activities     else self.context.activities,
			'tasks'          : None if tasks          else self.context.tasks
		}
		self.set_context(secret=123, **data)

##	def update_context(self, what, value, rows):
##		# find the context.qclock_entries row corresponding to the row that was changed
##		#if isinstance(rows[0], )
##		changed_rows_dict = {x['id']: x for x in rows}
##		# kaka = {x['id']: x for x in self.context.qclock_entries}
##		for i, row in enumerate(self.context.qclock_entries):
##			if row['id'] in changed_rows_dict:
##				self.context.qclock_entries[i][what] = value
##		#context_row = [x for x in self.context.qclock_entries
##		#			   if x['id'] in changed_row_ids]
##		#data
##		self.push_context()

	def push_context(self):
		"""
		Each time context changes, we iter through all child objects that have
		registered themselves with the app by calling app.connect().
		Any object that has a method named either ``contextChanged`` or
		``context_changed`` are called with the context. It is then up to each
		individual widget to update itself with the relevant data
		"""
		self._log.info('Push context `%s`' % self.context)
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

	def message_from_child(self, what_did, *args, **kwargs):
		"""
		Lazy ass alternative to passing signals up from an widget all the
		way up to the app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly - or if something like this
		ought to be supported in the first place.
		"""
		self._log.info(what_did)
		if args:
			assert len(args)==1
			assert isinstance(args[0], dict)
			assert not kwargs
			kwargs = args[0]


		if what_did in (const.COMMENT_CHANGED,
						const.EDIT_WEEKVIEW,
						const.FORM_SAVED):
			self._weekview_edited(what_did, args)
			#args = args[0] # huh
			##if what_did==const.COMMENT_CHANGED:
			#if what_did==const.COMMENT_CHANGED:
			#	value = args['text']
			#	what = 'comment'
			#else:
			#	value = args['value']
			#	what = 'hours'
			##	if what_did==const.COMMENT_CHANGED else args['value']
			#self.weekview_edited(what = what,
			#                     user = self.context.user,
			#                     daystr = args['column'],
			#                     value = value,
			#                     rows = args['rows'])
			##	#args = args[0]#['context']
			#	#daystr = args['context']['day']
			#	#callback = lambda x: self._weekview_edited_callback(x, None)
			#	#self.api.save_weekview_entries('comment',
			#	#							   user = self.user,
			#	#							   day = daystr,
			#	#							   value = args['text'],
			#	#							   rows = args['context']['rows'],
			#	#							   callback = callback,
			#	#							   sync_tasks = True)
			#	##datatype_changed = args['context']['rows'][0]['source']
			#	#self._after_tasks_synced(args)

			#elif what_did in (const.EDIT_WEEKVIEW, const.FORM_SAVED):
			#	self.weekview_edited(**kwargs)

			#if config.RELOAD_AFTER_SAVE:
			#	self.refresh_context(activities = datatype_changed=='qore',
			#						 tasks = datatype_changed=='qshot')
			#else:
			#	self.update_context(args)
			#..................................................................

		elif what_did==const.WEEK_CHANGED:
			if kwargs['week'] != self.week:
				self.set_context(week=kwargs['week'], force=True, secret=123)

		elif what_did==const.HIDE_EMPTY_CHANGED:
			self.hide_empty = kwargs['hide_empty']
			self.refresh_context(qclock_entries=True)

		elif what_did==const.RETIRED_WORK:
			self.refresh_context(tasks=True)

		#elif what_did in (const.EDIT_WEEKVIEW, const.FORM_SAVED):
		#	self.weekview_edited(**kwargs)

		elif what_did==const.SHOW_ADD_ACTIVITIES_DIALOG:
			self.window.showAddActivitiesDialog()

		elif what_did==const.ADD_WEEKVIEW_ACTIVITY:
			self.add_weekview_activity(**kwargs)

		elif what_did in (const.ADD_RECENT_TASK,
						  const.ADD_USER_TASK):
			self.add_weekview_activity(fm_project=None, activity=None,
									   task=kwargs['task'])
			#args = args[0]#['context']
			#daystr = args['context']['day']
			#callback = lambda x: self._weekview_edited_callback(x, None)
			#self.api.save_weekview_entries('comment',
			#							   user = self.user,
			#							   day = daystr,
			#							   value = args['text'],
			#							   rows = args['context']['rows'],
			#							   callback = callback,
			#							   sync_tasks = True)
			#datatype_changed = args['context']['rows'][0]['source']
			self.refresh_context(tasks = True)

		elif what_did=='subTabs_lazyWidgetBuilt':
			self.window._formBuilt(**args[0])
		else:
			raise Exception('Unknown operation: %s' % what_did)

	something_happened = message_from_child
	execute_command = message_from_child

	#def _execute_with_catch(self, func, args):
	#	try:#		func(args)
	def add_weekview_activity(self, fm_project, activity, task):
		"""Create row for given activity in qa_hours table on current user/month

		TODO:

		* Assert that current user is allowed to add given activity.
		  I don't think this supported in Qore, so we'll need to roll our own.
		"""
		if activity and activity['ended_task']:
			self.window.showError("Activity '%s' has ended."
								  "\nPlease talk to the production department"
								  " if you believe this is wrong."
								  % activity['label'].capitalize())
			return

		# Just create a task on current day - or first day of selected week
		if self.context.week==dt.date.today().isocalendar()[1]:
			# Context is current week, so just create a TaskWork entry for today
			date = dt.date.today()
		else:
			# Get the first day of active week
			date = dt.datetime.strptime('%i-%i-1' % (dt.date.today().year,
													 self.context.week),
										"%Y-%W-%w")
		if task:
			qshot.api.taskwork.find_or_create(user = self.context.user,
											  task = task,
											  date = date)
		else:
			#raise NotImplementedError('add_weekview_activity')
			from .api import qore_activities
			qore_activities.add_activity(project = fm_project,
										 activity = activity,
										 user_id = self.context.user['fm'],
										 year = date.year,
										 month = date.month)
		self.refresh_context(qclock_entries=True)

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

class CallbackHell(object):
	"""
	Bucket full of evil hacks. This will be competely refactored or
	removed once we're done with Qore"""
	_log = loggers.getLogger(__name__ + '.CallbackHell')

	def __init__(self, app, api, window):
		self.app, self.api, self.window = app, api, window

	def _weekview_edited(self, args):
		self.context = self.app.context # hack
		args = args[0] # huh
		#if what_did==const.COMMENT_CHANGED:
		if what==const.COMMENT_CHANGED:
			value = args['text']
			what = 'comment'
		else:
			value = args['value']
			what = 'hours'
		#	if what_did==const.COMMENT_CHANGED else args['value']
		#self.weekview_edited(what = what,
		user = self.context.user
		daystr = args['column']
		#value = value,
		rows = args['rows']
		row = rows[0]

		self._log.debug('')
		if row['source']=='qore' and row['days'][daystr].get('placeholder'):
			if not data['value']:
				return
			msg = ("No Activity has been created in Qore for this month."
				   "\nYou must create it in Qore before you can edit it here.")
			self.window.showWarning(msg, 'Beta Blues')
			return

		# The activity/day we're actually syncing
		#what = data.get('what', 'hours').lower()
		current_activity = row['days'][daystr]
		if not current_activity['activity']:
			#self.window.showPopup("Qore sync error. Couldn't save",
			#					  timeout=4000,
			#					  parent=self.window.header)
			#self.refresh_context(qclock_entries=True)
			self.sync_tasks(force_error='Unknown activity')
			self.refresh_context(qclock_entries=True)
			return

		args = dict(what = what,
					user = user or self.context.user,
					day = daystr,
					value = value,
					rows = rows)
		#callback = lambda syncer: self._weekview_edited_callback(what, user, daystr,
		#                                                         value, rows, syncer)
		result = self.api.save_weekview_entries(#callback=callback,
												#sync_tasks = False,
												**args)
		#if row['user_id']:
		#	assert row['user_id'] == self.user['id']
		self.window.showPopup(result['message'], timeout=3000,
							  parent=self.window.header)
		if row['source']=='qshot':
			#def error_callback(err):
			#	QtGui.QMessageBox.critical(self.window, err.__class__.__name__, repr(err))
			#	self.refresh_context(qclock_entries=True)

			refresh_callback = lambda: self._refresh_grid_after_save(what, daystr,
																	 value, rows)
			self.sync_tasks(user_id = current_activity['user']['id'],
							date = current_activity['date'],
							current_activity = current_activity,
							#error_callback = error_callback,
							refresh_callback = refresh_callback
							)
		else:
			self._refresh_grid_after_save(what, daystr, value, rows)
		#$self._after_tasks_synced(**args)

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
			# kaka = {x['id']: x for x in self.context.qclock_entries}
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

	#def _weekview_edited_callback(self, what, user, day, value, rows, syncer):
	#	self.app._weekview_edited
	#	self.api.save_weekview_entries
	#	if isinstance(syncer, basestring):
	#		# We just synced activities, so SyncTasks has not run, meaning there's
	#		# a lot less to report
	#		self.window.showPopup(syncer, timeout=3000,
	#							  parent=self.window.header)
	#	else:
	#		qshot.RAISE_HELL('syncer was run')
	#		#reports = syncer.report(return_data=True)
	#		#errors = []
	#		#for rep in reports:
	#		#	if rep['errors']:
	#		#		if row['activity']['id'] == rep['activity_id']:
	#		#			errors.append(rep['errors'])
	#		#if errors:
	#		#	self.window.showError('\n'.join(errors))
	#		#else:
	#		#	self.window.showPopup('Saved stuff', timeout=1000,
	#		#		                  parent=self.window.header)

	def sync_tasks(self, user_id=None, date=None,
	               current_activity=None,
				   #success_callback=None,
				   #warning_callback=None,
				   #error_callback=None,
				   refresh_callback=None,
				   force_error = None
				   ):
		"""
		Calls ``self.api.sync_tasks`` with currenht context, which then calls
		``sync_hours.ShitShakerSync``. Shows dialogs on errors or warnings.
		This needs some improving
		"""
		self._log.info('Syncing tasks')
		self.context = self.app.context # hack
		tm = time.time()
		try:
			syncer = self.api.sync_tasks(user_id = user_id or self.context.user['id'],
			                             date = date or self.context.date,
			                             ignore_errors=True)
			print(syncer.report(detailed=True))
		except Exception as err:
			#if error_callback:
			#	qshot.RAISE_HELL('error_callback')
			#	error_callback(err)
			#else:
			#if error_callback:
			#	#QtGui.QMessageBox.critical(self.window, err.__class__.__name__, repr(err))
			#	error_callback(err)
			#	#if error_callback:
			#	#error_callback(syncer)
			if self.window:# and not force_error:
				QtGui.QMessageBox.critical(self.window, err.__class__.__name__, repr(err))
				self.refresh_context(qclock_entries=True)
			six.reraise(*sys.exc_info())

		self._sync_tasks_handle_errors(syncer, current_activity,
									   refresh_callback, force_error)#W, error_callback)
		if refresh_callback:
			refresh_callback()


		#if success_callback:
		#	success_callback(unicode(syncer.report()))

	#def _after_tasks_synced(self, what, user, day, value, rows):
	#	if config.RELOAD_AFTER_SAVE:
	#		datatype_changed = rows[0]['source']
	#		self.refresh_context(activities = datatype_changed=='qore',
	#							 tasks = datatype_changed=='qshot')
	#	else:
	#		# We used to do a full refresh (see above) but it's much too slow,
	#		# so we need to inject changed values directly into the context data
	#		#self.update_context(what, user, day, value, rows)
	#		changed_row_ids = [x['id'] for x in rows]
	#		# kaka = {x['id']: x for x in self.context.qclock_entries}
	#		for i, row in enumerate(self.context.qclock_entries):
	#			if row['id'] in changed_row_ids:
	#				self.context.qclock_entries[i]['days'][day][what] = value
	#		self.refresh_context()

	def _sync_tasks_handle_errors(self, syncer, current_activity,
	                              refresh_callback, force_error=''):#, error_callback):
		errors, silent_errors = [], []
		for i, syncrow in enumerate(syncer.syncers):
			if current_activity:
				# If user was editing a particular activity/day, only show errror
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
				self._log.warn('%i errors occurred when syncing tasks' % len(errors))
				#if error_callback:
				#	error_callback(errors)
				#else:
				#if 1:
				from qshot.qt.widgets.dialogs import TextDialog
				dlg = TextDialog(self.window, 'Sync to Qore',
								 headerText='Some tasks could not be synced to Qore',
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

		#return syncer

	def push_context(self, *args, **kwargs):
		self.app.push_context(*args, **kwargs)

	def report_message(self, *args, **kwargs):
		self.app.report_message(*args, **kwargs)



class Context(object):
	_count = 0
	def __init__(self, week, date, user, qclock_entries, activities, tasks,
				 user_tasks, recent_tasks):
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
		week_start = h.days_in_week(2022, week)[0]
		self._dates = [week_start + dt.timedelta(days=d) for d in range(7)]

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

def get_app(widget, require_app=True):
	i = 0
	while 1:
		app = getattr(widget, damn_mess, None)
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


def window_factory(parent=None, filters=None, splashscreen=True,
				   report_exceptions='dev' not in __file__,
				   app_class=QClock, exec_=True, show=True):
	if qshot._SHOW_NEW_QCLOCK_PAGE is None or qshot._SHOW_OLD_QCLOCK_PAGE is None:
		raise Exception('sljkdklsjdow9dj')
	if not parent:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	if splashscreen is True:
		import _init_qt
		qapp, splashscreen = _init_qt.show_qshot_splashscreen('qclock_beta.jpg')

	from qshot.qt import style
	from .gui import window as win
	reload(win) # gui code must be reloaded after we've changed USE_APP to True

	args = _argparser().parse_args().__dict__ # experimental

	qclock_app = app_class(report_exceptions=report_exceptions, **args)
	style.applyQshotStyle()

	window = win.QClockWindow2(parent, qclock_app)
	window.app = qclock_app
	qclock_app.window = window
	window.dateChangedSignal.connect(lambda x: qclock_app.set_context(date=x, secret=123))
	window.userChangedSignal.connect(lambda x: qclock_app.set_context(user=x, secret=123))
	window.submitSignal.connect(lambda x: qclock_app.sync_tasks())
	#success_callback=x['success'],
	#warning_callback=x['warn'],
	#error_callback=x['error']))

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
	qclock_app.set_context(secret=123) # force loading gui with current date/user

	if splashscreen:
		splashscreen.hide()
		splashscreen.deleteLater()

	if not parent and exec_:
		qapp.exec_()
	return qclock_app, window