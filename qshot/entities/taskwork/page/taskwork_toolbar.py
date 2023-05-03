import qshot
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3

class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def addItemsFirst(self):
		self.summaryLabel = qtw.Label(self, ' <br> ',
						styleSheet='color:rgb(200,200,200);font-size:13px')
		self.mainLayout.addWidget(self.summaryLabel)

