import os
from qshot.entities.shot.page.shot_toolbar import *

class ToolBar(ToolBar):
	page_type = 'Movie'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItemsFirst(self):
		self._addTitleLabel()

	def _addToolBarItems(self):
		butt = QtGui.QPushButton('Update')
		butt.setIcon(qicons.actions.search.getQIcon())
		butt.clicked.connect(lambda: self.signal_command2.emit('scan_movies'))
		butt.setToolTip(qshot.ROOT + '/api/movie.py ' + self.config_page['projectname'])
		self.addWidget(butt)

##	def scan_movies(self, commandOnly=False):
##		from qshot import Path
##		cmd = 'C:/Python2x/python.exe ' + qshot.ROOT + '/api/movie.py ' + self.config_page['projectname']
##		if commandOnly:
##			return cmd
##		bat = Path().tempfile(suffix='.bat').write(cmd)
##		print bat
##		if qshot.USERNAME in ('jo','joju'):
##			clipboard = QtGui.QApplication.clipboard()
##			clipboard.setText(cmd)
##		bat.startfile()