import subprocess
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.config as CONFIG
from qshot import Path
import qshot.gui.toolbar3 as tb3
import qshot.gui.actions as actions


class ToolBar(tb3.ToolBar):
	page_type = 'SmCut'
	#signal_export_audio = QtCore.pyqtSignal()
	#signal_create_xsheets = QtCore.pyqtSignal()
	#signal_open_xsheets_dir = QtCore.pyqtSignal()

	def add_items(self):
		super(ToolBar, self).add_items()
		self.buttons = {}

		b = QtGui.QPushButton(self)
		#b.clicked[bool].connect(lambda x: self.signal_export_audio.emit())
		b.clicked[bool].connect(self._export_audio)
		b.setIcon(qicons2.filetypes.wav.getQIcon())
		b.setText('Export Audio')
		b.setToolTip('Export Audio')
		b.setToolTip('Export individual audio files for each shot')
		b.setStatusTip('Export individual audio files for each shot')
		self.addWidget(b)
		self.buttons['export_audio'] = b
		self.addWidget(QtGui.QLabel(' '))


		b = QtGui.QPushButton(self)
		#b.clicked[bool].connect(lambda x: self.signal_create_xsheets.emit())
		b.clicked[bool].connect(self._create_xsheets)
		b.setIcon(qicons2.filetypes.csv.getQIcon())
		b.setText('Create X-Sheets')
		b.setToolTip('Create X-Sheet DragonFrame takes for current sequence')
		b.setStatusTip('Create X-Sheet DragonFrame takes for current sequence')
		self.addWidget(b)
		self.buttons['create_xsheets'] = b
		self.addWidget(QtGui.QLabel(' '))


		b = QtGui.QPushButton(self)
		b.clicked[bool].connect(self._open_audiodir)
		b.setIcon(qicons2.folder_open.getQIcon())
		b.setText('Open Audio Folder')
		self.addWidget(b)
		self.buttons['open_audiodir'] = b
		self.addWidget(QtGui.QLabel(' '))


		b = QtGui.QPushButton(self)
		#b.clicked[bool].connect(lambda x: self.signal_open_xsheets_dir.emit())
		b.clicked[bool].connect(self._open_xsheets_dir)
		b.setIcon(qicons2.folder_open.getQIcon())
		b.setText('Open X-Sheet Folder')
		self.addWidget(b)
		self.buttons['open_xsheets_dir'] = b

	def add_view_buttons(self):
		super(ToolBar, self).add_view_buttons()
		self.view_buttons.set_viewButtons_visibility(False)

	def _export_audio(self, *x):
		import qshot.programs.dragon
		dragondir = Path(qshot.programs.dragon.__file__).parent
		command = '{pyfile} export_audio {projectname} {seqname}'\
		    .format(pyfile=dragondir+'/commands.py',
		            projectname='solan2', seqname=self.SEQNAME)

		print command
		bat = Path().tempfile(suffix='.bat').write(command)
		bat.startfile()

	def _create_xsheets(self, *x):
		import qshot.programs.dragon
		dragondir = Path(qshot.programs.dragon.__file__).parent
		command = '{pyfile} create_xsheets {projectname} {seqname}'\
		    .format(pyfile=dragondir+'/commands.py',
		            projectname='solan2', seqname=self.SEQNAME)

		print command
		bat = Path().tempfile(suffix='.bat').write(command)
		bat.startfile()

	def _open_audiodir(self, *x):
		Path(CONFIG.FEATURE+'solan2/editorial/sequences/%s/audio/shots' % self.SEQNAME).startfile()

	def _open_xsheets_dir(self, *x):
		Path(CONFIG.FEATURE+'solan2/footage/%s/xsheets' % self.SEQNAME).startfile()