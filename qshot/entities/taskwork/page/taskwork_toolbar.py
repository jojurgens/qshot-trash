from qshot.qt import QtCore
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
import qshot.icons2 as qicons
from qshot.entities.taskworkpivot.page.taskworkpivot_toolbar import BLUE_BUTTON, GREY_BUTTON


class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')
	approveButtonClicked = QtCore.Signal()

	def addItemsFirst(self):
		if self._isQAdminPage():
			self.approveButton = qtw.PushButton(
				self, ' Approve',
				icon = qicons.icons.very_happy.QIcon,
				styleSheet = (
					GREY_BUTTON.replace('padding: 10px', 'padding: 5px')
					if self.config_page.is_subtab
					else BLUE_BUTTON),
				clicked = self.approveButtonClicked.emit,
				parentLayout = self.mainLayout
			)
		else:
			self.approveButton = qtw.PushButton(
				self, ' Approve',
				icon = qicons.icons.very_happy.QIcon,
				styleSheet = (
					GREY_BUTTON.replace('padding: 10px', 'padding: 5px')
					if self.config_page.is_subtab
					else BLUE_BUTTON),
				clicked = self.approveButtonClicked.emit,
				parentLayout = self.mainLayout
			)
		self.summaryLabel = qtw.Label(
			self, ' <br> ',
			styleSheet = 'color:rgb(200,200,200);font-size:13px',
			parentLayout = self.mainLayout
		)

	def _isQAdminPage(self):
		return self.config_page.get('foo-barf-ding-dang-dong')



