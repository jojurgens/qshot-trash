# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, division


if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	import qshot
	from qshot.apps.qclock2 import app
	app.window_factory()
	sys.exit(0)

import os, sys, time
from datetime import date, timedelta
_total_time = time.time()

import qshot
from qshot.qt import QtGui, QtCore, Qt

from qshot.apps.qclock import qshot_readers
from qshot.apps.qclock import qore_readers
from qshot.apps.qclock.ui import header_ui, summary_ui
from . import config as cnf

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
	import qshot.apps.qclock.sync_hours
	import qshot.apps.qclock.sync_hours_maintenance
	import qshot.apps.qclock.update_fm_activities


qshot._RUNNING_QCLOCK2 = True
SHOW_OTHER_TASKS = True
SEPARATE_HEADER_CLASS = qshot.DEBUGMODE
HIDE_QSHOT_TASKS = False #'dev' in __file__ # testing something

from qshot import loggers
LOG = loggers.getLogger(__name__)


if cnf.STANDALONE_APP:
	_app_baseclass = object
	_api_baseclass = object
else:
	from qshot.core import application2
	_app_baseclass = application2.Application2
	_api_baseclass = application2.Api2

if cnf.STANDALONE_APP:
	class _AppConfigHack(qshot.sdict):
		pass

class QClockApp(_app_baseclass):
	_name = 'QClock'
	_version = 1.2

	def __init__(self, user=None, date=None, week=None):
		if not cnf.STANDALONE_APP:
			super(QClockApp, self).__init__()
		self._id = (self._name, self._version)
		self._children = []

		self.date =  date or dt.date.today()
		self.week = week or self.date.isocalendar()[1]
		if not user:
			try:
				self.user = qshot.LoggedInUser.data
			except:
				self.user = ''

		#self.activities = None
		#self.tasks = None
		self.context = None
		self.logged_in_user = qshot.startup.LoggedInUser.user._HASH

		self.api = Api(self)

		if cnf.STANDALONE_APP:
			self.app_id = self._id
			self.preferences2018 = None
			self.global_config = _AppConfigHack(app_id=self._id,
												preferences2018 = None,
												savedQsettings = {'qgrid': {}})

	def set_context(self, date=None, user=None, week=None,
					tasks=None, activities=None, qclock_entries=None):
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

		args = {
		    'date': self.date,
		    'user': self.user,
		    'week': self.week,
			#'qclock_entries': qclock_entries or self.get_qclock_entries(),
		    'activities': activities or self.fetch_activitity_hours(),
		    'tasks': tasks or self.fetch_tasks()
		    }

		# Fetch data from QCore and/or Qshot database if the relevant context
		# values have changed. These are expensive operations, so we can't do
		# it on every context change
		if qclock_entries:
			args['qclock_entries'] = qclock_entries
		elif (not self.context
			  or self.context.week != self.week
			  or self.context.user != self.user):
			args['qclock_entries'] = self.get_qclock_entries()
		else:
			args['qclock_entries'] = self.context.qclock_entries

		self.context = Context(**args)
		self.push_context()
		#self.window.setContext(self.context)

	#def set_date(self, week, date)

	def push_context(self):
		"""
		Each time context changes, we iter through all child objects that have
		registered themselves with the app by calling app.connect().
		Any object that has a method named either ``contextChanged`` or ``context_changed`` are called with the context.
		It is then up to the
		"""
		for child in self._children:
			func = getattr(child, 'contextChanged', getattr(child, 'context_changed', None))
			if func:
				blocked = None
				if hasattr(child, 'blockSignasls'):
					# For Qt widgets, we need to avoid infinite signal loops
					# by blocking signals on it before calling ``contextChanged``.
					# In cases where we do want the child's signals to be emitted,
					# that needs to be handled in the child's method.
					blocked = child.signalsBlocked()
					child.blockSignals(True)

				# Call the contextChanged/context_changed method
				func(self.context)

				if blocked is not None:
					# Restore signals where applicable
					child.blockSignals(blocked)

	def connect(self, child):
		if child not in self._children:
			self._children.append(child)
		return self

	def register_widget(self, objectName, widget, *x, **xx):
		"""Same as ``App.connect()``. Provided for backwards compatibility"""
		self.connect(widget)

	def something_happened(self, what_did, **kwargs):
		"""
		Lazy ass hack to pass signals all the way up to app, without having to
		chain a million QSignals. Haven't decided yet how to do this properly,
		or if something like this ought to be supported in any case.
		"""
		if what_did=='week_changed':
			self.set_context(week=kwargs['week'])

	def get_qclock_entries(self):
		return self.api.get_qclock_entries(self.user, self.week)

	def fetch_tasks(self):
		filters = {
	        'conditions': {
	            'conditions': [
	                {'_hello': u'qcock/e729',
	                 'conditions': [['user_id', 'is', self.user['id']],
	                                ['date', 'is', self.date]],
	                 'operator': 'all'}]}}
		result = self.api.find('TaskWork', filters, map_entity=False)
		result.execute()
		return result._raw or []

	def fetch_activitity_hours(self, filters=None):
		filters = {
		    'add_missing_days': True,
		    #'use_test_db': self.toolbar.useTestDatabase.isChecked(),
		    'filter_days': [self.date.day],
		    'conditions': {
		        'conditions': [
		            {'_hello': u'qcock/12w1',
		             'conditions': [['sheet_employee_id', 'is', self.user['fm']],
		                            ['sheet_year', 'is', self.date.year],
		                            ['sheet_month', 'is', self.date.month],
		                            {'conditions': [
		                                ['sheet_day_%i' % self.date.day, 'is_not', (None, 0)],
		                                ['sheet_day_%i_text' % self.date.day, 'is_not', (None, '')]],
		                             'operator': 'any'
		                             }],
		             'operator': 'all',
		             'HACK__DAY': self.date.day,
		             'FILTERHACK2021':[
		                 ['sheet_employee_id', 'is', self.user['fm']],
		                 ['sheet_year', 'is', self.date.year],
		                 ['sheet_month', 'is', self.date.month],
		                 {'conditions': [
		                     ['sheet_day_%i' % self.date.day, 'is', (None, 0)],
		                     ['sheet_day_%i_text' % self.date.day, 'is', (None, '')]],
		                  'operator': 'all'
		                  }],
		             'operator': 'all'
		             }
		        ]}}
		data = self.api.fetch_activitity_hours(filters)
		return data

	def sync_tasks(self, success_callback=None, warning_callback=None, error_callback=None):
		try:
			result = self.api.sync_tasks(self.context)
		except Exception as err:
			if error_callback:
				error_callback(err)
			raise type(err), err, sys.exc_info()[2]

		if any([x.errors for x in result.syncers]):
			if warning_callback:
				warning_callback(unicode(result.report()))
		elif success_callback:
			success_callback(unicode(result.report()))


class Api(_api_baseclass):
	if cnf.STANDALONE_APP:
		def __init__(self, app):
			self.app = app

		def find(self, *args, **kwargs):
			return qshot.api._gui_find(*args, **kwargs)

		def find_one(self, *args, **kwargs):
			return qshot.api._gui_find_one(*args, **kwargs)

		def set_column_value(self, entity_type, ids, column, value, return_type):
			#self._log.debug('app set %s.%s value' % (entity_type, column))
			args = locals().copy(); del args['self'], args['return_type']
			from qshot.api import db
			result = db.set_column_value(**args)
			#self.app.gui.data_changed(what='set_column_value', **args)
			return result

	def sync_tasks(self, context):
		from qshot.apps.qclock import sync_hours
		syncer = sync_hours.ShitShakerSync(context.user['id'], context.date)
		syncer.sync()
		return syncer

	def get_qclock_entries(self, user, week):
		from . import merge_data
		data = merge_data.shitBallzsBanana(user=user, week=week)
		return data

	def update_fm_activities(self, entities, column, value):
		from qshot.apps.qclock import update_fm_activities
		update_fm_activities.shitball(entities, column, value)
		self.app.set_context() # jada jada

	def fetch_activitity_hours(self, filters):
		from qshot.apps.qclock.qshot_readers import get_fmhours_normalized
		shithack = get_fmhours_normalized(filters, query_name='App.api.fetch_activitity_hours')
		return shithack

	def get_task_steps(self, entity_type, project, asset_type):
		return qshot_readers.taskwork_steps(entity_type, project, asset_type,
											query_name='App.api.get_task_steps')

	def get_recent_tasks(self, user_id):
		return qshot_readers.recent_tasks(user_id,
										  query_name='App.api.get_recent_tasks')

	def get_user_tasks(self, user_id):
		return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')


class Context(object):
	_count = 0
	def __init__(self, week, date, user, qclock_entries, activities, tasks):
		#self._context_created = dt.datetime.now()
		self.date = date
		self.user = user
		self.qclock_entries = qclock_entries
		self.activities = activities
		self.tasks = tasks
		self.week = week
		self.__class__._count += 1

	def __str__(self):
		text = '%s - %s - %i tasks, %i activities [%i]' % (self.user['shortname'],
														 self.date.strftime('%A, %b %d'),
														 len(self.tasks),
														 len(self.activities),
														 self._count)
		return text

	def __repr__(self):
		return '<Context %s at %s>' % (self.__str__(),  hex(int(id(self))))


def window_factory(parent=None, filters=None, splashscreen=None):
	if not parent:
		qapp = QtGui.QApplication([])

	from qshot.qt import style
	from .gui import window as win
	reload(win) # gui code must be reloaded after we've changed USE_APP to True

	app = QClockApp()
	style.applyQshotStyle()

	window = win.QClockWindow2(None, app)
	window.app = app
	app.window = window
	window.dateChangedSignal.connect(lambda x: app.set_context(date=x))
	window.userChangedSignal.connect(lambda x: app.set_context(user=x))
	window.submitSignal.connect(
		lambda x: app.sync_tasks(x['success'], x['warn'], x['error']))
	window.resize(570, 741)

	if filters:
		window.load(filters)

	from qshot.lib.qdebug import widgets
	widgets.make_debug_hotkeys(window)

	window.show()
	app.set_context() # force loading gui with current date/user

	if splashscreen:
		splashscreen.hide()
		splashscreen.deleteLater()

	if not parent:
		qapp.exec_()
	return app, window