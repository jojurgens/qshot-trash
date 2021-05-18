from __future__ import print_function, absolute_import

if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	from qshot.apps.qclock import qclock_gui
	qclock_gui.show()
	sys.exit(0)

import os, sys, time
from datetime import date
_total_time = time.time()

import qshot
from qshot import application
from qshot import icons2 as qicons
from qshot.qt.widgets import separator
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
import qshot.qt.qthelpers as qth

from .ui import header_ui, summary_ui, add_task_row_ui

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
			self._user = qshot.LoggedInUser.user
		except:
			self._user = ''

		self.centralWidget = QtGui.QWidget(self)
		self.setCentralWidget(self.centralWidget)
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.centralWidget.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.centralWidget.setContentsMargins(0,0,0,0)
		self.setWindowIcon(qicons.launcher.tripleclock.QIcon)
##
##		self.header = header_ui.Ui_Form()
##		self.header.setupUi(self)
##		self.mainLayout.addLayout(self.header.verticalLayout_2)
##		self.header.widget.setFixedHeight(72)
##		self.mainLayout.addWidget(separator.Separator(self))

		if SEPARATE_HEADER_CLASS:
			self.header = Header(self, self._user, self._date)
			self.header.changedDate.connect(self.setDate)
			self.header.changedUser.connect(self.setUser)
			self.mainLayout.addLayout(self.header.ui.mainLayout)
			self.header.ui.widget.setFixedHeight(72)
		else:
			self._setupHeader()
			#self.mainLayout.addWidget(separator.Separator(self))



		self.innerLayout = QtGui.QVBoxLayout()
		w = 15
		self.innerLayout.setContentsMargins(w,w,w,w)
		self.mainLayout.addLayout(self.innerLayout)

		if SHOW_OTHER_TASKS:
			self.otherTasks = OtherTasksWidget(self)
			self.otherTasks.setEnabled(False)
			self.innerLayout.addWidget(self.otherTasks)
			self.innerLayout.addWidget(separator.Separator(self))
			self.otherTasks.setFixedHeight(165)

		self.summaryWidget = SummaryWidget(self)
		self.innerLayout.addWidget(self.summaryWidget)
		self.injectQshot()
		self.settings = self.app.preferences2018

	def _setupHeader(self):
		self.ui = self.header = header_ui.Ui_Form()
		self.header.setupUi(self)
		self.mainLayout.addLayout(self.header.mainLayout)
		self.header.widget.setFixedHeight(72)


		self.ui.logoButton.setIcon(qicons.launcher.tripleclock.QIcon)
		self.ui.widget.setStyleSheet('background-color:#243961')
		#self.mainLayout.addLayout(self.header.verticalLayout_2)
		#self.ui.widget.setFixedHeight(72)
		#self.mainLayout.addWidget(separator.Separator(self))
		user, date = self._user, self._date
		if user:
			self.ui.userCombo.setup(user.login)
		self.ui.userCombo.userSelectedSignal.connect(self.setUser)
		qth.setValue(self.ui.dateEdit, date)
		def dateChanged(x):
			self.setDate(x.toPyDate())
		self.ui.dateEdit.dateChanged.connect(dateChanged)


	def injectQshot(self):
		"""
		Creates a standalone TaskWork page. By default, this is parented to a
		 window, but we'll reparent the widgets we want from it and keep the
		window hidden"""

		w = application.EntityWindow.taskwork(has_sidebar=False,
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
												  'showSwitchWidget': False})
		self._qshotWindow = w
		self.grid = w.page.PANELS._mainGrid()
		self.toolbar = w.page.PANELS.mainPage.toolBar
		self.page = w.page

		self.summaryWidget.grid = self.grid
		self.summaryWidget.page = self.page

		self.grid.signal_gridSelectionChanged.connect(
			lambda x: self.summaryWidget.refresh())
		self.grid._dataSavedSignal.connect(
			lambda x: self.summaryWidget.refresh())


		self.innerLayout.insertWidget(0, self.toolbar)
		self.innerLayout.insertWidget(1, self.grid.VIEW)

		self.toolbar.megaWidget.userLabel.hide()
##		self.toolbar.megaWidget.userWidget.hide()
		self.toolbar.megaWidget.addButton.setText('Add')

	def load(self, filters=None):
		if not filters:
			filters = {
				'conditions': {
					'conditions': [
						{'_hello': u'standalone/TaskWork/SideBar/bx/username/e789',
						 'conditions': [['username', 'is', self.user],
										['date', 'is', self._date]],
						 'operator': 'all'}]}}

		self.page.loadManager.gigaLoad(filters)
		self.summaryWidget.refresh()

	def reload(self):
		self.page.reloadGridFromPage()

	def _fuckFail(self):
		raise ArithmeticError('Hey ho')

	def setUser(self, user):
		self.user = user['shortname']
		self.load()

	def setDate(self, date):
		self.date = date
		self.load()

class Header(QtGui.QWidget):
	changedUser = QtCore.Signal(object)
	changedDate = QtCore.Signal(object)

	def __init__(self, parent, user, date):
		super(Header, self).__init__(parent)
		self.ui = header_ui.Ui_Form()
		self.ui.setupUi(self)
		self.ui.widget.setFixedHeight(72)

		self.ui.logoButton.setIcon(qicons.launcher.tripleclock.QIcon)
		self.ui.widget.setStyleSheet('background-color:#243961')
		#self.mainLayout.addLayout(self.header.verticalLayout_2)
		#self.ui.widget.setFixedHeight(72)
		#self.mainLayout.addWidget(separator.Separator(self))

		if user:
			self.ui.userCombo.setup(user.login)
		self.ui.userCombo.userSelectedSignal.connect(self.changedUser)
		qth.setValue(self.ui.dateEdit, date)
		def dateChanged(x):
			self.changedDate.emit(x.toPyDate())
		self.ui.dateEdit.dateChanged.connect(dateChanged)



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
			self.ui.l_total.setText('Total: %.1f hrs' % totaTotal)
		else:
			self.ui.l_total.setText('')


class OtherTasksWidget(QtGui.QWidget):
	def __init__(self, parent):
		super(OtherTasksWidget, self).__init__(parent)
		from . import _OTHER_TASKS
		self.ui = add_task_row_ui.Ui_Form()
		self.ui.setupUi(self)
		for task in _OTHER_TASKS:
			self.ui.SelectTaskCombo.addItem(task)


def show(filters=None, parent=None, standalone=True):
	from qshot.core.application import Application
	#qshot.startup.create_demo_project()
	if standalone:
		app = Application(parent_app=None, parent_widget=None,
						  project='', errorlogger='rollbar', registry=None,
						  save_settings_on_close=False, overrides=None,
						  id_2018=('qclock', '1.0'), save_prefs_to_db=False)
		qapp = QtGui.QApplication([])
		from qshot.qt import style
		style.applyQshotStyle()
		appStyle = qapp.styleSheet()
		appStyle += """
		QLineEdit {{
			border: 1px solid rgb({0},{0},{0});
		}}
		QComboBox {{
			border: 1px solid rgb({0},{0},{0});
			background-color: 1px solid rgb(55,55,55);
		}}
		QPushButton {{
			border: 1px solid rgb({0},{0},{0});
		}}
		""".format(75)
		qapp.setStyleSheet(appStyle)
	else:
		app = qshot.core.get_app_from_parent(parent)

	#style.applyQshotStyle()
	#qshot.wing()

	window = QClockWindow(parent, app)
	window.setWindowTitle('QCock')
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

		window.show()
		sys.exit(qapp.exec_())
	return window