import os
from qshot.entities.shot.page.shot_toolbar import *
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Movie'

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn
##	def __init__(self, *args, **kwargs):
##		super(ToolBar, self).__init__(*args, **kwargs)

	def add_items_first(self):
		self._addTitleLabel()

	def add_items(self):
		butt = QtGui.QPushButton('Update')
		butt.setIcon(qicons.actions.search.getQIcon())
		butt.clicked.connect(lambda x: self.signal_command2.emit('scan_movies'))
		butt.setToolTip(qshot.ROOT + '/api/movie.py ' + self.config_page['projectname'])
		self.addWidget(butt)