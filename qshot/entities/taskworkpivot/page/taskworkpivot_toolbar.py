import qshot
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
#qshot.RAISE_HELL("Totally deprecated")

class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def addItemsFirst(self):
		"""
		#qshot.RAISE_HELL("Totally deprecated")
		if ('EntityWindowApp' in str(self.app18)
			or 'QClockOld' in str(self.app18)
			or qshot._RUNNING_QCLOCK):
			#qshot.RAISE_HELL("Totally deprecated")
			from qshot.entities.taskwork.page.taskwork_create import MegaNiceToolbar
			self.megaWidget = MegaNiceToolbar(self)
			self.mainLayout.addWidget(self.megaWidget)
			self.megaWidget.createEntrySignal.connect(
				lambda x: self.signal_command.emit('created_taskwork', x))
		else:
			lab = qtw.Label(self, 'QClock TimeLogs    ',
							styleSheet='color:rgb(200,200,200);font-weight:bold; font-size:14px')
			self.mainLayout.addWidget(lab)
		"""
		self.summaryLabel = qtw.Label(self, ' <br> ',
									  styleSheet='color:rgb(200,200,200);font-size:13px')
		self.mainLayout.addWidget(self.summaryLabel)

