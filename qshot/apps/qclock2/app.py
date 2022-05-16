# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, division

import os, sys, time
import datetime as dt
import imp

if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	_here = os.path.dirname(__file__)
	if _here == '':
		_here = os.getcwd()
	import imp as _imp
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

	try:
		from qshot.apps.qclock2 import config
		import _init_qt
		_splash = 'qclock_beta.jpg' if config.SHOW_BETA_DESIGN else 'schedule.jpg'
		_qapp, _SPLASHSCREEN = _init_qt.show_qshot_splashscreen(_splash)
	except:
		_SPLASHSCREEN = None

	import qshot
	from qshot.apps.qclock2 import app
	app.window_factory(splashscreen=_SPLASHSCREEN)
	sys.exit(0)

_total_time = time.time()

import qshot
from qshot.qt import QtGui, QtCore, Qt

from qshot.apps.qclock_old import qshot_readers
from . import config

if False:
	# the following imports aren't actually used here, but we include them to
	# make it easy to locate code that is used by various widgets in this gui
	import qshot.entities.taskwork.page.taskwork_page
	import qshot.entities.taskwork.page.taskwork_toolbar
	import qshot.entities.taskwork.page.taskwork_create
	import qshot.entities.work.page.work_page
	import qshot.entities.work.page.work_toolbar
	import qshot.entities.work.page.work_toolbar_qclock
	import qshot.apps.fmsync.filemaker
	import qshot.apps.qclock_old.sync_hours
	import qshot.apps.qclock_old.sync_hours_maintenance
	import qshot.apps.qclock_old.update_fm_activities


qshot._RUNNING_QCLOCK2 = True

from qshot import loggers
LOG = loggers.getLogger(__name__)


if config.STANDALONE_APP:
	_app_baseclass = object
	_api_baseclass = object
else:
	from qshot.core import application2
	_app_baseclass = application2.Application2
	_api_baseclass = application2.Api2

class _AppConfigHack(qshot.sdict):
	pass


class QClockApp(_app_baseclass):
	_name = 'QClock'
	_version = 1.2
	_minor_version = '5'
	_log = loggers.getLogger(__name__ + '.QClockApp')

	def __init__(self, user=None, date=None, week=None,
				 attach_errorlogger=True, **swallow):
		if not config.STANDALONE_APP:
			super(QClockApp, self).__init__()
		self._id = (self._name, self._version)
		self._version_str = '%s %s-beta%s' % (self._name, self._version,
											  self._minor_version)

		if attach_errorlogger:
			# Setup logging to RollBar
			from qshot.lib.qdebug import Reporter
			self.reporter = Reporter(project = 'qclock',
									 environment = '%s-b%s' % (self._version, self._minor_version))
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
			self.user = qshot.api.resolve_user(user).extract()
		else:
			try:
				self.user = qshot.LoggedInUser.data
			except:
				self.user = ''

		#self.activities = None
		#self.tasks = None
		self.context = None
		self.logged_in_user = qshot.startup.LoggedInUser.user._HASH

		self.api = Api(self.report_message)

		# Compatibility hacks
		self.app_id = self._id
		self.preferences2018 = None
		self.global_config = _AppConfigHack(app_id=self._id,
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
		    'tasks': tasks,
			#'recent_tasks': recent_tasks,
			#'user_tasks': user_tasks
		    }

		# Fetch data from QCore and/or Qshot database if the relevant context
		# values have changed. These are expensive operations, so we can't do
		# it on every context change
		if not force and (not self.context
						  or self.context.date != self.date
						  or self.context.user != self.user):
			force = True
		#refresh_data = force or (not self.context
		#						 or self.context.date != self.date
		#						 or self.context.user != self.user)
		if config.SHOW_NEW_QCLOCK_PAGE and (force or qclock_entries is None):
			data['qclock_entries'] = \
				self.api.get_qclock_entries(self.user, self.week, self.hide_empty)
		#	else:
		#		raise Exception('raisin')
		#		args['qclock_entries'] = self.context.qclock_entries
		#else:
		#	args['qclock_entries'] = None

		if force or activities is None:
			data['activities'] = self.api.get_activitity_hours(None, self.user,
															   date=self.date)
		#else:
		#	args['activities'] = activities

		if force or tasks is None:
			data['tasks'] = self.api.get_task_hours(user=self.user,
													date=self.date)
		#else:
		#	args['tasks'] = ta

		#if force or refresh_data or not activities or not tasks:
		#	if not activities:
		#		args['activities'] = self.api.get_activitity_hours(None, self.user,
		#														   date=self.date)
		#	if not tasks:
		#		args['tasks'] = self.api.get_task_hours(user=self.user,
		#												date=self.date)

		#if recent_tasks:
		#	args['recent_tasks'] = recent_tasks
		if not self.context or self.user != self.context.user: # or force?
			data['recent_tasks'] = self.api.get_recent_tasks(self.user['id'])
			data['user_tasks'] = self.api.get_user_tasks(self.user['id'])
		else:
			data['recent_tasks'] = self.context.recent_tasks
			data['user_tasks'] = self.context.user_tasks
		#else:
		#	raise Exception('raisin')
		#	args['recent_tasks'] = self.context.recent_tasks

		#if user_tasks:
		#	args['user_tasks'] = user_tasks
		#if not self.context or self.user != self.context.user: # or force?
		#	args['user_tasks'] = self.api.get_user_tasks(self.user['id'])
		#else:
		#	raise Exception('raisin')
		#	args['user_tasks'] = self.context.user_tasks
		wrongness = [k for k,v in data.items() if v is None]
		if wrongness:
			if wrongness==['qclock_entries'] and not config.SHOW_NEW_QCLOCK_PAGE:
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
		if activities or tasks:
			qclock_entries = True
		data = {
			'qclock_entries' : None if qclock_entries else self.context.qclock_entries,
			'activities'     : None if activities     else self.context.activities,
			'tasks'          : None if tasks          else self.context.tasks,
			#'user_tasks'     : None if user_tasks     else self.context.user_tasks,
			#'recent_tasks'   : None if recent_tasks   else self.context.recent_tasks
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
					print('CONTESXT FUCKFAIL: ' + repr(err))
				if blocked is not None:
					# Restore signals where applicable
					child.blockSignals(blocked)

	def connect(self, child):
		if child not in self._children:
			self._log.debug('Connected child %s to app' % child)
			self._children.append(child)
		return self

	def register_widget(self, objectName, widget, *x, **xx):
		"""
		Same as ``App.connect()``. Provided for backwards compatibility with
		widgets that also need to work with the older Qshot app"""
		self.connect(widget)

	def message_from_child(self, what_did, *args, **kwargs):
		"""
		Lazy ass alternmtive to passing signals up from an widget deep down
		all the way up to app, so that we don't have to chain a million QSignals.
		Haven't decided yet how to do this properly, or if something like this
		ought to be supported in the first place.
		"""
		self._log.debug(what_did)
		if args:
			assert len(args)==1
			assert isinstance(args[0], dict)
			assert not kwargs
			kwargs = args[0]

		if what_did=='week_changed':
			if kwargs['week'] != self.week:
				self.set_context(week=kwargs['week'], force=True, secret=123)

		elif what_did=='hide_empty_changed':
			self.hide_empty = kwargs['hide_empty']
			self.refresh_context(qclock_entries=True)

		elif what_did=='retired_work':
			self.refresh_context(tasks=True)

		elif what_did=='edit_weekview':
			self.weekview_edited(**kwargs)

		else:
			raise Exception('Unknown operation: %s' % what_did)
	something_happened = message_from_child

	def weekview_edited(self, **data):
		from . import scratch
		reload(scratch)
		self._log.debug('Update FileMaker')
		scratch.weekview_edited(self, **data)
		datatype_changed = data['rows'][0]['data_type']
		self.refresh_context(activities = datatype_changed=='Qore Activity',
							 tasks = datatype_changed=='Qshot Task')

	def set_taskwork_value(self, ids, column, value, return_type):
		self.api.set_column_value('TaskWork', ids, column, value, return_type)
		self.refresh_context(tasks=True)

	def update_fm_activities(self, entities, column, value):
		self.api._update_fm_activities(entities, column, value)
		self.refresh_context(activities=True)

	def sync_tasks(self, success_callback=None, warning_callback=None, error_callback=None):
		self._log.info('')
		tm = time.time()
		try:
			syncer = self.api._sync_tasks(self.context)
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

	def create_work_entry(self, entity, step,
						  success_callback=None, warn_callback=None, error_callback=None):
		args = {
			'user': qshot._entity_hash(self.user),
			'entity': qshot._entity_hash(entity),
			'step': step,
			'date': self.date
		}

		try:
			work, new = self.api._create_work_entry(**args)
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
		new_entries, messages = copy_previous_day(user, date)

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

	def report_message(self, msg, extra_data=None, payload_data=None, level='info', prefix=''):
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

class Api(_api_baseclass):
	_log = loggers.getLogger(__name__+'.Api')

	if config.STANDALONE_APP:
		def __init__(self, report):
			if report:
				self.report = report
			else:
				self.report = lambda *x, **xx: x

		def find(self, *args, **kwargs):
			return qshot.api._gui_find(*args, **kwargs)

		def find_one(self, *args, **kwargs):
			return qshot.api._gui_find_one(*args, **kwargs)

		def set_column_value(self, entity_type, ids, column, value, return_type):
			#self._log.debug('app set %s.%s value' % (entity_type, column))
			args = locals().copy(); del args['self'], args['return_type']
			from qshot.api import db
			result = db.set_column_value(**args)

			ids = map(str, ids)
			self.report('set_column_value',
						{'column': column, 'value': value,
						 'ids': ','.join(ids),
						 'result': result})
			return result

	def _create_work_entry(self, **kwargs):
		from qshot.api.taskwork import find_or_create
		work, new = find_or_create(return_type='entdict',
								   debug={'return_new': True}, **kwargs)
		self.report('create_taskwork_entry',
					{'record': qshot._entity_hash(work),
					 'new': new, 'args': kwargs})
		return work, new

	def _copy_previous_tasks(self, user, date):
		from qshot.api.taskwork import copy_previous_day
		new_entries, messages = copy_previous_day(user, date)
		return new_entries, messages

	def _sync_tasks(self, context):
		self._log.debug(str(context))
		from qshot.apps.qclock_old import sync_hours
		tm = time.time()
		syncer = sync_hours.ShitShakerSync(context.user['id'], context.date) # Evil code warning!
		syncer.sync()
		self.report('sync_tasks', {
			'time': time.time()-tm,
			'data': syncer.report(return_data=True)
		})
		return syncer

	def get_task_hours(self, user, date):
		self._log.debug('%s %s' % (user['shortname'], date))
		"""
		Get task work entries from Qshot's database. This is more or less what
		QClock 2 will work with.
		"""
		filters = {
	        'conditions': {
	            'conditions': [
	                {'_hello': u'qcock/e729',
	                 'conditions': [['user_id', 'is', user['id']],
	                                ['date', 'is', date]],
	                 'operator': 'all'}]}}
		result = self.find('TaskWork', filters, map_entity=False)
		result.execute()
		return result._raw or []

	# Qore Activities .........................................................
	def get_qclock_entries(self, user, week, hide_empty=False):
		self._log.debug('%s %i' % (user['shortname'], week))
		"""
		Fetch data formatted the way it will be in Qclock 2. This is currently
		used for the week view.
		"""
		from . import readers
		reload(readers)
		data = readers.merge_qshot_qore_hours(user=user, week=week,
											  hide_empty=hide_empty)
		return data

	def _activity_hours_filters(self, user, date):
		filters = {
		    'add_missing_days': True,
		    'filter_days': [date.day],
		    'conditions': {
		        'conditions': [
		            {'_hello': u'qcock/12w1',
		             'conditions': [['sheet_employee_id', 'is', user['fm']],
		                            ['sheet_year', 'is', date.year],
		                            ['sheet_month', 'is', date.month],
		                            {'conditions': [
		                                ['sheet_day_%i' % date.day, 'is_not', (None, 0)],
		                                ['sheet_day_%i_text' % date.day, 'is_not', (None, '')]],
		                             'operator': 'any'
		                             }],
		             'operator': 'all',
		             'HACK__DAY': date.day,
		             'FILTERHACK2021':[
		                 ['sheet_employee_id', 'is', user['fm']],
		                 ['sheet_year', 'is', date.year],
		                 ['sheet_month', 'is', date.month],
		                 {'conditions': [
		                     ['sheet_day_%i' % date.day, 'is', (None, 0)],
		                     ['sheet_day_%i_text' % date.day, 'is', (None, '')]],
		                  'operator': 'all'
		                  }],
		             'operator': 'all'
		             }
		        ]}}
		return filters

	def get_activitity_hours(self, filters, user=None, date=None):
		self._log.debug('')
		if not filters:
			filters = self._activity_hours_filters(user, date)
		from qshot.apps.qclock_old.qshot_readers import get_fmhours_normalized
		shithack = get_fmhours_normalized(filters, query_name='App.api.get_activitity_hours')
		return shithack

	def _update_fm_activities(self, entities, column, value):
		self._log.debug('%s = %s' % (column, value))
		"""Save data back to Qore"""
		from qshot.apps.qclock_old import update_fm_activities
		update_fm_activities.shitball(entities, column, value)

		ids = map(str, [x['id'] for x in entities])
		self.report('update_fm_activities',
					{'column': column, 'value': value,
					 'ids': ','.join(ids)})

	# Qshot stuff..............................................................
	def get_task_steps(self, entity_type, project, asset_type):
		self._log.debug('%s %s %s' % (entity_type, project['code'], asset_type))
		return qshot_readers.taskwork_steps(entity_type, project, asset_type,
											query_name='App.api.get_task_steps')

	def get_recent_tasks(self, user_id):
		self._log.debug(str(user_id))
		return qshot_readers.recent_tasks(user_id,
										  query_name='App.api.get_recent_tasks')

	def get_user_tasks(self, user_id):
		self._log.debug(str(user_id))
		return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')


import qshot.lib.helpers as h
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

	#def _highlight_changed_widget(self, widget):
	#	widget.setStyleSheet('border: 1px solid rgb(90,90,90)')
	#	QtCore.QTimer.singleShot(500, lambda: widget.setStyleSheet('border: 1px solid transparent'))


def get_app(widget, require_app=True):
	i = 0
	while 1:
		app = getattr(widget, damn_mess, None)
		if app: # and isinstance(app, QClockApp):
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
				   attach_errorlogger='dev' not in __file__):
	if not parent:
		qapp = QtGui.QApplication([])
	if splashscreen is True:
		import _init_qt
		qapp, splashscreen = _init_qt.show_qshot_splashscreen('qclock_beta.jpg')

	from qshot.qt import style
	from .gui import window as win
	reload(win) # gui code must be reloaded after we've changed USE_APP to True

	args = _argparser().parse_args().__dict__ # experimental
	# -user raymond.kreppene -date 2022-04-23 -log_print -loglevel DEBUG -log_broadcast -logwindow

	app = QClockApp(attach_errorlogger=attach_errorlogger, **args)
	style.applyQshotStyle()

	window = win.QClockWindow2(None, app)
	window.app = app
	app.window = window
	window.dateChangedSignal.connect(lambda x: app.set_context(date=x, secret=123))
	window.userChangedSignal.connect(lambda x: app.set_context(user=x, secret=123))
	window.submitSignal.connect(
		lambda x: app.sync_tasks(x['success'], x['warn'], x['error']))

	if config.SHOW_NEW_QCLOCK_PAGE:
		window.resize(1200, 800)
		window.centerOnScreen()

	if filters:
		window.load(filters)

	from qshot.lib.qdebug import widgets
	widgets.make_debug_hotkeys(window)

	window.show()
	app.set_context(secret=123) # force loading gui with current date/user

	if splashscreen:
		splashscreen.hide()
		splashscreen.deleteLater()

	if not parent:
		qapp.exec_()
	return app, window