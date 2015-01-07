from qshot.entities.shot.page.shot_toolbar import *
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Movie'

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn


	def add_items_first(self):
		pass

	def add_items(self):
		butt = QtGui.QPushButton('Update')
		butt.setIcon(qicons2.actions.search.getQIcon())
		butt.clicked.connect(self.scan_movies)
		self.addWidget(butt)
		#ac = qth.makeAction(self, 'Update', self.scan_movies, qicons2.actions.search)
		#ac.setText('Update')

	def scan_movies(self, *x):
		from qshot import Path
		cmd = 'C:/Python26/python.exe ' + qshot.rootdir + '/api/movie.py ' + self.config_page['projectname']
		bat = Path().tempfile(suffix='.bat').write(cmd)
		print bat
		bat.startfile()
		#process = subprocess.Popen(cmd, shell=True)
##		label = QtGui.QLabel('Beta')
##		label.setStyleSheet('color:red;font-size:18px')
##		self.mainLayout.addWidget(label)