import datetime as dt
import logging

import qshot
import qshot.qt.all as qt
from qshot.qt.all import Qt
import qshot.qt.all as qt
from qshot import icons2 as qicons
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot import loggers
import qshot.entities.qclock.page.qclock_toolbar as qcl_tb

LOG = logging.getLogger(__name__)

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
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')
	approveButtonClicked = qt.Signal()
	submitButtonClicked = qt.Signal()
	clearButtonClicked = qt.Signal()
	hideZeroClicked = qt.Signal()

	def addItemsFirst(self):

		if self.page._isQAdminPage():
			if qshot._NAVIGATION_HELPER:
				from qshot.entities.taskworkpivot.page.taskworkpivot_page import Page # noqa
				Page._setStatus                                                       # noqa

			self.approveButton = qtw.PushButton(
				self, ' Approve',
				icon = qicons.icons.very_happy.QIcon,
				styleSheet = qcl_tb.BLUE_BUTTON,
				clicked = self.approveButtonClicked.emit,
				parentLayout = self.mainLayout
			)
			self.rejectButton = qtw.PushButton(
				self, 'Clear',
				styleSheet = GREY_BUTTON,
				clicked = self.clearButtonClicked.emit,
				parentLayout = self.mainLayout
			)
		else:
			self.submitButton = qtw.PushButton(
				self, ' Submit Hours',
				icon = qcl_tb.SUBMIT_ICON,
				styleSheet = qcl_tb.css_submit(
					padding=10, padding_right=10
					),
				clicked = self.submitButtonClicked.emit,
				parentLayout = self.mainLayout
			)

			self.approveButton = qtw.PushButton(
				self, ' Add Activities',
				#icon = qicons.icons.very_happy.QIcon,
				styleSheet = GREY_BUTTON,
				clicked = self.showAddActivitiesDialog,
				parentLayout = self.mainLayout
			)

			self.hideZero = qtw.CheckBox(
				self, 'Hide\nZero',
				clicked=self.hideZeroClicked,
				parentLayout = self.mainLayout,
				checked=True
			)

		qtw.Label(self, fixedWidth=_SPACER_WIDTH, parentLayout=self.mainLayout)

		if not self.page._isQAdminPage():
			if qshot._NAVIGATION_HELPER:
				from qshot.gui.main import QshotWindow   # noqa
				QshotWindow.showQClock                   # noqa

			self.monthSelector = MonthSelector(self)
			self.mainLayout.addWidget(self.monthSelector)

			qtw.Label(self, fixedWidth=_SPACER_WIDTH, parentLayout=self.mainLayout)


		self.summaryLabel = qtw.Label(
			self, '<br>', styleSheet='color:rgb(200,200,200);font-size:13px',
			fixedSize = (200, 40)
		)
		self.mainLayout.addWidget(self.summaryLabel)

		self.selectionLabel = qtw.Label(
			self, '<br>', fixedSize = (200, 40)
		)
		self.mainLayout.addWidget(self.selectionLabel)

	def setSummaryLabels(self, summaryText, selectionText):
		self.summaryLabel.setText(summaryText)
		self.selectionLabel.setText(selectionText)

	def showAddActivitiesDialog(self):
		if qshot._NAVIGATION_HELPER:
			from qshot.gui.main import QshotWindow                         # noqa
			from qshot.apps.qclock.app import show_qclock_window, QClock   # noqa

			QshotWindow.showQClock                                         # noqa
			show_qclock_window                                             # noqa
			QClock.add_weekview_activity                                   # noqa

		if self.page._isQAdminPage():
			entities = self.page.selectedEntities() or self.page.entities()
			dates = list(set([(x['year'], x['month']) for x in entities]))
			users = list(set([x['user']['id'] for x in entities]))
			if len(dates) != 1 or len(users) != 1:
				self.app18.show_warning(
					'Please make sure only a single user/month is loaded, or select a '
					'row for the user you want to add an activity to'
				)
				return
			else:
				date = dates[0]
				user = entities[0]['user']
		else:
			date = self.monthSelector.currentMonth()
			user = qshot._entity_hash(qshot.LoggedInUser.data)

		if not date:
			self.app18.show_warning('Select a month first')
			return

		# Use current day if selected entry is in current month,
		# or set date to first day of selected month
		today = dt.date.today()
		if today >= date <= date:
			date = today
		else:
			date = dt.date(date.year, date.month, 1)
##		now = dt.date.today()
##		if (date[0], date[1]) == (now.year, now.month):
##			date = now
##		else:
##			date = dt.date(date.year, date.month, 1)

		self.signal_command.emit(
			'showQClock', {
				'show': False,
				'showAddActivity': True,
				'date': date,
				'user': user,
				'dateConnectHackBallz': self.monthSelector.monthSelectorChanged
			})



class MonthSelector(qt.QWidget):
	monthSelectorChanged = qt.Signal(int, int)

	def __init__(self, parent):
		super(MonthSelector, self).__init__(parent)
		self.setObjectName('MonthSelector')

		with qtw.HBoxLayout(self) as self.mainLayout:
			self._combo = MonthCombo(self)
			self._combo.monthComboChanged.connect(self.monthSelectorChanged)

			self._setPrevious = qtw.PushButton(
				self, text='', flat=True, width=30,
				icon=qicons.arrow.thin_left_12,
				clicked=lambda: self.stepMonth(-1)
			)
			self._setNext = qtw.PushButton(
				self, text='', flat=True, width=20,
				icon=qicons.arrow.thin_right_12,
				clicked=lambda: self.stepMonth(1)
			)

		self.mainLayout.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(10)

	def stepMonth(self, direction):
		self._combo.stepMonth(direction)

	def currentMonth(self):
		# type: () -> dt.date
		index = self._combo.currentIndex()
		item = self._combo.model().item(index)
		if item:
			return item.data(Qt.UserRole)

class MonthCombo(qtw.Combo):
	monthComboChanged = qt.Signal(int, int)

	def __init__(self, parent):
		super(MonthCombo, self).__init__(parent)
		self.setMinimumHeight(25)
		font = self.font()
		font.setPointSize(10)
		self.setFont(font)

		now = dt.date.today()
		for year in [2024]:#range(2022, 2023, 2024):
			for month in range(1, 13):
				date = dt.date(year, month, 1)
				text = date.strftime('%B %Y')

				item = qt.QStandardItem(text)
				item.setData(date, Qt.UserRole)
				self.model().appendRow(item)
				if month == now.month and year == now.year:
					font = item.font()
					font.setBold(True)
					item.setFont(font)
					item.setForeground(qt.QColor('yellow'))
		self.view().setMinimumWidth(150)
		self.selectMonthByStartDate(now)
		self.currentIndexChanged.connect(self._currentIndexCHanged)

	def selectMonthByStartDate(self, date):
		"""Selects the month in the combo box that starts with the given date."""
		if isinstance(date, dt.datetime):
			date = date.date()
		for i in range(self.model().rowCount()):
			item = self.model().item(i)
			itemDate = item.data(Qt.UserRole)
			if date.year == itemDate.year and date.month==itemDate.month:
				self.setCurrentIndex(i)
				break

	def stepMonth(self, direction):
		idx = self.currentIndex()
		self.setCurrentIndex(idx + direction)

	def currentMonth(self):
		# type: () -> tuple[int, int]
		# date = self.currentData() pyside only?
		item = self.model().item(self.currentIndex(), 0)
		if item:
			date = item.data(Qt.UserRole)
			return (date.year, date.month)
		return (None, None)

	def _currentIndexCHanged(self, num):
		self.monthComboChanged.emit(*self.currentMonth())

