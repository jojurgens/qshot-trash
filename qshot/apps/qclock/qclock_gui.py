# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, division

if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	from qshot.apps.qclock import qclock_gui
	qclock_gui.show()
	sys.exit(0)

import os, sys, time
from datetime import date, timedelta
_total_time = time.time()

try:
	import qshot35
except ImportError:
	sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-3.5-alpha')

import qshot
from qshot import application
from qshot import icons2 as qicons
from qshot.qt.widgets import separator
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.gpl.message as msg
from qshot.entities.taskwork.page import taskwork_page, taskwork_create
from qshot.entities.work.page import work_page, work_toolbar
import qshot.qt.spyder.icon_manager as ima

from .ui import header_ui, summary_ui

qshot.QCLOCK_HACK = True
SHOW_OTHER_TASKS = True
SEPARATE_HEADER_CLASS = False
HIDE_QSHOT_TASKS = False #'dev' in __file__ # testing something

class QClockWindow(QtGui.QMainWindow):
	def __init__(self, parent, app):
		super(QClockWindow, self).__init__(parent)
		set_windows_app_id('QClock')
		##if not self._checkDatabase():
		##	self.close()
		##	return

		self.app = app
		self._date = date.today()
		try:
			self._user = qshot.LoggedInUser.data
		except:
			self._user = ''
		self._popup = None

		self.centralWidget = QtGui.QWidget(self)
		self.centralWidget.setStyleSheet("QToolTip {color: black}")
		self.setCentralWidget(self.centralWidget)
		self.mainLayout = QtGui.QVBoxLayout()
		self.centralWidget.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.centralWidget.setContentsMargins(0,0,0,0)
		self.setWindowIcon(qicons.launcher.tripleclock.QIcon)

		if SEPARATE_HEADER_CLASS:
			self.header = Header(self, self._user, self._date)
			self.header.changedDate.connect(self.setDate)
			self.header.changedUser.connect(self.setUser)
			self.mainLayout.addLayout(self.header.ui.mainLayout)
			self.header.ui.widget.setFixedHeight(80)
		else:
			self._setupHeader()

		if qshot.LoggedInUser.shortname.lower()=='julija':
			self.setWindowTitle(u'CockBlock (Qshot %s)' % qshot.__version__)
		else:
			self.setWindowTitle(u'TripleQ (Qshot %s)' % qshot.__version__)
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
		self.settings = self.app.preferences2018

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

	def _setupHeader(self):
		self.ui = self.header = header_ui.Ui_Form()
		self.header.setupUi(self)
		self.mainLayout.addLayout(self.header.mainLayout)
		self.header.widget.setFixedHeight(72)

		self.ui.logoButton.setIcon(qicons.launcher.clock.QIcon)
		#self.ui.widget.setStyleSheet('background-color:#243961')
		user, date = self._user, self._date
		if user:
			self.ui.userCombo.setup(user['login'])
		self.ui.userCombo.userSelectedSignal.connect(self.setUser)

		qth.setValue(self.ui.dateEdit, date)
		def dateChanged(x):
			self.setDate(x.toPyDate())
		self.ui.dateEdit.dateChanged.connect(dateChanged)
		self.ui.dateEdit.setMaximumDate(date.today())
		self.ui.submitButton.clicked.connect(self.submit)
		self.ui.reloadButton.clicked.connect(self.reload)

		self.ui.datePrevious.clicked.connect(self.ui.dateEdit.stepDown)
		self.ui.dateNext.clicked.connect(self.ui.dateEdit.stepUp)

	def _setupQshotFrame(self, cls):
		widget = cls(self, self._user, self._date)
		self.innerLayout.addWidget(widget)
		self.ui.userCombo.userSelectedSignal.connect(
			lambda usr: widget._userChanged(usr))
		widget.gridSelectionChangedSignal.connect(self.refreshSummary)
		widget.dataSavedSignal.connect(self.refreshSummary)
		return widget


	def load(self, filters=None):
		self.taskFrame.load(filters)
		self.workFrame.load(filters)
		self.refreshSummary()

	def reload(self):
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

	def setUser(self, user):
		self._user = user
		self.taskFrame.setUser(user)
		self.workFrame.setUser(user)
		self.refreshSummary()

	def setDate(self, date):
		self._date = date
		self.taskFrame.setDate(date)
		self.workFrame.setDate(date)
		self.refreshSummary()

	def submit(self):
		from qshot.qt.widgets.dialogs import TextDialog, showTraceback
		from qshot.apps.fmsync.sync_hours import ShitShakerSync

		total = sum([(t['hours'] or 0) for t in self.taskFrame.page.ENTITY_LIST2])
		if total >= 9:
			reply = QtGui.QMessageBox.question(self,
											   'Working too hard?',
											   ("You have logged %.1f hours today."
												"\nAre you sure this number is correct?" % total),
											   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
											   QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				return
		try:
			syncer = ShitShakerSync(self._user['id'], self._date)
		except Exception as err:
			if err.message=='Duplicate rows error':
				msg = ("Failed to sync hours. This might be because you have duplicate"
				       " rows for the same activity in Qore. Please go to the"
				       " Qore web page and delete any extra rows there.")
				QtGui.QMessageBox.critical(self, 'Sync Error', msg)
				return
			else:
				showTraceback(self, err, True)

		if not syncer.qs_hours:
			QtGui.QMessageBox.information(self, 'Nada', 'Nothing to do here')
			return

		text = syncer.report()
		print(text)
		def callback(*x):
			try:
				syncer.sync()
			except Exception as err:
				showTraceback(self, err, True)
			self.showPopupMessage('Synced hours')
			#syncer.sync()
			self.reload()

		reply = TextDialog(self, 'Sync to Qore',
						   headerText=('Do you want to submit the following changes?'),
						   text='<pre>%s</pre>' % unicode(syncer.report()),
						   html=True,
						   acceptedCallback=callback)
		reply.resize(666, 330)
		reply.exec_()

	def showPopupMessage(self, text, timeout=1500):
		if self._popup:
			self._popup.hide()
			self._popup.deleteLater()
		self._popup = msg.PopupMessageWidget(self)
		self._popup.showMessage(text, timeout=1500)
		self._popup.updatePosition(QtCore.QPoint((self.width()//2), 20))


	##def _checkDatabase(self):
	##	# Check database connection
	##	from qshot.gui.misc import test_database_connection, show_database_error
	##	from qshot.apps.fmsync.filemaker import connect_fm
	##	try:
	##		connect_fm()
	##	except Exception as err:
	##		show_database_error(self, 'connection', err,
	##	                        which_database='Qore/FileMaker')
	##		return False
	##	return test_database_connection(self)



class TaskWorkFrame(QtGui.QFrame):
	gridSelectionChangedSignal = QtCore.Signal(dict)
	dataSavedSignal = QtCore.Signal(dict)
	_qshotClass = application.EntityWindow.taskwork
	_title = 'Qshot Tasks'
	_what = 'Tasks'

	def __init__(self, parent, user, date, showSubmitButton=False):
		super(TaskWorkFrame, self).__init__(parent)
		self._user = user
		self._date = date

		self.setFrameShape(QtGui.QFrame.NoFrame)
		with qtw.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)
			with qtw.HBoxLayout() as topHorizontalLayout:
				self._makeLabel(self._title)
				topHorizontalLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
															  QtGui.QSizePolicy.Minimum))
				self.toogleToolbarButton = qtw.PushButton(self, clicked=self.toggleToolbar)

			"""#	if showSubmitButton:
			#		self.submitButton = QtGui.QPushButton(self)
			#		topHorizontalLayout.addWidget(self.submitButton)
			#		self.submitButton.setText('Submit to Qore')# = QtGui.QPushButton(self.widget)
			#		self.submitButton.setEnabled(True)
			#		self.submitButton.setMinimumSize(QtCore.QSize(0, 32))
			#		self.submitButton.setFocusPolicy(QtCore.Qt.NoFocus)
			#		self.submitButton.setStyleSheet("QPushButton {\n"
			#"	padding: 7px;\n"
			#"	font-weight: bold;\n"
			#"    background:rgb(90,90,90);\n"
			#"    color: white;\n"
			#"    border: solid 1px #20538D;\n"
			#"    border-radius: 4px;\n"
			#" }\n"
			#"QPushButton::hover {\n"
			#"    background: orange;\n"
			#"    color:black;\n"
			#" }\n"
			#"QPushButton::pressed {\n"
			#"    background: yellow;\n"
			#"    color:black;\n"
			#" }\n"
			#"QPushButton::disabled {\n"
			#"    background: darkgrey;\n"
			#"    color:grey;\n"
			#" }\n"
			#"QToolTip {color: black; background-color: rgb(255,255,225)}")
			#		#self.submitButton.setObjectName(_fromUtf8("submitButton"))"""

			self.innerLayout = QtGui.QVBoxLayout()
			self.mainLayout.addLayout(self.innerLayout)
			self.innerLayout.setContentsMargins(20, 0, 0, 0)

		self.injectQshot()
		self.toggleToolbar(hide=True)


	def load(self, filters=None):
		if not filters:
			filters = {
				'conditions': {
					'conditions': [
						{'_hello': u'qcock/e729',
						 'conditions': [['user_id', 'is', self._user['id']],
										['date', 'is', self._date]],
						 'operator': 'all'}]}}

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
		self.grid._dataSavedSignal.connect(self.dataSavedSignal)
		self.innerLayout.addWidget(self.toolbar)
		self.innerLayout.addWidget(self.grid.VIEW)

		# The main tolbar contents - with buttons and combos for adding tasks,
		# is in taskwork_create.MegaNiceToolbar
		isinstance(self.toolbar.megaWidget, taskwork_create.MegaNiceToolbar)
		isinstance(self.page, taskwork_page.Page)

	def setUser(self, user):
		self._user = user
		self.toolbar.megaWidget._setUser(user)
		self.load()

	def setDate(self, date):
		self._date = date
		self.toolbar.megaWidget._date = date
		self.load()

	def _userChanged(self, user):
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
		self.toolbar.checkBox_FILEMAKER_SHITHACK.clicked \
			.connect(lambda: self.load(self._previousFilters))

		isinstance(self.toolbar.megaWidget, work_toolbar.MegaNiceToolbar)
		isinstance(self.page, work_page.Page)
		self.page.pageGrid._dataSavedSignal.connect(self._onSave)

	def load(self, filters=None):
		useTestDb = self.toolbar.checkBox_FILEMAKER_SHITHACK.isChecked()
		if filters:
			self._previousFilters = filters
		else:
			filters = {
				'FILEMAKER_SHITHACK': True,
				'use_test_db': useTestDb,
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

		self.page.loadManager.gigaLoad(filters)

	def _onSave(self, grid):
		self.showPopupMessageSignal.emit('Data saved to Qore')
		self.load()


"""
class Header(QtGui.QWidget):
	changedUser = QtCore.Signal(object)
	changedDate = QtCore.Signal(object)

	def __init__(self, parent, user, date):
		super(Header, self).__init__(parent)
		self.ui = header_ui.Ui_Form()
		self.ui.setupUi(self)
		self.ui.widget.setFixedHeight(72)

		self.ui.logoButton.setIcon(qicons.launcher.tripleclock.QIcon)
		self.ui.submitButton.setIcon(qicons.actions.sync.QIcon)
		#self.ui.widget.setStyleSheet('background-color:#243961')
		#self.mainLayout.addLayout(self.header.verticalLayout_2)
		#self.ui.widget.setFixedHeight(72)
		#self.mainLayout.addWidget(separator.Separator(self))

		if user:
			self.ui.userCombo.setup(user['login'])
		self.ui.userCombo.userSelectedSignal.connect(self.changedUser)
		qth.setValue(self.ui.dateEdit, date)
		def dateChanged(x):
			self.changedDate.emit(x.toPyDate())
		self.ui.dateEdit.dateChanged.connect(dateChanged)
"""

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


def show(filters=None, parent=None, standalone=True, splashscreen=None):
	from qshot.core.application import Application
	#qshot.startup.create_demo_project()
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

	window = QClockWindow(parent, app)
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