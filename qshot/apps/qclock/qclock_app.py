# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, division


if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	from qshot.apps.qclock import qclock_app
	qclock_app.window_factory()
	sys.exit(0)

import os, sys, time
from datetime import date, timedelta
_total_time = time.time()

import qshot
from qshot.core import application2
from qshot.lib import qdebug
from qshot import application
from qshot import icons2 as qicons
from qshot.qt.window2 import FunkyWindow
from qshot.qt.widgets import separator
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.gpl.message as msg
import qshot.qt.spyder.icon_manager as ima

from .ui import header_ui, summary_ui
from . import config
config.APP_REFACTOR = True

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
	import qshot.apps.qclock.qshot_readers
	import qshot.apps.qclock.qore_readers

SHOW_OTHER_TASKS = True
SEPARATE_HEADER_CLASS = qshot.DEBUGMODE
HIDE_QSHOT_TASKS = False #'dev' in __file__ # testing something

from qshot import loggers
LOG = loggers.getLogger(__name__)

APP_REFACTOR = 'dev' in __file__

class QClockApp(application2.Application2):
	_name = 'QClock'
	_version = 1.5

	def __init__(self, window=None):
		super(QClockApp, self).__init__(window)

##		self.app = app
		self.date = date.today()
		try:
			self.user = qshot.LoggedInUser.data
		except:
			self.user = ''
		self.activities = None
		self.tasks = None

	def set_context(self):
		args = {
		    'date': self.date,
		    'user': self.user,
		    'activities': self.fetch_activities(),
		    'tasks': self.fetch_tasks()
		    }
		self.context = Context(**args)
		self.window.setContext(self.context)

	def load(self, filters=None):
		LOG.info('load %s' % filters)
		self.taskFrame.load(filters)
		self.workFrame.load(filters)
		self.refreshSummary()

	def reload(self):
		LOG.debug('reload')
		self.taskFrame.page.reloadGridFromPage()
		self.workFrame.page.reloadGridFromPage()
		self.refreshSummary()

	def setUser(self, user):
		LOG.debug('setUser %s' % user)
		self.user = user
		self.taskFrame.setUser(user)
		self.workFrame.setUser(user)
		self.refreshSummary()

	def setDate(self, date):
		LOG.debug('setDate %s' % date)
		self.date = date
		self.taskFrame.setDate(date)
		self.workFrame.setDate(date)
		self.refreshSummary()

	def fetch_tasks(self):
		filters = {
	        'conditions': {
	            'conditions': [
	                {'_hello': u'qcock/e729',
	                 'conditions': [['user_id', 'is', self.user['id']],
	                                ['date', 'is', self.date]],
	                 'operator': 'all'}]}}
		result = self.api.find('TaskWork', filters)
		return result

	def fetch_activities(self, filters=None):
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
		data = self.api.get_fmhours_normalized(filters)
		return data

	def submit(self):
		LOG.debug('Submit Qshot tasks to Qore')
		def callback():
			self.showPopupMessage('Synced hours')
			self.reload()
		submit_to_core(self, self.user['id'], self.date,
		               self.taskFrame.page.ENTITY_LIST2,
		               callback)

class Api(application2.Api2):
	def get_fmhours_normalized(self, filters):
		from qshot.apps.qclock.qshot_readers import get_fmhours_normalized
		shithack = get_fmhours_normalized(filters)
		return shithack


QClockApp._classes['api'] = Api


class Context(object):
	def __init__(self, date, user, activities, tasks):
		self.date = date
		self.user = user
		self.activities = activities
		self.tasks = tasks


def submit_to_core(parent, user_id, date, taskwork_rows, callback, message=''):
	LOG.debug('submit_to_core user_id={user_id}, date={date} - {count} rows'
	          .format(count=len(taskwork_rows), **locals()))
	from qshot.lib.qdebug.widgets import showTracebackDialog2
	from qshot.qt.widgets.dialogs import TextDialog
	from qshot.apps.qclock import sync_hours

	if not taskwork_rows:
		import qshot.reader2 as read2
		cond = {'conditions': {'conditions': [{'_hello': u'qcock/submit_to_core',
		                                       'conditions': [['user_id', 'is', user_id],
                                                ['date', 'is', date]],
                                 'operator': 'all'}]}}
		taskwork_rows = read2.GET_FUCKSHIT('TaskWork', None, cond)

	total = sum([(t['hours'] or 0) for t in taskwork_rows])

	if total >= 9:
		reply = QtGui.QMessageBox.question(parent,
										   'Working too hard?',
										   ("You have logged %.1f hours today."
											"\nAre you sure this number is correct?" % total),
										   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
										   QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.No:
			return
	try:
		if 'dev' in __file__:
			reload(sync_hours)
		syncer = sync_hours.ShitShakerSync(user_id, date)
	except Exception as err:
		if err.message=='Duplicate rows error':
			msg = ("Failed to sync hours. This might be because you have duplicate"
				   " rows for the same activity in Qore. Please go to the"
				   " Qore web page and delete any extra rows there.")
			QtGui.QMessageBox.critical(parent, 'Sync Error', msg)
			return
		else:
			showTracebackDialog2(parent, err, True)

	if not syncer.qs_hours:
		QtGui.QMessageBox.information(parent, 'Nada', 'Nothing to do here')
		return

	text = syncer.report()
	print(text)

	def dialog_callback(*x):
		try:
			syncer.sync()
			callback()
		except Exception as err:
			showTracebackDialog2(parent, err, True)

	reply = TextDialog(parent, 'Sync to Qore',
					   headerText=message or ('Do you want to submit the following changes?'),
					   text='<pre>%s</pre>' % unicode(syncer.report()),
					   html=True,
					   acceptedCallback=dialog_callback)
	reply.resize(666, 330)
	reply.exec_()


class Header(QtGui.QWidget):
	submitClicked = QtCore.Signal()
	reloadClicked = QtCore.Signal()
	dateChanged = QtCore.Signal(object)
	userChanged = QtCore.Signal(object)

	def __init__(self, parent, user, date):
		super(Header, self).__init__(parent)
		self.setFixedHeight(88)
		self.ui = self.header = header_ui.Ui_Form()

		self.header.setupUi(self)
		self.ui.label.setText('Q-COCK')

		#self.mainLayout.addLayout(self.ui.mainLayout)
		self.header.widget.setFixedHeight(72)

		self.ui.logoButton.setIcon(qicons.launcher.clock.QIcon)
		#user, date = self.user, self.date
		if user:
			self.ui.userCombo.setup(user['login'])
		self.ui.userCombo.userSelectedSignal.connect(self.userChanged)

		qth.setValue(self.ui.dateEdit, date)
		self.ui.dateEdit.dateChanged.connect(
		    lambda x: self.dateChanged.emit(x.toPyDate()))
		self.ui.dateEdit.setMaximumDate(date.today())
		self.ui.submitButton.clicked.connect(self.submitClicked)
		self.ui.reloadButton.clicked.connect(self.reloadClicked)

		self.ui.datePrevious.clicked.connect(self.ui.dateEdit.stepDown)
		self.ui.dateNext.clicked.connect(self.ui.dateEdit.stepUp)


class TaskWorkFrame(QtGui.QFrame):
	gridSelectionChangedSignal = QtCore.Signal(dict)
	dataSavedSignal = QtCore.Signal(object, dict)
	_qshotClass = application.EntityWindow.taskwork
	_title = 'Qshot Tasks'
	_what = 'Tasks'

	def __init__(self, parent, user, date, showSubmitButton=False):
		super(TaskWorkFrame, self).__init__(parent)
		self.user = user
		self.date = date

		self.setFrameShape(QtGui.QFrame.NoFrame)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)
			with qtw.HBoxLayout() as topHorizontalLayout:
				self._makeLabel(self._title)
				topHorizontalLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
															  QtGui.QSizePolicy.Minimum))

				if qshot.DEBUGMODE:
					qdebug.widgets.makeLogWindowButton(self, topHorizontalLayout)
					qdebug.widgets.makeReloadButton(self, topHorizontalLayout)
					qdebug.widgets.makeWingButton(self, topHorizontalLayout)

				self.toogleToolbarButton = qtw.PushButton(self, clicked=self.toggleToolbar)

			self.innerLayout = QtGui.QVBoxLayout()
			self.mainLayout.addLayout(self.innerLayout)
			self.innerLayout.setContentsMargins(20, 0, 0, 0)

		self.injectQshot()
		self.toggleToolbar(hide=True)


	def load(self, filters=None):
		LOG.debug('load %s' % filters)
		if not filters:
			filters = {
				'conditions': {
					'conditions': [
						{'_hello': u'qcock/e729',
						 'conditions': [['user_id', 'is', self.user['id']],
										['date', 'is', self.date]],
						 'operator': 'all'}]}}

		LOG.info('load TaskWorkFrame: %s' % filters)
		self.page.loadManager.gigaLoad(filters)

	def injectQshot(self):
		"""
		Creates a standalone TaskWork page, which is what we use as the main
		task list in the QClock gui. By default, this is parented to a
		window, but we'll reparent the widgets we want from it into the QClock
		layout,  and keep the original parent window hidden
		"""
		w = self._qshotClass(has_sidebar=False,
							 has_details=False,
							 auto_load=True,
							 viewLayout_box = True,
							 viewLayout_card = True,
							 has_tabs = False,
							 hasDetailsForm = None,
							 has_subtabs=False,
							 exec_=False,
							 show=False,
							 gridConfig={
								 'showSwitchWidget': False,
								 'showingInQClock': True})

		self.grid = w.page.PANELS._mainGrid()
		self.toolbar = w.page.PANELS.mainPage.toolBar
		self.page = w.page

		self.grid.signal_gridSelectionChanged.connect(self.gridSelectionChangedSignal)
		self.grid._dataSavedSignalFromPageGrid.connect(lambda *x: self.dataSavedSignal.emit(*x))
		self.innerLayout.addWidget(self.toolbar)
		self.innerLayout.addWidget(self.grid.VIEW)

		if self.__class__ is TaskWorkFrame:
			# The main tolbar contents - with buttons and combos for adding tasks,
			# is in taskwork_create.MegaNiceToolbar
			from qshot.entities.taskwork.page import taskwork_page, taskwork_create
			isinstance(self.toolbar.megaWidget, taskwork_create.MegaNiceToolbar)
			isinstance(self.page, taskwork_page.Page)

	def setUser(self, user):
		LOG.debug('setUser %s' % user)
		self.user = user
		self.toolbar.megaWidget._setUser(user)
		self.load()

	def setDate(self, date):
		LOG.debug('setDate %s' % date)
		self.date = date
		self.toolbar.megaWidget._date = date
		self.load()

	def _userChanged(self, user):
		LOG.debug('_userChanged %s' % user)
		self.toolbar.megaWidget._userChanged(user)

	def _makeLabel(self, text):
		label = qtw.Label(text)
		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		label.setFont(font)
		#self.mainLayout.addWidget(label)
		return label

	def toggleToolbar(self, show=None, hide=None):
		if self.toolbar.isVisible() or (hide is True and show is not True):
			self.toolbar.hide()
			self.toogleToolbarButton.setText('Add...')
			#self.toogleToolbarButton.setIcon(ima.icon2('fa.plus'))
		else:
			self.toolbar.show()
			self.toogleToolbarButton.setText('Hide')
			#self.toogleToolbarButton.setIcon(ima.icon2('fa.minus'))



class WorkFrame(TaskWorkFrame):
	_qshotClass = application.EntityWindow.work
	_title = 'Qore Activities'
	_what = 'Activities'
	showPopupMessageSignal = QtCore.Signal(unicode)

	def __init__(self, *args, **kwargs):
		super(WorkFrame, self).__init__(showSubmitButton=False, *args, **kwargs)
		self._previousFilters = None
		self.toogleToolbarButton.hide()

	def injectQshot(self, *args, **kwargs):
		super(WorkFrame, self).injectQshot(*args, **kwargs)
		#self.toolbar.useTestDatabase.clicked \ fuck
		#	.connect(lambda: self.load(self._previousFilters))

		from qshot.entities.work.page import work_page, work_toolbar
		isinstance(self.toolbar, work_toolbar.ToolBar)
		isinstance(self.page, work_page.Page)
		self.page.pageGrid._dataSavedSignalFromPageGrid.connect(self._onSave)

	def load(self, filters=None):
		LOG.info('load WorkFrame: %s (Qore activities)' % filters)
		if filters:
			self._previousFilters = filters
		else:
			filters = {
				'add_missing_days': True,
				'use_test_db': self.toolbar.useTestDatabase.isChecked(),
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

		LOG.debug('load %s' % filters)
		self.page.loadManager.gigaLoad(filters)

	def _onSave(self, grid, args):
		self.showPopupMessageSignal.emit('Data saved to Qore')
		self.load()

class SummaryWidget(QtGui.QWidget):
	tooMuchStuff = False

	def __init__(self, parent):
		super(SummaryWidget, self).__init__(parent)
		#if self.tooMuchStuff:
		#	self.ui = summary_ui.Ui_Form()
		#	self.ui.setupUi(self)
		#else:
		self.ui = self
		self.mainLayout = QtGui.QHBoxLayout(self)

		self.l_date = QtGui.QLabel(self)
		font = QtGui.QFont()
		font.setPointSize(8)
		self.l_date.setFont(font)
		self.l_date.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.mainLayout.addWidget(self.l_date)

		self.mainLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
		                                          QtGui.QSizePolicy.Minimum))

		self.l_total = QtGui.QLabel( 'balle')
		font = QtGui.QFont()
		font.setPointSize(13)
		self.l_total.setFont(font)
		self.l_total.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.mainLayout.addWidget(self.l_total)

	def refresh(self, tasks, tasksSelected, activities, activitiesSelected, date):
		#if self.tooMuchStuff:
		#	if len(tasksSelected)==1:
		#		task = tasksSelected[0]
		#		adjust = task['days_adjust'] or 0
		#		bid = (task['bid_days'] or 0) + adjust
		#		worked = task['worked'] or 0
		#		remain = bid - worked
        #
		#		self.ui.l_linkname.setText(task['code'])
		#		self.ui.l_bid_days.setText('Bid Days: %.1f d' % bid)
		#		self.ui.l_total_worked.setText('Total Worked: %.1f d' % worked)
		#		self.ui.l_remaining.setText('Remaining: %.1f d' % remain)
		#	else:
		#		for l in ('l_linkname', 'l_bid_days', 'l_total_worked', 'l_remaining'):
		#			getattr(self.ui, l).setText('')
        #
		#	if tasksSelected:
		#		totalSelected = sum([(t['worked2'] or 0) for t in tasksSelected])
		#		self.ui.l_selected.setText('Selected: %.1f hrs' % totalSelected)
		#	else:
		#		self.ui.l_selected.setText('')
		allRows = tasks + activities
		slectedRows = tasksSelected + activitiesSelected
		if allRows:
			totaTotal = sum([(float(t['hours']) or 0) for t in allRows if t['hours']])
			if totaTotal < 8:
				color = ''
			elif totaTotal < 12:
				color = '<font color=orange>'
			else:
				color = '<font color=red>'

			self.ui.l_total.setText('Total: %s%.1f hrs' % (color, totaTotal))
		else:
			self.ui.l_total.setText('')
		self.l_date.setText(date.strftime('%A, %b %d'))


def window_factory(parent=None, filters=None):
	if not parent:
		qapp = QtGui.QApplication([])

	from qshot.qt import style
	import qshot.apps.qclock.qclock_gui as gui
	config.APP_REFACTOR = True
	reload(gui) # gui code must be reloaded after we've changed APP_REFACTOR to True

	app = QClockApp()
	style.applyQshotStyle()

	window = gui.QClockWindow(None, app)
	window.app = app
	app.window = window
	window.resize(570, 741)

	if filters:
		window.load(filters)

	from qshot.lib.qdebug import widgets
	widgets.make_debug_hotkeys(window)

	if not APP_REFACTOR:
		for hotkey, callback in [('F5', window.reload),
			                     ('Ctrl+R', window.reload),
			                     ('Ctrl+E', window._fuckFail)]:
			action = QtGui.QAction(window)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			window.addAction(action)

	window.show()
	app.set_context()
	if not parent:
		qapp.exec_()
	return app, window