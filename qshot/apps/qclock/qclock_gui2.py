# -*- coding: utf-8 -*-

"""
Refactoring QClock gui so that as much database logic as possible is
lifted to the parent app, whereas the gui knows as little as possible
about what happens outside.

This has the old and new ways of doing things interleaved, with
qshot.apps.qclock.config.USE_APP deciding what version of the system
to use.
"""
from __future__ import print_function, absolute_import, division

import os, sys, time
from datetime import date, timedelta
_total_time = time.time()

import qshot
from qshot import application
from qshot import icons2 as qicons
from qshot.qt.widgets import separator
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.gpl.message as msg
import qshot.qt.spyder.icon_manager as ima
import qshot.lib.debug
from . import config as cnf

from qshot.apps.qclock.ui import header_ui, summary_ui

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

class QClockWindow2(QtGui.QMainWindow):
	dateChangedSignal = QtCore.Signal(object)
	userChangedSignal = QtCore.Signal(object)
	submitSignal = QtCore.Signal(dict)

	def __init__(self, parent, app):
		super(QClockWindow2, self).__init__(parent)
		set_windows_app_id('QClock')
		self.setWindowIcon(qicons.launcher.tripleclock.QIcon)

		self.app = app
		if not cnf.USE_APP:
			self._date = date.today()
			try:
				self._user = qshot.LoggedInUser.data
			except:
				self._user = ''

		self._popup = None

		self.centralWidget = qtw.Widget(self,
		                                styleSheet = "QToolTip {color: black}",
		                                contentsMargins = (0,0,0,0))
		self.setCentralWidget(self.centralWidget)

		self.mainLayout = qtw.VBoxLayout(contentsMargins = (0,0,0,0))
		self.centralWidget.setLayout(self.mainLayout)

		if SEPARATE_HEADER_CLASS:
			self.header = Header(self, self._user, self._date)
			if cnf.USE_APP:
				self.header.dateChanged.connect(self.dateChangedSignal)
				self.header.userChanged.connect(self.userChangedSignal)
				self.header.submitClicked.connect(self.submit)
				#self.header.reloadClicked.connect(self.reload)
			else:
				self.header.dateChanged.connect(self.setDate)
				self.header.userChanged.connect(self.setUser)
				self.header.submitClicked.connect(self.submit)
				self.header.reloadClicked.connect(self.reload)
			#self.mainLayout.addLayout(self.header.ui.mainLayout)
			self.header.ui.widget.setFixedHeight(80)
			self.mainLayout.addWidget(self.header)
		else:
			self._setupHeader()

		self.setWindowTitle(u'QClock Beta (Qshot %s)' % qshot.__version__)
		self.setWindowIcon(qicons.launcher.clock.QIcon)

		self.innerLayout = QtGui.QVBoxLayout()
		w = 15
		self.innerLayout.setContentsMargins(w,w,w,w)
		self.mainLayout.addLayout(self.innerLayout)

		self.taskFrame = self._setupQshotFrame(TaskWorkFrame)
		self.workFrame = self._setupQshotFrame(WorkFrame)
		self.workFrame.showPopupMessageSignal.connect(self.showPopupMessage)
		if HIDE_QSHOT_TASKS:
			self.taskFrame.hide()
		else:
			self.workFrame.setMaximumHeight(200)

		self.summaryWidget = SummaryWidget(self)
		self.innerLayout.addWidget(self.summaryWidget)
		if not cnf.USE_APP:
			self.settings = None

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

		##from qshot.qt.qthelpers import addWidgetToolTips
		##addWidgetToolTips(self)

	if cnf.USE_APP:
		@property
		def _date(self):
			return self.app.date
		@property
		def _user(self):
			return self.app.user
	"""
	if not SEPARATE_HEADER_CLASS:
		def _setupHeader(self):
			self.header = header_ui.Ui_Form()
			self.header.setupUi(self)
			self.mainLayout.addLayout(self.header.mainLayout)
			self.header.widget.setFixedHeight(72)

			self.header.logoButton.setIcon(qicons.launcher.clock.QIcon)
			#self.header.widget.setStyleSheet('background-color:#243961')
			user, date = self._user, self._date
			if user:
				self.header.userCombo.setup(user['login'])

			qth.setValue(self.header.dateEdit, date)
			self.header.dateEdit.setMaximumDate(date.today())

			if cnf.USE_APP:
				self.header.userCombo.userSelectedSignal\
				    .connect(self.userChanged)
				self.header.dateEdit.dateChanged\
				    .connect(lambda x: self.dateChanged(x.toPyDate()))
			else:
				self.header.userCombo.userSelectedSignal.connect(self.setUser)
				self.header.dateEdit.dateChanged.connect(lambda x: self.setDate(x.toPyDate()))

			self.header.submitButton.clicked.connect(self.submit)
			self.header.reloadButton.clicked.connect(self.reload)

			self.header.datePrevious.clicked.connect(self.header.dateEdit.stepDown)
			self.header.dateNext.clicked.connect(self.header.dateEdit.stepUp)
	"""
	def _setupQshotFrame(self, cls):
		widget = cls(self, self.app, self._user, self._date)
		self.innerLayout.addWidget(widget)
		if SEPARATE_HEADER_CLASS:
			self.header.userChanged.connect(
				lambda usr: widget._userChanged(usr))
		else:
			self.header.userCombo.userSelectedSignal.connect(
				lambda usr: widget._userChanged(usr))

		widget.gridSelectionChangedSignal.connect(self.refreshSummary)
##		widget.dataSavedSignal.connect(lambda *x: self.refreshSummary())
		return widget

##	if cnf.USE_APP:
##		def _onDataChanged(self, column, rows, value, caller='', highlight=False, hello=''):
##			self

	def setContext(self, context):
		self.context = context
		self.header.setContext(context)
		self.taskFrame.contextChanged(context)
		self.workFrame.contextChanged(context)
		self.refreshSummary()

	if not cnf.USE_APP:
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

	def refreshSummary(self):
		self.summaryWidget.refresh(tasks = self.taskFrame.page.ENTITY_LIST2,
								   tasksSelected = self.taskFrame.page.selectedEntities(),
								   activities = self.workFrame.page.ENTITY_LIST2,
								   activitiesSelected = self.workFrame.page.selectedEntities(),
		                           date = self._date)

	def _fuckFail(self):
		raise ArithmeticError('Hey ho')

	if not cnf.USE_APP:
		def setUser(self, user):
			LOG.debug('setUser %s' % user)
			self._user = user
			self.taskFrame.setUser(user)
			self.workFrame.setUser(user)
			self.refreshSummary()

		def setDate(self, date):
			LOG.debug('setDate %s' % date)
			self._date = date
			self.taskFrame.setDate(date)
			self.workFrame.setDate(date)
			self.refreshSummary()

	def showPopupMessage(self, text, timeout=1500):
		if self._popup:
			self._popup.hide()
			self._popup.deleteLater()
		self._popup = msg.PopupMessageWidget(self)
		self._popup.showMessage(text, timeout=1500)
		self._popup.updatePosition(QtCore.QPoint((self.width()//2), 20))

	def submit(self):
		LOG.debug('Submit Qshot tasks to Qore')
		if not cnf.USE_APP:
			def callback():
				self.showPopupMessage('Synced hours')
				self.reload()
			submit_to_core(self, self._user['id'], self._date,
				           self.taskFrame.page.ENTITY_LIST2,
				           callback)
			return

		parent = self

		all_work = list(self.context.tasks) + self.context.activities
		total = sum([float(t['hours'] or 0) for t in all_work])

		if total >= 9:
			reply = QtGui.QMessageBox.question(parent,
		                                       'Working too hard?',
		                                       ("You have logged %.1f hours today."
		                                        "\nAre you sure this number is correct?" % total),
		                                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                       QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				return

		self.submitSignal.emit({
		    'success': self._submitSuccessCallback,
		    'warn': self._submitWarningCallback,
		    'error': self._submitErrorCallback
		})

	def _submitSuccessCallback(self, message=''):
		#QtGui.QMessageBox.information(self, 'Happy FuckMonkey', message)
		self.showPopupMessage('Synced hours')

	def _submitWarningCallback(self, message):
		from qshot.qt.widgets.dialogs import TextDialog
		dlg = TextDialog(self, 'Sync to Qore',
		                 headerText = 'Syncing at least some of the tasks failed',
		                 text='<pre>%s</pre>' % message,
		                 html=True)
		dlg.resize(1000, 300)
		dlg.exec_()

	def _submitErrorCallback(self, exception):
		if exception.message=='Duplicate rows error':
			msg = ("Failed to sync hours. This might be because you have duplicate"
		           " rows for the same activity in Qore. Please go to the"
		           " Qore web page and delete any extra rows there.")
			QtGui.QMessageBox.critical(self, 'Sync Error', msg)
		else:
			from qshot.lib.qdebug.widgets import showTracebackDialog2
			showTracebackDialog2(self, exception, True)


def submit_to_core(parent, user_id, date, taskwork_rows, callback, message=''):
	LOG.debug('submit_to_core user_id={user_id}, date={date} - {count} rows'
	          .format(count=len(taskwork_rows), **locals()))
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
			from qshot.lib.qdebug.widgets import showTracebackDialog
			showTracebackDialog(parent, err, True)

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
		self.ui.label.setText(u'KuKlåkk beta')
		self.ui.widget.setStyleSheet('background-color:#60141e')

		#self.mainLayout.addLayout(self.ui.mainLayout)
		self.header.widget.setFixedHeight(72)

		self.ui.logoButton.setIcon(qicons.launcher.clock.QIcon)
		#user, date = self._user, self._date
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

	def setContext(self, context):
		qth.setValue(self.ui.dateEdit, context.date, blockSignals=True)
		# FixMe: refresh user


class TaskWorkFrame(QtGui.QFrame):
	gridSelectionChangedSignal = QtCore.Signal(dict)
	dataSavedSignalFromQlockPanel = QtCore.Signal(str, object)
	_qshotClass = application.EntityWindow.taskwork
	_title = 'Qshot Tasks'
	_what = 'Tasks'
	if cnf.CREATE_PAGE_DIRECTLY:
		from qshot.entities.taskwork.page.taskwork_page import Page as _pageClass


	def __init__(self, parent, app, user, date, showSubmitButton=False):
		super(TaskWorkFrame, self).__init__(parent)
		self.app = app
		self._user = user
		self._date = date

		self.setFrameShape(QtGui.QFrame.NoFrame)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)
			with qtw.HBoxLayout() as topHorizontalLayout:
				self._makeLabel(self._title)
				topHorizontalLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
															  QtGui.QSizePolicy.Minimum))

				if qshot.DEBUGMODE:
					qshot.lib.debug.build_logwindow_button(self, topHorizontalLayout)
					qshot.lib.debug.build_reload_button(self, topHorizontalLayout)
					qshot.lib.debug.build_wing_button(self, topHorizontalLayout)

				self.toogleToolbarButton = qtw.PushButton(self, clicked=self.toggleToolbar)

			self.innerLayout = QtGui.QVBoxLayout()
			self.mainLayout.addLayout(self.innerLayout)
			self.innerLayout.setContentsMargins(20, 0, 0, 0)

		self.injectQshot()
		self.toggleToolbar(hide=True)

	if cnf.USE_APP:
		def contextChanged(self, context):
			self.page.pageGrid.LOADER.fillGrid(context.tasks)
	else:
		def load(self, filters=None):
			LOG.debug('load %s' % filters)
			if not filters:
				filters = {
					'conditions': {
					    'conditions': [
					        {'_hello': u'qcock/e729',
					         'conditions': [['user_id', 'is', self._user['id']],
					                        ['date', 'is', self._date]],
					         'operator': 'all'}]}}

			LOG.info('load TaskWorkFrame: %s' % filters)
			self.page.loadManager.gigaLoad(filters)

	def injectQshot(self):
		"""
		Very hacky:
		Creates a standalone TaskWork page, which is what we use as the main
		task list in the QClock gui. By default, this is parented to a
		window, but we'll reparent the widgets we want from it into the QClock
		layout,  and keep the original parent window hidden
		"""
		if cnf.PASS_APP_TO_PAGES and cnf.CREATE_PAGE_DIRECTLY:# and self._what=='Tasks':
			self.buildPage()
			return
		args = dict(has_sidebar=False,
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
		if cnf.PASS_APP_TO_PAGES:
			args['QCLOCK_OVERRIDE_APP'] = self.app
		w = self._qshotClass(**args)

		self.grid = w.page.PANELS._mainGrid()
		self.toolbar = w.page.PANELS.mainPage.toolBar
		self.page = w.page

		#if cnf.USE_APP and not cnf.CREATE_PAGE_DIRECTLY:
		#	# disconnect signal to normal QWshot grid's save handling and replace with qclock spscific one
		#	# Original is in entity_grid_save_refactor.py
		#	self.grid.signal_modelDataEdited.disconnect(self.grid._onDataChanged)
		#	self.grid.signal_modelDataEdited.connect(lambda *x: self._modelDataEdited(*x))
        #
		#	self.grid._dataSavedSignalFromPageGrid.connect(
		#	    lambda *x: self.dataSavedSignal.emit(*x))
        #
		self.grid.signal_gridSelectionChanged.connect(
		    self.gridSelectionChangedSignal)

		self.innerLayout.addWidget(self.toolbar)
		self.innerLayout.addWidget(self.grid.VIEW)

		if self.__class__ is TaskWorkFrame:
			# The main tolbar contents - with buttons and combos for adding tasks,
			# is in taskwork_create.MegaNiceToolbar
			from qshot.entities.taskwork.page import taskwork_page, taskwork_create
##			isinstance(self.toolbar.megaWidget, taskwork_create.MegaNiceToolbar)
##			isinstance(self.page, taskwork_page.Page)

	def buildPage(self):
		args = {
		    'auto_load': False,
		    'gridConfig': {'showSwitchWidget': False, 'showingInQClock': True},
		    'has_right_sidebar': False,
		    'has_sidebar': False,
		    'objectName2018': 'QClock2/TaskWork',
		    'viewLayout_box': False,
		    'viewLayout_card': False
		}
		# FixMe: Passing classes to Page is anbsolute spaghetti terror
		classes = self._pageClass._config_overrides['classes']#.copy() # ugly old spaghetti
		classes[qshot.constants.PAGE_GRID] = Grid
		page = self._pageClass(parent=self,
		                       APPX=self.app,
		                       project=qshot.config.default_projects['NO_PROJECT'],
		                       #classes = {
		                       #    qshot.constants.PAGE_GRID: Grid,
		                       #    },
		                       **args)
		isinstance(page, qshot.gui.pages.entity_page.EntityPage)
		page.config_page.has_right_sidebar = False # must be forced, fix later
		page.buildPage()
		self.grid = page.PANELS._mainGrid()
		self.toolbar = page.PANELS.mainPage.toolBar
		self.page = page
		self.toolbar.hide()

		## disconnect signal to normal QWshot grid's save handling and replace with qclock spscific one
		## Original is in entity_grid_save_refactor.py
		#self.grid.signal_modelDataEdited.disconnect(self.grid._onDataChanged)
		#self.grid.signal_modelDataEdited.connect(self._modelDataEdited)

		#self.grid._dataSavedSignalFromPageGrid.connect(
	    #    lambda *x: self.dataSavedSignal.emit(*x))
		self.grid.SHITBALL_PARTY.connect(lambda x: self._modelDataEdited(x))
		self.grid.signal_gridSelectionChanged.connect(
		    self.gridSelectionChangedSignal)

		self.innerLayout.addWidget(self.toolbar)
		self.innerLayout.addWidget(self.grid.VIEW)

		# Some stupid page arg bug - fix later
		if self.page.gui.rightPane:
			self.page.gui.rightPane.hide()

	#def _modelDataEdited(self, data):
	def _modelDataEdited(self, data):#column, entities, value, caller='', highlight=False, hello=''):
		#self.dataSavedSignalFromQlockPanel.emit(self._what, data)
		#	column = data['column']
		result = self.app.api.set_column_value(entity_type = data['rows'][0]['entity_type'],
		                                      ids = [x['id'] for x in data['rows']],
		                                      column = data['column'],
		                                      value = data['value'],
		                                      return_type = 'dict')

		# Move this to app: Returning only the changed columns AS WELL AS any
		# other affected columns - eg frames/seconds when changing cut_in/out
		changed = []
		for row in result:
			changed.append({'entity_type': row['entity_type'],
				            'id': row['id'],
				            data['column']: row[data['column']]})

		# Update the source data and delete any cached attributes on each row.
		# Todo: highligh cells
		#self._log.debug('%s - Save done - update grid' % self._logName)
		self.page.pageGrid.gridUpdater.updateRows(changed, caller='qclock._modelDataEdited')
		#self.appGrid.window.setCursor(Qt.ArrowCursor)
		#Wreturn result


##	if cnf.USE_APP:
##		def _onDataChanged(self, column, rows, value, caller='', highlight=False, hello=''):
##			# We really need a method like this on Page itself, to make it easy to
##			# to set values without having to dig through obscure private methods.
##			# Like when we want a custom gui to set values and have the grid update immediately.
##			#self._log.debug('%s - Data changed (%s)' % (self.__name__, column))
##			if not getattr(self, '_qclockRerouteSaveHack', False):
##				import entity_grid_save_refactor as save
##				result = save.GRID_onDataChanged(self, column, rows, value,
##					                             caller, highlight, hello)
##			self._dataSavedSignal.emit(self, {'column': column, 'rows': rows,
##				                              'value': value, 'result': result})

	def setUser(self, user):
		LOG.debug('setUser %s' % user)
		self._user = user
		self.toolbar.megaWidget._setUser(user)
		if not cnf.USE_APP:
			self.load()

	def setDate(self, date):
		LOG.debug('setDate %s' % date)
		self._date = date
		self.toolbar.megaWidget._date = date
		if not cnf.USE_APP:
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
	if cnf.CREATE_PAGE_DIRECTLY:
		from qshot.entities.work.page.work_page import Page as _pageClass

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

	if cnf.USE_APP:
		def contextChanged(self, context):
			self.page.pageGrid.LOADER.fillGrid(context.activities)
	else:
		def load(self, filters=None):
			LOG.info('load WorkFrame: %s (Qore activities)' % filters)
			if filters:
				self._previousFilters = filters
			else:
				filters = {
					'add_missing_days': True,
					'use_test_db': self.toolbar.useTestDatabase.isChecked(),
					'filter_days': [self._date.day],
					'conditions': {
					    'conditions': [
					        {'_hello': u'qcock/12w1',
					         'conditions': [['sheet_employee_id', 'is', self._user['fm']],
					                        ['sheet_year', 'is', self._date.year],
					                        ['sheet_month', 'is', self._date.month],
					                        {'conditions': [
					                            ['sheet_day_%i' % self._date.day, 'is_not', (None, 0)],
					                            ['sheet_day_%i_text' % self._date.day, 'is_not', (None, '')]],
					                         'operator': 'any'
					                         }],
					         'operator': 'all',
					         'HACK__DAY': self._date.day,
					         'FILTERHACK2021':[
					             ['sheet_employee_id', 'is', self._user['fm']],
					             ['sheet_year', 'is', self._date.year],
					             ['sheet_month', 'is', self._date.month],
					             {'conditions': [
					                 ['sheet_day_%i' % self._date.day, 'is', (None, 0)],
					                 ['sheet_day_%i_text' % self._date.day, 'is', (None, '')]],
					              'operator': 'all'
					              }],
					         'operator': 'all'
					         }
					    ]}}

			LOG.debug('load %s' % filters)
			self.page.loadManager.gigaLoad(filters)

	def _onSave(self, grid, args):
		self.showPopupMessageSignal.emit('Data saved to Qore')
		if not cnf.USE_APP:
			self.load()

	def _modelDataEdited(self, data):
		self.app.api.update_fm_activities(data['rows'], data['column'], data['value'])
		#self.dataSavedSignalFromQlockPanel.emit(self._what, data)
##		#	column = data['column']
##		#self.app.
##		result = self.app.api.set_column_value(entity_type = data['rows'][0]['entity_type'],
##		                                      ids = [x['id'] for x in data['rows']],
##		                                      column = column,
##		                                      value = data['value'],
##		                                      return_type = 'dict')
##
##		# Move this to app: Returning only the changed columns AS WELL AS any
##		# other affected columns - eg frames/seconds when changing cut_in/out
##		changed = []
##		for ent in result:
##			changed.append({'entity_type': ent['entity_type'],
##				            'id': ent['id'],
##				            column: ent[column]})
##
##		# Update the source data and delete any cached attributes on each row.
##		# Todo: highligh cells
##		#self._log.debug('%s - Save done - update grid' % self._logName)
##		self.page.pageGrid.gridUpdater.updateRows(changed, caller='qclock._modelDataEdited')
##		#self.appGrid.window.setCursor(Qt.ArrowCursor)
##		#Wreturn result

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


import qshot.gui.pages.entity_grid as gr

class Grid(gr.PageGrid):
	SHITBALL_PARTY = QtCore.Signal(dict)
	def __init__(self, *args, **kwargs):
		super(Grid, self).__init__(*args, **kwargs)

	def _onDataChanged(self, data):
		"""
		Intercept standard Qshot saving functionality and just push signal
		straight up to app. This is just a feeble attempt at untangling 12 years of
		spaghetti"""
		self.SHITBALL_PARTY.emit(data)


def show(filters=None, parent=None, standalone=True, splashscreen=None):
	from qshot.core.application import Application
	if standalone:
		app = Application(errorlogger='',  # rollbar
						  id_2018=('qclock', '1.0'))
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		from qshot.qt import style
		style.applyQshotStyle()
##		appStyle = qapp.styleSheet()
##		appStyle += """
##		QLineEdit {{
##			border: 1px solid rgb({0},{0},{0});
##		}}
##		QComboBox {{
##			border: 1px solid rgb({0},{0},{0});
##			background-color: 1px solid rgb(55,55,55);
##		}}
##		QPushButton {{
##			border: 1px solid rgb({0},{0},{0});
##		}}
##		""".format(75)
##		qapp.setStyleSheet(appStyle)
	else:
		app = qshot.core.get_app_from_parent(parent)

	#style.applyQshotStyle()
	#qshot.wing()

	window = QClockWindow2(parent, app)
	window.resize(570, 741)

	if filters:
		window.load(filters)

	if standalone:
		app.window = window
		from qshot.lib.qdebug import widgets
		widgets.make_debug_hotkeys(window)

		for hotkey, callback in [('F5', window.reload),
								 ('Ctrl+R', window.reload),
								 ('Ctrl+E', window._fuckFail)]:
			action = QtGui.QAction(window)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			window.addAction(action)

		window.load()
		window.show()
		if splashscreen:
			splashscreen.hide()
			splashscreen.deleteLater()

		sys.exit(qapp.exec_())
	return window