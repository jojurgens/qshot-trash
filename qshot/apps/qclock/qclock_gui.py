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

import qshot
from qshot import application
from qshot import icons2 as qicons
from qshot.qt.widgets import separator
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth
from qshot.entities.taskwork.page import taskwork_page, taskwork_create

from .ui import header_ui, summary_ui

qshot.QCLOCK_HACK = True
SHOW_OTHER_TASKS = True
SEPARATE_HEADER_CLASS = False

class QClockWindow(QtGui.QMainWindow):
	def __init__(self, parent, app):
		super(QClockWindow, self).__init__(parent)
		set_windows_app_id('QClock')
		self.app = app
		self._date = date.today()
		try:
			self._user = qshot.LoggedInUser.data
		except:
			self._user = ''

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

		self.taskFrame = TaskWorkFrame(self, self._user, self._date)
		self.innerLayout.addWidget(self.taskFrame)
		self.ui.userCombo.userSelectedSignal.connect(
			lambda usr: self.taskFrame._userChanged(usr))

		self.workFrame = WorkFrame(self, self._user, self._date)
		self.workFrame.setMaximumHeight(200)
		self.innerLayout.addWidget(self.workFrame)
		self.ui.userCombo.userSelectedSignal.connect(
			lambda usr: self.workFrame._userChanged(usr))

##		if SHOW_OTHER_TASKS:
##			self.otherTasks = OtherTasksWidget(self)
##			self.innerLayout.addWidget(self.otherTasks)
##			self.innerLayout.addWidget(separator.Separator(self))
##			self.otherTasks.setFixedHeight(165)

		self.summaryWidget = SummaryWidget(self)
		self.innerLayout.addWidget(self.summaryWidget)
		self.settings = self.app.preferences2018

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

	##def show(self):
	##	super(QClockWindow, self).show()
	##	if date.today() == date(2021, 5, 31):
	##		QtGui.QMessageBox.information(self, 'QClock not active yet',
	##									  'This is for testing only. All hours will be reset June 1st')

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
		self.ui.dateEdit.setMinimumDate(date.today()-timedelta(days=31))
		self.ui.dateEdit.setMaximumDate(date.today())
		self.ui.submitButton.clicked.connect(self.submit)
		self.ui.reloadButton.clicked.connect(lambda: self.page.reloadGridFromPage())

	def load(self, filters=None):
		self.taskFrame.load(filters)
		self.workFrame.load(filters)
		self.summaryWidget.refresh()

	def reload(self):
		self.taskFrame.page.reloadGridFromPage()
		self.workFrame.page.reloadGridFromPage()

	def _fuckFail(self):
		raise ArithmeticError('Hey ho')

	def setUser(self, user):
		self._user = user
		self.taskFrame.setUser(user)
		self.workFrame.setUser(user)

	def setDate(self, date):
		self._date = date
		self.taskFrame.setDate(date)
		self.workFrame.setDate(date)

	def submit(self):
		from qshot.qt.widgets.dialogs import TextDialog, showTraceback
		from qshot.apps.fmsync.sync_hours import ShitShakerSync

		total = sum([(t['hours'] or 0) for t in self.page.ENTITY_LIST2])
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
			#syncer.sync()
			import qshot.qt.gpl.message as msg

			self._popup = msg.PopupMessageWidget(self)
			self._popup.showMessage('Synced hours', timeout=1500)
			self._popup.updatePosition(QtCore.QPoint((self.width()//2), 20))
			self.reload()

		reply = TextDialog(self, 'Sync to Qore',
						   headerText=('Do you want to submit the following changes?'),
						   text='<pre>%s</pre>' % unicode(syncer.report()),
						   html=True,
						   acceptedCallback=callback)
		reply.resize(666, 330)
		reply.exec_()



class TaskWorkFrame(QtGui.QFrame):
	gridSelectionChangedSignal = QtCore.Signal(dict)
	dataSavedSignal = QtCore.Signal(dict)
	_qshotClass = application.EntityWindow.taskwork
	_title = 'Qshot Tasks'

	def __init__(self, parent, user, date):
		super(TaskWorkFrame, self).__init__(parent)
		self._user = user
		self._date = date

		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)
		self._makeLabel(self._title)

		self.innerLayout = QtGui.QVBoxLayout()
		self.mainLayout.addLayout(self.innerLayout)
		self.innerLayout.setContentsMargins(20, 0, 0, 0)

		self.injectQshot()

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

		self.grid.signal_gridSelectionChanged.connect(
			lambda x: self.summaryWidget.refresh())
		self.grid._dataSavedSignal.connect(
			lambda x: self.summaryWidget.refresh())
		self.innerLayout.addWidget(self.toolbar)
		self.innerLayout.addWidget(self.grid.VIEW)

##		# The main tolbar contents - with buttons and combos for adding tasks,
##		# is in taskwork_create.MegaNiceToolbar
##		isinstance(self.toolbar.megaWidget, wor.MegaNiceToolbar)
##		isinstance(self.page, taskwork_page.Page)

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
		label = QtGui.QLabel(text)
		font = QtGui.QFont()
		font.setPointSize(12)
		font.setBold(True)
		font.setWeight(75)
		label.setFont(font)
		self.mainLayout.addWidget(label)

class WorkFrame(TaskWorkFrame):
	_qshotClass = application.EntityWindow.work
	_title = 'Qore Activities'

	def load(self, filters=None):
		if not filters:
			filters = {
				'FILEMAKER_SHITHACK': True,
				'uglyHackToDealWithSamsStupidSchema': [self._date.day],
				'conditions': {
					'conditions': [
						{'_hello': u'qcock/12w1',
						 'conditions': [['sheet_employee_id', 'is', self._user['fm']],
										['sheet_year', 'is', self._date.year],
										['sheet_month', 'is', self._date.month],
										['sheet_day_%i' % self._date.day, 'is_not', None],
										],
						 'operator': 'all'}]}}

		self.page.loadManager.gigaLoad(filters)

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
		if self.tooMuchStuff:
			self.ui = summary_ui.Ui_Form()
			self.ui.setupUi(self)
		else:
			self.ui = self
			self.mainLayout = QtGui.QHBoxLayout(self)
			self.l_total = QtGui.QLabel(self)
			font = QtGui.QFont()
			font.setPointSize(13)
			self.l_total.setFont(font)
			self.l_total.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
			self.mainLayout.addWidget(self.l_total)

	def refresh(self):
		return
		tasks = self.page.ENTITY_LIST2
		tasksSelected = self.page.selectedEntities()
		if self.tooMuchStuff:
			if len(tasksSelected)==1:
				task = tasksSelected[0]
				adjust = task['days_adjust'] or 0
				bid = (task['bid_days'] or 0) + adjust
				worked = task['worked'] or 0
				remain = bid - worked

				self.ui.l_linkname.setText(task['code'])
				self.ui.l_bid_days.setText('Bid Days: %.1f d' % bid)
				self.ui.l_total_worked.setText('Total Worked: %.1f d' % worked)
				self.ui.l_remaining.setText('Remaining: %.1f d' % remain)
			else:
				for l in ('l_linkname', 'l_bid_days', 'l_total_worked', 'l_remaining'):
					getattr(self.ui, l).setText('')

			if tasksSelected:
				totalSelected = sum([(t['worked2'] or 0) for t in tasksSelected])
				self.ui.l_selected.setText('Selected: %.1f hrs' % totalSelected)
			else:
				self.ui.l_selected.setText('')

		if tasks:
			totaTotal = sum([(t['hours'] or 0) for t in tasks])
			if totaTotal < 8:
				color = ''
			elif totaTotal < 12:
				color = '<font color=orange>'
			else:
				color = '<font color=red>'

			self.ui.l_total.setText('Total: %s%.1f hrs' % (color, totaTotal))
		else:
			self.ui.l_total.setText('')



##class TaskWorkFrame(QtGui.QScrollArea):
##	def __init__(self, parent):
##		super(TaskWorkFrame, self).__init__(parent)
##		self.mainWiddget = QtGui.QWidget()
##		self.setWidget(self.mainWiddget)
##
##		self.mainLayout = QtGui.QVBoxLayout(self.mainWiddget)
##		self.mainWiddget.setLayout(self.mainLayout)
##		self._makeLabel('Qshot Tasks')
##
##		self.innerLayout = QtGui.QVBoxLayout()
##		self.mainLayout.addLayout(self.innerLayout)
##		w = 15
##		self.innerLayout.setContentsMargins(30, 0, 0, 0)



class OtherTasksWidget(QtGui.QWidget):
	def __init__(self, parent):
		super(OtherTasksWidget, self).__init__(parent)
		from . import _OTHER_TASKS
		from .ui import add_task_row_ui
		self.ui = add_task_row_ui.Ui_Form()
		self.ui.setupUi(self)
		for task in _OTHER_TASKS:
			self.ui.SelectTaskCombo.addItem(task)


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