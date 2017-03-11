import os
from qshot.entities.shot.page.shot_toolbar import *

class ToolBar(ToolBar):
	page_type = 'Render'

	def add_items(self):
		self._qubeButt = QtGui.QPushButton(' Start Qube ', self)
		self._qubeButt.setIcon(qicons.logos.qube.getQIcon())
		self._qubeButt.clicked.connect(lambda x: self.startQube('the_old_one_we_can_actually_use'))
		self.addWidget(self._qubeButt)

		self.fartViewButt = QtGui.QPushButton(' Start ArtistView ')
		self.fartViewButt.setIcon(qicons.logos.qube_artistview.getQIcon())
		self.fartViewButt.clicked.connect(lambda x: self.startQube('the_useless_new_one'))
		self.addWidget(self.fartViewButt)

		self.helpButt = QtGui.QPushButton('Help')
		self.helpButt.setIcon(qicons.icons.kukmerke.QIcon)
		self.helpButt.clicked.connect(lambda x: self.showHelp())
		self.addWidget(self.helpButt)

	def startQube(self, version):
		import os
		import qshot.apps.qtray.stuff as stuff
		if version == 'the_old_one_we_can_actually_use':
			os.startfile(stuff.PATHS['qube_wranglerview'])
		else:
			os.startfile(stuff.PATHS['qube_artistview'])

	def showHelp(self):
		text = """
<b>Cpu Avg</b>: Average minutes spent rendering - including retries.<br>
When the number is higher than <i>work_avg</i>, it indicates that the<br>
shot has been failing on the farm.<br><br>
<b>Work Avg</b>: Minutes spent rendering - not including retries.<br><br>
<b>Cpu Hours</b>: Total hours spent rendering - including retries."""
		QtGui.QMessageBox.information(self, 'Help', text,
		                              QtGui.QMessageBox.Ok)