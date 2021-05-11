from __future__ import print_function, absolute_import

import os, sys, time
_total_time = time.time()

if __name__ == '__main__':
	raise RuntimeError('Use qclock.pyw')

import qshot
from qshot import application
from qshot import icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot.qt.widgets import separator

from .ui import header_ui, summary_ui, add_task_row_ui

qshot.QCLOCK_HACK = True


class QClockWindow(QtGui.QMainWindow):
	def __init__(self, parent):
		super(QClockWindow, self).__init__(parent)
		set_windows_app_id('QClock')

		self.centralWidget = QtGui.QWidget(self)
		self.setCentralWidget(self.centralWidget)
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.centralWidget.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.centralWidget.setContentsMargins(0,0,0,0)

		self.header = header_ui.Ui_Form()
		self.header.setupUi(self)
		self.mainLayout.addLayout(self.header.verticalLayout_2)
		self.header.widget.setFixedHeight(72)
		self.mainLayout.addWidget(separator.Separator(self))

		self.setWindowIcon(qicons.launcher.tripleclock.QIcon)
		self.header.logoButton.setIcon(qicons.launcher.tripleclock.QIcon)
		self.header.widget.setStyleSheet('background-color:#243961')

		self.innerLayout = QtGui.QVBoxLayout()
		w = 15
		self.innerLayout.setContentsMargins(w,w,w,w)
		self.mainLayout.addLayout(self.innerLayout)

		self.otherTasks = OtherTasksWidget(self)
		self.innerLayout.addWidget(self.otherTasks)
		self.innerLayout.addWidget(separator.Separator(self))
		self.otherTasks.setFixedHeight(165)

		self.summaryWidget = SummaryWidget(self)
		self.innerLayout.addWidget(self.summaryWidget)
		#self.summaryWidget.setFixedHeight(89)
		self.injectQshot()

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
		self.toolbar.megaWidget.userWidget.hide()
		self.toolbar.megaWidget.addButton.setText('Add')

	def load(self, filters):
		self.page.loadManager.gigaLoad(filters)
		self.summaryWidget.refresh()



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
	#qshot.startup.create_demo_project()
	if standalone:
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
	}}
	QPushButton {{
		border: 1px solid rgb({0},{0},{0});
	}}
	""".format(75)
	qapp.setStyleSheet(appStyle)

	#style.applyQshotStyle()
	#qshot.wing()

	window = QClockWindow(parent)
	window.setWindowTitle('QCock')

	window.resize(570, 741)
	window.show()

	if filters:
		window.load(filters)

	if standalone:
		from qshot.lib.qdebug import widgets
		widgets.make_debug_hotkeys(window)
		qapp.exec_()