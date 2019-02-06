import os
from qshot.entities.shot.page.shot_toolbar import *

class ToolBar(ToolBar):
	page_type = 'Qube'

	def _addToolBarItems(self):
		self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
		self.setIconSize(QtCore.QSize(16,16))

		icondir = Path(__file__).parent / 'icons'

		self._qubeButt = qth.makeAction(self, 'Start Qube',
		                                lambda x: self.startQube('the_old_and_slow_one_that_we_can_actually_use'),
		                                qicons.logos.qube.getQIcon())
		self.addAction(self._qubeButt)

		self.fartViewButt = qth.makeAction(self, ' Start ArtistView ',
		                                   lambda x: self.startQube('the_useless_new_one' ),
		                                   qicons.logos.qube_artistview.getQIcon())
		self.addAction(self.fartViewButt)


		self.showIdle = qth.makeAction(self, 'Idle',
		                               self.signal_reload_grid,
		                               qicons.Icon(icondir/'farm_all16x16.png').QIcon,
		                               checkable=True, checked=True)
		self.showRunning = qth.makeAction(self, 'Running',
		                                  self.signal_reload_grid,
		                                  qicons.Icon(icondir/'farm_active16x16.png').QIcon,
		                                  checkable=True, checked=True)
		self.showLocked = qth.makeAction(self, 'Locked',
		                                 self.signal_reload_grid,
		                                 qicons.Icon(icondir/'farm_locked16x16.png').QIcon,
		                                 checkable=True, checked=True)
		self.showDown = qth.makeAction(self, 'Down',
		                               self.signal_reload_grid,
		                               qicons.Icon(icondir/'farm_down16x16.png').QIcon,
		                               checkable=True, checked=True)


##		self.helpButt = QtGui.QPushButton('Help')
##		self.helpButt.setIcon(qicons.icons.kukmerke.QIcon)
##		self.helpButt.clicked.connect(lambda x: self.showHelp())
##		self.addWidget(self.helpButt)

	def getToolbarFilters(self):
		return {
		    'idle': self.showIdle.isChecked(),
		    'running': self.showRunning.isChecked(),
		    'locked': self.showLocked.isChecked(),
		    'down': self.showDown.isChecked()}

	def startQube(self, version):
		import os
		import qshot.apps.qtray.stuff as stuff
		if version == 'the_old_and_slow_one_that_we_can_actually_use':
			os.startfile(stuff.PATHS['qube_wranglerview'])
		else:
			os.startfile(stuff.PATHS['qube_artistview'])

##	def showHelp(self):
##		text = """
##<b>Cpu Avg</b>: Average minutes spent rendering - including retries.<br>
##When the number is higher than <i>work_avg</i>, it indicates that the<br>
##shot has been failing on the farm.<br><br>
##<b>Work Avg</b>: Minutes spent rendering - not including retries.<br><br>
##<b>Cpu Hours</b>: Total hours spent rendering - including retries."""
##		QtGui.QMessageBox.information(self, 'Help', text,
##		                              QtGui.QMessageBox.Ok)