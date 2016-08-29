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
##		butt = QtGui.QPushButton('Convert Quicktimes')
##		butt.setIcon(qicons.shotgun.dlvr.getQIcon())
##		butt.clicked.connect(self.convert_quicktimes)
##		self.addWidget(butt)

##	def scan_movies(self, commandOnly=False):
##		from qshot import Path
##		cmd = 'C:/Python2x/python.exe ' + qshot.ROOT + '/api/movie.py ' + self.config_page['projectname']
##		if commandOnly:
##			return cmd
##		bat = Path().tempfile(suffix='.bat').write(cmd)
##		print bat
##		if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
##			clipboard = QtGui.QApplication.clipboard()
##			clipboard.setText(cmd)
##		bat.startfile()
##
##	def convert_quicktimes(self, *x):
##		from qshot import Path
##		cmd = (r'C:\Python2x\python.exe '
##		       r'c:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov_command.py %s')\
##		       % self.config_page['projectname']
##		bat = Path().tempfile(suffix='.bat').write(cmd)
##		print cmd
##		print bat
##		if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
##			clipboard = QtGui.QApplication.clipboard()
##			clipboard.setText(cmd)
##		bat.startfile()