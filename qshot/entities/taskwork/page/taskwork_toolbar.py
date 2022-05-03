import qshot
from qshot import loggers2 as loggers
from qshot.qt import qtwidgets2 as qtw
from qshot.gui import toolbar3
from qshot.entities.taskwork.page.taskwork_create import MegaNiceToolbar
import qshot.apps.qclock.config as qclockconf

class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def addItemsFirst(self):
		if ('EntityWindowApp' in str(self.app18)
			or (qshot._RUNNING_QCLOCK2
				and (qclockconf.STANDALONE_APP
					 or qclockconf.PASS_APP_TO_PAGES)
				and 'QClockApp' in str(self.app18))):
			self.megaWidget = MegaNiceToolbar(self)
			self.mainLayout.addWidget(self.megaWidget)
			self.megaWidget.createEntrySignal.connect(
				lambda x: self.signal_command.emit('created_taskwork', x))
		else:
			lab = qtw.Label(self, 'QClock TimeLogs    ',
							styleSheet='color:rgb(200,200,200);font-weight:bold; font-size:14px')
			self.mainLayout.addWidget(lab)

			lab = qtw.Label(self, ('This shows all QCLock work entries. They can be edited and synced to Qore (right click)'),
							styleSheet='color:rgb(180,180,180)')
			self.mainLayout.addWidget(lab)

