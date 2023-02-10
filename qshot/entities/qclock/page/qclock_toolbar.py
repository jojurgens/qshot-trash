from qshot.qsix import range2

import os
import datetime as dt
import qshot
import qshot.lib.helpers as h
from qshot.qt import QtCore, QtGui, QtCore
import qshot.qt.style as qtstyle
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
from qshot import loggers2 as loggers
import qshot.entities.work.page.work_toolbar
import qshot.apps.qclock.config as clockconfig

if 0:
	from qshot.apps.qclock.app import QClock # type hint helper


LOG = loggers.getLogger(__name__)

class ToolBar(qshot.entities.work.page.work_toolbar.ToolBar):
	def __init__(self, *args, **kwargs):
		super(ToolBar, self).__init__(*args, **kwargs)
		self._dialogs = {
			'recentTasks': None,
			'userTasks': None
		}


	def _addToolBarItems(self):
		self.mainLayout.addWidget(qtw.Label('Week:  '))
		self.weekWidget = WeekSelector(self)
		self.mainLayout.addWidget(self.weekWidget)

		self.mainLayout.addWidget(qtw.Label('  '))
		cb = qtw.CheckBox(self, 'Hide empty rows',
						  #clicked=self.hideEmptyChanged, # no workie, why?
						  parentLayout=self.mainLayout)
		cb.clicked.connect(self.hideEmptyChanged)

		self.mainLayout.addWidget(qtw.Label('  '))
		cb = qtw.CheckBox(self, 'Kill Qore',
						  #checked = True,
						  parentLayout=self.mainLayout)
		cb.setChecked(qshot._DEPRECATE_QORE)
		cb.clicked.connect(self.killQore)

		if qshot.DEBUGMODE and not qshot._SHOW_OLD_QCLOCK_PAGE:
			from qshot.lib.qdebug.widgets import build_debugbar
			bar = build_debugbar(self)
			self.mainLayout.addWidget(bar)
			self.mainLayout.addWidget(QtGui.QLabel('   '))

		# Stupid Qt not expanding enough with just one spacer
		qtw2.Widget(self, sizePolicy=[QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum], parentLayout=self.mainLayout)
		#qth.createSpacer(self.mainLayout, 1, 1, True)

		buttColor = 'grey'
		b = qtw.PushButton(self, '  Recent ',
						   tip=("Add Qshot tasks you've logged hours on recently"),
						   styleSheet = qtstyle.STYLESHEET.BUTTON_CSS[buttColor],
						   #clicked = self.showRecentTasksDialog,
						   parentLayout=self.mainLayout)
		b.clicked.connect(lambda: self.showRecentTasksDialog(b))

		qtw2.Widget(width=10, parentLayout=self.mainLayout)

		b = qtw.PushButton(self, '  My Tasks ',
						   tip=('Add tasks that have been assigned to you'),
						   styleSheet = qtstyle.STYLESHEET.BUTTON_CSS[buttColor],
						   #clicked = self.showUserTasksDialog,
						   parentLayout=self.mainLayout)
		b.clicked.connect(lambda: self.showUserTasksDialog(b))
		qtw2.Widget(width=10, parentLayout=self.mainLayout)

		#qtw.PushButton(self, 'Copy Previous',
		#			   clicked = self.copyPrevious,
		#			   styleSheet = qtstyle.STYLESHEET.BUTTON_CSS[buttColor],
		#			   parentLayout=self.mainLayout)
		#qtw2.Widget(width=10, parentLayout=self.mainLayout)
		#b.clicked.connect(lambda: self.copyPrevious(b))

		qtw.PushButton(self, 'Add Activities',
					   clicked = self.addActivities,
					   styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
					   parentLayout=self.mainLayout)

	def add_spacer(self, *x, **xx):
		pass

	def hideEmptyChanged(self, state):
		LOG.nag('hide_empty_changed')
		app = qshot.get_app(self) # type: qshot.apps.qclock.app.QClock
		app.message_from_child(clockconfig.constants.HIDE_EMPTY_CHANGED,
							   hide_empty=state)

	def killQore(self, state):
		LOG.nag('hide_empty_changed')
		app = qshot.get_app(self) # type: qshot.apps.qclock.app.QClock
		app.message_from_child('killQore', kill=state)

	def addActivities(self):
		self._log.debug('Show Add Activities dialog')
		app = qshot.get_app(self) # type: qshot.apps.qclock.app.QClock
		app.message_from_child(clockconfig.constants.SHOW_ADD_ACTIVITIES_DIALOG, {})

	def showRecentTasksDialog(self, parent):
		self._log.debug('Show Recent Tasks dialog')
		from qshot.apps.qclock.gui.activity_panel.gui import RecentTasksDialog
		if not self._dialogs['recentTasks']:
			self._dialogs['recentTasks'] = RecentTasksDialog(parent)
		#self._dialogs['recentTasks'].moveToMouse()
		self._dialogs['recentTasks'].show()

	def showUserTasksDialog(self, parent):
		self._log.debug('Show User Tasks dialog')
		from qshot.apps.qclock.gui.activity_panel.gui import UserTasksDialog
		if not self._dialogs['userTasks']:
			self._dialogs['userTasks'] = UserTasksDialog(parent)
		#self._dialogs['userTasks'].moveToMouse()
		self._dialogs['userTasks'].show()

	def copyPrevious(self, parent):
		self._log.debug('Copy previous week')
		app = qshot.get_app(self) # type: qshot.apps.qclock.app.QClock
		app.message_from_child(clockconfig.constants.COPY_PREVIOUS_WEEK)

class WeekSelector(QtGui.QWidget):
	def __init__(self, parent):
		super(WeekSelector, self).__init__(parent)
		self.setObjectName('WeekSelector')

		self.app = qshot.connect_app(self) # type: QClock
		if clockconfig.SUBSCRIBE:
			self.app.subscribe(self, 'week')
		else:
			self.app.register_widget('WeekSelector', self)

		with qtw2.HBoxLayout(self) as self.mainLayout:
			self._setPrevious = qtw2.PushButton(self, text='<',
												flat=True, width=20,
												clicked=lambda: self.stepWeek(-1))
			self._setNext = qtw2.PushButton(self, text='>',
											flat=True, width=20,
											clicked=lambda: self.stepWeek(1))
			self._combo = WeekCombo(self)
			self._combo.currentIndexChanged.connect(self.weekChanged)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(0)

	def stepWeek(self, direction):
		self._combo.stepWeek(direction)

	if clockconfig.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			self._combo.setCurrentIndex(props['week']-1)
	else:
		def contextChanged(self, context):
			LOG.nag('contextChanged')
			self._combo.setCurrentIndex(context.week-1)

	def weekChanged(self, index):
		LOG.debug('weekChanged')
		self.app.message_from_child(clockconfig.constants.WEEK_CHANGED, week=index+1)

class WeekCombo(qtw2.Combo):
	def __init__(self, parent):
		super(WeekCombo, self).__init__(parent)
		today = dt.date.today()
		currentWeek = today.isocalendar()[1]
		for i in range2(1, 53):
			dates = h.days_in_week(clockconfig.YEAR, i)
			text = '%i (%s - %s)' % (i,
								   dates[0].strftime('%b %d'),
								   dates[1].strftime('%b %d'))
			item = QtGui.QStandardItem(text)
			self.model().appendRow(item)
			if i==currentWeek and clockconfig.YEAR==2023:
				font = item.font()
				font.setBold(True)
				item.setFont(font)
				item.setForeground(QtGui.QColor('yellow'))
				if not qshot.DEBUGMODE:
					# Break after current wek so we don't show weeks in the future
					break
		self.view().setMinimumWidth(150)

	def stepWeek(self, direction):
		idx = self.currentIndex()
		self.setCurrentIndex(idx + direction)

	"""
	if clockconfig.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			self.setCurrentIndex(props['week']-1)
	else:
		def contextChanged(self, context):
			LOG.nag('contextChanged')
			self.setCurrentIndex(context.week-1)

	def weekChanged(self, index):
		LOG.nag('week_changed')
		qshot.get_app(self) # type: qshot.apps.qclock.app.QClock # type: QClock\
			.message_from_child(clockconfig.constants.WEEK_CHANGED, week=index+1)
	"""
