from qshot.qt import QtGui
import qshot.gui.toolbar3 as tb3
import qshot.icons2 as qicons
import qshot.loggers2

class ToolBar(tb3.ToolBar):
	page_type = 'SmLightSetup'

	__debug = qshot.loggers2.getLogger(__name__+'.ToolBar').debug

	def _addToolBarItems(self):
		butt = QtGui.QPushButton('Create Light Setup')
		butt.setIcon(qicons.tasks.light_12.getQIcon())
		butt.clicked.connect(lambda: self.signal_command2.emit('scan_movies'))
		butt.setToolTip(qshot.ROOT + '/api/movie.py ' + self.config_page['projectname'])
		self.addWidget(butt)