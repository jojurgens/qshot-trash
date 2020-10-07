import subprocess
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.config._stupid_gui_config as qgui
from qshot import Path
import qshot.gui.toolbar3 as tb3
import qshot.programs.dragon.commands as drcommands
import qshot.programs.dragon.paths as take_paths
import qshot.entities.smcuts.page.smcuts_export_xml_audio as dractions


class ToolBar(tb3.ToolBar):
	page_type = 'SmCut'
	#signal_export_audio = QtCore.pyqtSignal()
	#signal_create_xsheets = QtCore.pyqtSignal()
	#signal_open_xsheets_dir = QtCore.pyqtSignal()

	def _addToolBarItems(self):
		self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)

		self.buttons = {}

		def button(parent, text, signal, icon, tip, parentLayout):
			b = QtGui.QAction(parent)
			b.setText(text)
			b.triggered[bool].connect(signal)
			b.setToolTip(tip)
			b.setStatusTip(tip)
			b.setIcon(icon.getQIcon())
			parentLayout.addAction(b)
			#b.setStyleSheet(qgui.buttonStyle())
			return b

		bts = self.buttons
		tip = 'Export individual audio files for each shot'
		if qshot.DEV:
			tip += ('<pre>\nqshot.entities.smcuts.page.smcuts_export_xml_audio.ExportAudio > CommandThread >'
			        '\nqshot.programs.dragon.sm_export_audio.main()</pre>')
		bts['export_audio']   = button(self, 'Export Audio',
		                               self._export_audio, qicons2.filetypes.wav,
		                               tip, self)

		tip = 'Create DragonFrame X-Sheet takes for current sequence'
		if qshot.DEV:
			tip += ('<pre>\nqshot.entities.smcuts.page.smcuts_export_xml_audio.CreateXsheet >'
			        '\nqshot.programs.dragon.commands.create_xsheets()</pre>')

		bts['create_xsheets'] = button(self, 'Create X-Sheets',
		                               self._create_xsheets, qicons2.filetypes.csv,
		                               tip, self)
		self.addWidget(QtGui.QLabel(' '))

		bts['open_audiodir']  = button(self, 'Open Audio Source Folder',
		                               self._openAudioSourceDir, qicons2.folder_open,
		                               'Open Audio Folder', self)
		self.addWidget(QtGui.QLabel(' '))

		bts['open_audiodir']  = button(self, 'Open Audio Output Folder',
		                               self._openAudioOutputDir, qicons2.folder_open,
		                               'Open Audio Folder', self)
		self.addWidget(QtGui.QLabel(' '))

		bts['open_xsheetdir']  = button(self, 'Open X-Sheet Folder',
		                               self._openXsheetDir, qicons2.folder_open,
		                               'Open X-Sheet Folder', self)
		self.addWidget(QtGui.QLabel(' '))
		self.seqNameLabel = QtGui.QLabel()
		self.seqNameLabel.setStyleSheet('color:grey')
		self.addWidget(self.seqNameLabel)



##		b = QtGui.QPushButton(self)
##		#b.clicked[bool].connect(lambda x: self.signal_open_xsheets_dir.emit())
##		b.clicked[bool].connect(self._openXsheetDir)
##		b.setIcon(qicons2.folder_open.getQIcon())
##		b.setText('Open X-Sheet Folder')
##		self.addWidget(b)
##		self.buttons['open_xsheets_dir'] = b
##
##
##
####		b = QtGui.QPushButton(self)
####		#b.clicked[bool].connect(lambda x: self.signal_create_xsheets.emit())
####		b.clicked[bool].connect(self._create_xsheets)
####		b.setIcon(qicons2.filetypes.csv.getQIcon())
####		b.setText('Create X-Sheets')
####		b.setToolTip('Create X-Sheet DragonFrame takes for current sequence')
####		b.setStatusTip('Create X-Sheet DragonFrame takes for current sequence')
####		self.addWidget(b)
####		self.buttons['create_xsheets'] = b
##		self.addWidget(QtGui.QLabel(' '))
##
##
####		b = QtGui.QPushButton(self)
####		b.clicked[bool].connect(self._openAudioSourceDir)
####		b.setIcon(qicons2.folder_open.getQIcon())
####		b.setText('Open Audio Folder')
####		self.addWidget(b)
####		self.buttons['open_audiodir'] = b
##		self.addWidget(QtGui.QLabel(' '))


	def add_view_buttons(self):
		super(ToolBar, self).add_view_buttons()
		self.view_buttons.set_viewButtons_visibility(False)


	# ACTIONS

	def _export_audio(self, *x):
		if hasattr(qshot, 'QWAV_HACK'):
			self.signal_command2.emit('export_audio')
		else:
			self.setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(5000, lambda: self.setCursor(Qt.ArrowCursor))
			dractions.ExportAudio(self)
			self.setCursor(Qt.ArrowCursor)

	def _create_xsheets(self, *x):
		if hasattr(qshot, 'QWAV_HACK'):
			self.signal_command2.emit('create_xsheets')
		else:
			self.setCursor(Qt.BusyCursor)
			QtCore.QTimer.singleShot(2000, lambda: self.setCursor(Qt.ArrowCursor))
			dractions.CreateXsheet(self)
			self.setCursor(Qt.ArrowCursor)

	def _openAudioSourceDir(self, *x):
		if hasattr(qshot, 'QWAV_HACK'):
			self.signal_command2.emit('open_audiodir')
		else:
			import qshot.sql.model as m
			seq = m.Sequence.find_one(m.Sequence.projectname=='solan3',
				                      m.Sequence.code==self.SEQNAME)
			seq_audio = Path(seq.audio) if seq.audio else None
			if not seq_audio:
				QtGui.QMessageBox.warning(self, 'Unknown sequence audio',
					                      'The path to the sequence audio has not been entered. Please edit the ',
					                      QtGui.QMessageBox.Ok)

				# hohom, that command is pretty far away:
				grid = self.mainWindow().currentPage().pageGrid.viewManager.gridView
				grid.showColumn('audio')
				grid.showColumn('seq_grouping')
				grid.gridConfig['delegates']['verticalHighlight']=='audio'
				grid.model().layoutChanged.emit()
				return

			paths = take_paths.get_paths('solan3', self.SEQNAME)
			if seq_audio and seq_audio.parent.exists():
				seq_audio.parent.startfile()

			audio_shot_dir = paths['audio_dir'] / 'shots'
			if paths['audio_dir'] != seq_audio.parent\
			   and audio_shot_dir.exists():
					paths['audio_dir'].startfile()

	def _openAudioOutputDir(self, *x):
		if hasattr(qshot, 'QWAV_HACK'):
			self.signal_command2.emit('audio_output_dir')
		else:
			paths = take_paths.get_paths('solan3', self.SEQNAME)
			xdir = paths['audio_output_dir']
			if not xdir.exists():
				QtGui.QMessageBox.critical(self, 'Error',  'Could not find '+xdir,
					                       QtGui.QMessageBox.Ok)
				return
			xdir.startfile()


	def _openXsheetDir(self, *x):
		if hasattr(qshot, 'QWAV_HACK'):
			self.signal_command2.emit('open_xsheet_dir')
		else:
			paths = take_paths.get_paths('solan3', self.SEQNAME)
			xdir = paths.xsheet_dir.parent
			if not xdir.exists():
				QtGui.QMessageBox.critical(self, 'Error',  'Could not find '+xdir,
					                       QtGui.QMessageBox.Ok)
				return
			xdir.startfile()

