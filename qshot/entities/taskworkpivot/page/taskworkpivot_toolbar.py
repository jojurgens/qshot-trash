import datetime as dt
import logging
import qshot.qt.all as qt
from qshot.qt.all import Qt
import qshot.qt.all as qt
from qshot import icons2 as qicons
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot import loggers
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
GREY_BUTTON = """
QPushButton {
	padding: 10px;
	margin-right: 10px;
	padding-left: 10px;
	background: grey;
	color: #FFF;
	font-weight: bold;
	border: solid 1px #20538D;
	border-radius: 4px;
}
QPushButton::hover {
	background: orange;
	color: black;
}
QPushButton::checked {
	background: grey;
	color: white;
}"""


class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')
	approveButtonCLicked = qt.Signal()
	clearButtonClicked = qt.Signal()

	def addItemsFirst(self):
		if self.page._isQAdminPage():
			self.approveButton = qtw.PushButton(
				self, ' Approve',
				icon = qicons.icons.very_happy.QIcon,
				styleSheet = BLUE_BUTTON,
				clicked = self.approveButtonCLicked.emit,
				parentLayout = self.mainLayout
			)
			self.rejectButton = qtw.PushButton(
				self, 'Clear',
				styleSheet = GREY_BUTTON,
				clicked = self.clearButtonClicked.emit,
				parentLayout = self.mainLayout
			)

		self.summaryLabel = qtw.Label(
			self, '<br>', styleSheet='color:rgb(200,200,200);font-size:13px',
			fixedSize = (200, 40)
		)
		self.mainLayout.addWidget(self.summaryLabel)

		self.selectionLabel = qtw.Label(
			self, '<br>', fixedSize = (200, 40)
		)
		self.mainLayout.addWidget(self.selectionLabel)


		if not self.page._isQAdminPage():
			spacerLeft = qtw.Label(self, fixedWidth=100, parentLayout=self.mainLayout)
			spacerLeft.setFixedWidth(50)
			#spacerLeft.setStyleSheet('background-color:yellow')
			#spacerLeft.setSizePolicy(qt.QSizePolicy.Expanding, qt.QSizePolicy.Fixed)

			self.monthSelector = MonthSelector(self)
			self.mainLayout.addWidget(self.monthSelector)

	def setSummaryLabels(self, summaryText, selectionText):
		self.summaryLabel.setText(summaryText)
		self.selectionLabel.setText(selectionText)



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
		for year in (2022, 2023, 2024):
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
		date = self.model().item(self.currentIndex(), 0).data(Qt.UserRole)
		return (date.year, date.month)

	def _currentIndexCHanged(self, num):
		self.monthComboChanged.emit(*self.currentMonth())

