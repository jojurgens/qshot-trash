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
from __future__ import print_function, absolute_import, division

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
				 attach_errorlogger=True, **swallow):
		self._id = (self._name, self._version)
		self._version_str = '%s %s-beta%s' % (self._name, self._version,
											  self._minor_version)

		if attach_errorlogger:
			# Setup logging to RollBar
			from qshot.lib.qdebug import Reporter
			self.reporter = Reporter(project = 'qclock',
									 environment = '%s-b%s' % (self._version,
															   self._minor_version))
			self.reporter.attach_rollbar(raise_exceptions=True)
			self.reporter.report_message('Started app', extra_data={'file': __file__})
		else:
			self.reporter = None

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
		self.report_message('Started')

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
		print(msg)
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
					print('CONTEXT FUCKFAIL: ' + repr(err))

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

		if what_did==const.WEEK_CHANGED:
			if kwargs['week'] != self.week:
				self.set_context(week=kwargs['week'], force=True, secret=123)

		elif what_did==const.HIDE_EMPTY_CHANGED:
			self.hide_empty = kwargs['hide_empty']
			self.refresh_context(qclock_entries=True)

		elif what_did==const.RETIRED_WORK:
			self.refresh_context(tasks=True)

		elif what_did==const.EDIT_WEEKVIEW:
			self.weekview_edited(**kwargs)

		elif what_did==const.SHOW_ADD_ACTIVITIES_DIALOG:
			self.window.showAddActivitiesDialog()

		elif what_did==const.ADD_WEEKVIEW_ACTIVITY:
			self.add_weekview_activity(**kwargs)

		elif what_did==const.COMMENT_CHANGED:
			args = args[0]#['context']
			daystr = args['context']['day']
			#save_args = {
			#	'date': day_entry['date'],
			#	'user': day_entry['user'],
			#	'qore_id': day_entry['qa_hours_id'],
			#	'qshot_id': day_entry['qs_taskwork_id'],
			#	'text': args[0]['text']
			#}
			#c what, user, day, value, rows, callback
			callback = lambda x: self._weekview_edited_callback(x, None)
			self.api.save_weekview_entries('comment',
										   user = self.user,
										   day = daystr,
										   value = args['text'],
										   rows = args['context']['rows'],
										   callback = callback)
			datatype_changed = args['context']['rows'][0]['source']

			##if context.get('placeholder'):
			##	args = {
			##		'user_id': context['user_id'],
			##		'date':
			##	}
			##

			# All hell breaks loose:
			#context_row = None
			#for row in self.context.qclock_entries:
			#	if datatype_changed=='qore':
			#		if (row['source']=='qore' and
			#			row['qa_hours_id']==args['context']['rows'][0]['qa_hours_id']):
			#			context_row = row
			#			break
			#	if datatype_changed=='qshot':
			#		if (row['source']=='qshot'
			#			and row['task_id']==args['context']['rows'][0]['task_id']):
			#			context_row = row
			#			break
			#if not context_row:
			#	raise RuntimeError('fuck the magic dragon')
			#context_row['days'][daystr]['comment'] = args['text']

			#[x for x in self.context.qclock_entries
			#			   if x['']]

			self.refresh_context(activities = datatype_changed=='qore',
								 tasks = datatype_changed=='qshot')
		else:
			raise Exception('Unknown operation: %s' % what_did)
	something_happened = message_from_child

	def weekview_edited(self, **data):
		row = data['rows'][0]
		self._log.debug('')
		if row['source']=='qore' and row['days'][data['column']].get('placeholder'):
			if not data['value']:
				return
			msg = ("No Activity has been created in Qore for this month."
				   "\nYou must create it in Qore before you can edit it here.")
			self.window.showWarning(msg, 'Beta Blues')
			return

		callback = lambda x: self._weekview_edited_callback(x, row)
		self.api.save_weekview_entries('hours', self.user,
									   day = data['column'],
									   value = data['value'],
									   rows = data['rows'],
									   callback = callback)

		datatype_changed = data['rows'][0]['source']
		self.refresh_context(activities = datatype_changed=='qore',
							 tasks = datatype_changed=='qshot')

	"""
		def set_taskwork_value(self, ids, column, value, return_type):
			self.api.set_column_value('TaskWork', ids, column, value, return_type)
			self.refresh_context(tasks=True)

		def update_fm_activities(self, entities, column, value):
			self.api._update_fm_activities(entities, column, value)
			self.refresh_context(activities=True)
	"""
	def _weekview_edited_callback(self, syncer, row):
		if isinstance(syncer, basestring):
			self.window.showPopup(syncer, timeout=3000,
								  parent=self.window.header)
			return

		reports = syncer.report(return_data=True)
		errors = []
		for rep in reports:
			if rep['errors']:
				if row['activity']['id'] == rep['activity_id']:
					errors.append(rep['errors'])
		if errors:
			self.window.showError('\n'.join(errors))
		else:
			self.window.showPopup('Saved stuff', timeout=1000,
								  parent=self.window.header)

	def sync_tasks(self, success_callback=None, warning_callback=None,
				   error_callback=None):
		self._log.info('')
		tm = time.time()
		try:
			syncer = self.api.sync_tasks(self.context)
			data = syncer.report(return_data=True)
			print(syncer.report())
		except Exception as err:
			if error_callback:
				error_callback(err)
			raise type(err), err, sys.exc_info()[2]

		if any([x.errors for x in syncer.syncers]):
			if warning_callback:
				warning_callback(unicode(syncer.report()))
		elif success_callback:
			success_callback(unicode(syncer.report()))
		return syncer

	def add_weekview_activity(self, fm_project, activity, task):
		"""Create row for given activity in qa_hours table on current user/month

		TODO:

		* Assert that current user is allowed to add use given activity.
		  I don't think this supported in Qore, so we'll need to roll our own.
		* Fix bunch of issues when addding activities in weeks that are split across two months
		"""
		if activity['ended_task']:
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


	"""
		def create_work_entry(self, entity, step,
							  success_callback=None, warn_callback=None,
							  error_callback=None):
			args = {
				'user': qshot._entity_hash(self.user),
				'entity': qshot._entity_hash(entity),
				'step': step,
				'date': self.date
			}

			try:
				work, new = self.api.create_work_entry(**args)
			except Exception as err:
				if error_callback:
					# This is usually a gui callback that will display a QMessageBox
					error_callback('Create hours entry failed', err)
				raise type(err), err, sys.exc_info()[2]

			if success_callback:
				success_callback(work=work, new=new)
			self.refresh_context(tasks=True)
			return work, new

		def copy_previous_tasks(self, warn_callback):
			# Qclock 1 old style
			from qshot.api.taskwork import copy_previous_day
			new_entries, messages = copy_previous_day(self.user, self.date)

			if new_entries:
				self.refresh_context(tasks=True)
			message_text = ''
			if messages.get('ended'):
				ended = ['%s/%s' % ac for ac in messages['ended']]
				message_text = ('Could not copy some tasks. The corresponding\n'
								'Qore activit{ies} {has} been locked:\n   {activities}'
								).format(ies = 'y' if len(ended)==1 else 'ies',
										 has = 'has' if len(ended)==1 else 'have',
										 activities = '\n   '.join(ended))
				if warn_callback:
					warn_callback('Closed Activities', message_text)
			elif messages.get('nothing_found'):
				message_text = messages['nothing_found']
				if warn_callback:
					warn_callback('Found No Fun', message_text)
			if message_text:
				print(message_text)
			return new_entries
	"""

	def report_message(self, msg, extra_data=None, payload_data=None,
					   level='info', prefix=''):
		payload_data = payload_data or {}
		payload_data.update({
			'qclock-version': self._version_str,
			'qclock-user': self.user['shortname'],
			'qclock-date': self.date.strftime('%Y-%m-%d'),
			'user': qshot.startup.LoggedInUser.shortname
		})
		if prefix:
			msg = prefix + msg

		args = {
			'message': msg, 'level': level,
			'extra_data': extra_data,
			'payload_data': payload_data
		}
		if self.reporter:
			self.reporter.report_message(**args)
		else:
			import qshot.lib.qdebug as qdebug
			qdebug.report_message(**args)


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
				   attach_errorlogger='dev' not in __file__,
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

	qclock_app = app_class(attach_errorlogger=attach_errorlogger, **args)
	style.applyQshotStyle()

	window = win.QClockWindow2(parent, qclock_app)
	window.app = qclock_app
	qclock_app.window = window
	window.dateChangedSignal.connect(lambda x: qclock_app.set_context(date=x, secret=123))
	window.userChangedSignal.connect(lambda x: qclock_app.set_context(user=x, secret=123))
	window.submitSignal.connect(
		lambda x: qclock_app.sync_tasks(x['success'], x['warn'], x['error']))

	if qshot._SHOW_NEW_QCLOCK_PAGE and qshot._SHOW_OLD_QCLOCK_PAGE:
		window.resize(1250, 800)
		window.centerOnScreen()
	elif qshot._SHOW_NEW_QCLOCK_PAGE:
		window.resize(720, 600)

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