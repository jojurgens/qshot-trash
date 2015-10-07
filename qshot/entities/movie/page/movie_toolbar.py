import os
import qshot
from qshot.entities.shot.page.shot_toolbar import *
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Movie'

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn


	def add_items_first(self):
		self._addTitleLabel()

	def add_items(self):
		butt = QtGui.QPushButton('Update')
		butt.setIcon(qicons.actions.search.getQIcon())
		butt.clicked.connect(self.scan_movies)
		self.addWidget(butt)
		butt = QtGui.QPushButton('Convert Quicktimes')
		butt.setIcon(qicons.shotgun.dlvr.getQIcon())
		butt.clicked.connect(self.convert_quicktimes)
		self.addWidget(butt)

		#ac = qth.makeAction(self, 'Update', self.scan_movies, qicons.actions.search)
		#ac.setText('Update')

	def scan_movies(self, *x):
		from qshot import Path
		cmd = ('%s %s/api/movie.py %s'
		       % (qshot.PYTHON, qshot.rootdir, self.config_page['projectname']))
		bat = Path().tempfile(suffix='.bat').write(cmd)
		print bat

		if os.getenv('USERNAME', os.getenv('USER')) in ('jo','joju'):
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(cmd)

		bat.startfile()

	def convert_quicktimes(self, *x):
		from qshot import Path
		cmd = (r'%s %s/apps/export_shots_to_mov/export_shots_to_mov_command.py %s'
		       % (qshot.PYTHON, qshot.rootdir, self.config_page['projectname']))
		bat = Path().tempfile(suffix='.bat').write(cmd)
		print cmd
		print bat

		if os.getenv('USERNAME', os.getenv('USER')) in ('jo','joju'):
			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(cmd)

		bat.startfile()