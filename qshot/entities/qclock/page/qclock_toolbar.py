from qshot.qsix import range2

import datetime as dt
import qshot
import qshot.icons2 as qicons
import qshot.lib.helpers as h
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.style as qtstyle
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
from qshot import loggers2 as loggers
import qshot.entities.work.page.work_toolbar
import qshot.apps.qclock.config as clockconfig
from qshot.gui import toolbar3

if 0:
	from qshot.apps.qclock.app import QClock # type hint helper


LOG = loggers.getLogger(__name__)

BLUE_BUTTON = """
QPushButton {
	padding: 10px;
	margin-right: 10px;
	padding-left: 25px;
	padding-right: 25px;
	font-weight: bold;
	background: #4479BA;
	color: #FFF;
	border: solid 1px #20538D;
	border-radius: 4px;
}
QPushButton::hover {
	background: orange;
	color: black;
}
QPushButton::checked {
	background: #4479BA;
	color: white;
}"""
GREY_BUTTON = BLUE_BUTTON.replace('25px;', '10px;').replace('#4479BA', 'grey')
_SPACER_WIDTH = 50

class ToolBar(toolbar3.ToolBar):
	_log = loggers.getLogger(__name__)
	submitButtonClicked = QtCore.Signal()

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

		#if qshot.DEBUGMODE:
		#	from qshot.lib.qdebug.widgets import build_debugbar
		#	bar = build_debugbar(self)
		#	self.mainLayout.addWidget(bar)
		#	self.mainLayout.addWidget(QtGui.QLabel('   '))

		# Stupid Qt not expanding enough with just one spacer
		qtw2.Widget(
			self, sizePolicy=[QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum],
			parentLayout=self.mainLayout
		)
		"""
		buttColor = 'grey'
		b = qtw.PushButton(self, '  Recent ',
						   tip=("Add Qshot tasks you've logged hours on recently"),
						   styleSheet = BLUE_BUTTON,
						   visible = qshot.DEBUGMODE,
						   parentLayout=self.mainLayout)
		b.clicked.connect(lambda: self.showRecentTasksDialog(b))

		qtw2.Widget(width=10, parentLayout=self.mainLayout)

		b = qtw.PushButton(self, '  My Tasks ',
						   tip=('Add tasks that have been assigned to you'),
						   styleSheet = qtstyle.STYLESHEET.BUTTON_CSS[buttColor],
						   visible = qshot.DEBUGMODE,
						   parentLayout=self.mainLayout)
		b.clicked.connect(lambda: self.showUserTasksDialog(b))
		qtw2.Widget(width=10, parentLayout=self.mainLayout)
		"""
		b = qtw.PushButton(self, 'Copy Previous',
						   styleSheet =  """
QPushButton {
	padding: 5px;
	margin-right: 10px;
	padding-left: 10px;
	padding-right: 10px;
	font-weight: bold;
	background: rgb(100,100,100);
	color: #FFF;
	border: solid 1px #20538D;
	border-radius: 4px;
}
QPushButton::hover {
	background: orange;
	color: black;
}
QPushButton::checked {
	background: #4479BA;
	color: white;
}""",
		parentLayout=self.mainLayout)
		qtw2.Widget(width=10, parentLayout=self.mainLayout)
		b.clicked.connect(lambda: self.copyPrevious(self))

		qtw.PushButton(
			self, 'Add Activities',
			clicked = self.addActivities,
			styleSheet = BLUE_BUTTON,
			parentLayout=self.mainLayout
		)

		butt = qtw.PushButton(
			self, 'Submit',
			clicked=self.submitButtonClicked,
			icon = qicons.icons.angel2.QIcon,
			styleSheet = """
QPushButton {
	padding: 5px;
	margin-right: 10px;
	padding-left: 10px;
	padding-right: 10px;
	font-weight: bold;
	background: #4479BA;
	color: #FFF;
	border: solid 1px #20538D;
	border-radius: 4px;
}
QPushButton::hover {
	background: orange;
	color: black;
}
QPushButton::checked {
	background: #4479BA;
	color: white;
}""",
			#clicked = self.approveButtonClicked.emit,
			parentLayout = self.mainLayout
		)
		butt.setIconSize(QtCore.QSize(24, 24))

	def add_spacer(self, *x, **xx):
		pass

	def hideEmptyChanged(self, state):
		LOG.nag('hide_empty_changed')
		app = qshot.get_app(self) # type: qshot.apps.qclock.app.QClock
		app.message_from_child(clockconfig.constants.HIDE_EMPTY_CHANGED,
							   hide_empty=state)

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

	def _addToolBarItemsLast(self):
		pass

class WeekSelector(QtGui.QWidget):
	def __init__(self, parent):
		super(WeekSelector, self).__init__(parent)
		self.setObjectName('WeekSelector')
		if 'dev' in __file__.lower():
			self.setToolTip('qshot.entities.qclock.page.qclock_toolbar.WeekSelector')

		self.app = qshot.connect_app(self) # type: QClock
		self.app.subscribe(self, 'date')

		with qtw2.HBoxLayout(self) as self.mainLayout:
			self._setPrevious = qtw2.PushButton(
				self, text='<', flat=True, width=20,
				clicked=lambda: self.stepWeek(-1)
			)
			self._setNext = qtw2.PushButton(
				self, text='>', flat=True, width=20,
				clicked=lambda: self.stepWeek(1)
			)
			self._combo = WeekCombo(self)
			self._combo.currentIndexChanged.connect(self.weekChangedCOCK)
			self._combo.weekComboChanged.connect(self.weekChanged)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(0)

	def stepWeek(self, direction):
		self._combo.stepWeek(direction)

	def propsChanged(self, props):
		LOG.debug("propsChanged: '%s' (%s)" % (self.objectName(), self))
##		for index in self._combo.
##		self._combo.setCurrentIndex(props['_pushed']-1)
		self._combo.selectWeekByStartDate(props['date'])

	def weekChangedCOCK(self, num):
		LOG.debug('weekChanged')
		#week = index+1
		index = self._combo.model().index(num, 0)
		dates = index.data(Qt.UserRole)
##		self.app.message_from_child(clockconfig.constants.WEEK_CHANGED, week=index+1)
##		self.app.message_from_child(
##			clockconfig.constants.DATES_CHANGED, start=dates[0], end=dates[1]
##		)

	def weekChanged(self, dates):
		self.app.message_from_child(
			clockconfig.constants.DATES_CHANGED, start=dates[0], end=dates[1]
		)


class WeekCombo(qtw2.Combo):
	weekComboChanged = QtCore.Signal(tuple)

	def __init__(self, parent):
		super(WeekCombo, self).__init__(parent)
		self.date_to_index_map = {}  # Added to map date ranges to indices
##		if qshot.DEBUGMODE:
##			self.setToolTip('qshot.entities.qclock.page.qclock_toolbar.WeekCombo')
		today = dt.date.today()
		currentWeek = today.isocalendar()[1]
		for year in (2023, 2024):
			for week in range2(1, 53):
				dates = h.days_in_week(year, week)
				text = '%i (%s - %s, %s)' % (
				    week,
				    dates[0].strftime('%b %d'),
				    dates[1].strftime('%b %d'),
				    dates[1].strftime('%Y'),
				)
				item = QtGui.QStandardItem(text)
				item.setData(dates, Qt.UserRole)
				self.model().appendRow(item)
				if week == currentWeek and dates[0].year == dt.date.today().year:
					font = item.font()
					font.setBold(True)
					item.setFont(font)
					item.setForeground(QtGui.QColor('yellow'))
		self.view().setMinimumWidth(150)
		self.currentIndexChanged.connect(self._currentIndexCHanged)

	def selectWeekByStartDate(self, date):
		"""Selects the week in the combo box that starts with the given date."""
		if isinstance(date, dt.datetime):
			date = date.date()
		for i in range(self.model().rowCount()):
			item = self.model().item(i)
			week_dates = item.data(Qt.UserRole)
			if date >= week_dates[0] and date <= week_dates[1]:
				print(i, week_dates[0] <= week_dates[1], week_dates)
				self.setCurrentIndex(i)
				break

	def stepWeek(self, direction):
		idx = self.currentIndex()
		self.setCurrentIndex(idx + direction)
##		dates = self.currentData()
##		self.selectWeekByStartDate(dates[0])
##		self.setCurrentIndex(idx + direction)

	def _currentIndexCHanged(self, num):
		item = self.model().item(num)
		self.weekComboChanged.emit(item.data(Qt.UserRole))


	"""
	if clockconfig.SUBSCRIBE:
		def propsChanged(self, props):
			LOG.debug("propsChanged: '%s' (%s)" % (self.objectName(), self))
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
