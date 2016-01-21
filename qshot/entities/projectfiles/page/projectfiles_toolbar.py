import subprocess
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.configg.gui as qgui
from qshot import Path
import qshot.gui.toolbar3 as tb3
import qshot.programs.dragon.commands as drcommands
import qshot.programs.dragon.actions as dractions
import qshot.programs.dragon.paths as take_paths


class ToolBar(tb3.ToolBar):
	page_type = 'ProjectFiles'
	#signal_export_audio = QtCore.pyqtSignal()
	#signal_create_xsheets = QtCore.pyqtSignal()
	#signal_open_xsheets_dir = QtCore.pyqtSignal()

	def add_items(self):
		super(ToolBar, self).add_items()
		self.buttons = {}

		def button(parent, text, signal, icon, tip, parentLayout):
			b = QtGui.QPushButton(parent)
			b.setText(text)
			b.clicked[bool].connect(signal)
			b.setToolTip(tip)
			b.setStatusTip(tip)
			b.setIcon(icon.getQIcon())
			parentLayout.addWidget(b)
			b.setStyleSheet(qgui.buttonStyle())
			return b

		bts = self.buttons
		tip = 'Export individual audio files for each shot'
		betaLabel = QtGui.QLabel('BETA!')
		betaLabel.setStyleSheet('color:red')
		self.addWidget(betaLabel)

		if 'qshot-dev' in __file__:
			tip += ('<pre>\nqshot.programs.dragon.actions.ExportAudio > CommandThread >'
			        '\nqshot.programs.dragon.export_audio.main()</pre>')
		bts['export_audio']   = button(self, 'Create',
		                               self._export_audio, qicons2.filetypes.wav,
		                               tip, self)

		tip = 'Create DragonFrame X-Sheet takes for current sequence'
		if 'qshot-dev' in __file__:
			tip += ('<pre>\nqshot.programs.dragon.actions.CreateXsheet >'
			        '\nqshot.programs.dragon.commands.create_xsheets()</pre>')

		bts['create_xsheets'] = button(self, 'Open',
		                               self._create_xsheets, qicons2.folder_open,
		                               tip, self)
		self.addWidget(QtGui.QLabel(' '))

		bts['open_audiodir']  = button(self, 'Diddle Dang',
		                               self._open_audiodir, qicons2.folder_open,
		                               'Open Audio Folder', self)
		self.addWidget(QtGui.QLabel(' '))

		bts['open_audiodir']  = button(self, 'Open X-Sheet Folder',
		                               self._open_xsheets_dir, qicons2.folder_open,
		                               'Open X-Sheet Folder', self)
		self.addWidget(QtGui.QLabel(' '))




##		b = QtGui.QPushButton(self)
##		#b.clicked[bool].connect(lambda x: self.signal_open_xsheets_dir.emit())
##		b.clicked[bool].connect(self._open_xsheets_dir)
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
####		b.clicked[bool].connect(self._open_audiodir)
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
		import qshot.projectpaths.assetpath as assetpath
		reload(assetpath)
		# ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha
		page = self.parent().parent().parent().parent().parent().parent().parent().parent().parent().content
		slected = page.get_selected_entities()
		if not slected:
			QtGui.QMessageBox.warning(self, 'Error', 'Nothing Selected',
			                          QtGui.QMessageBox.Ok)
			return
		files = [x['obj'] for x in slected]
		assetpath.create_files([x['obj'] for x in slected])

##		self.setCursor(Qt.BusyCursor)
##		QtCore.QTimer.singleShot(5000, lambda: self.setCursor(Qt.ArrowCursor))
##		dractions.ExportAudio(self)
##		self.setCursor(Qt.ArrowCursor)

	def _create_xsheets(self, *x):
		self.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(2000, lambda: self.setCursor(Qt.ArrowCursor))
		dractions.CreateXsheet(self)
		self.setCursor(Qt.ArrowCursor)

	def _open_audiodir(self, *x):
		# goodadadadamamam
		import qshot.sql.model as m
		seq = m.Sequence.find_one(m.Sequence.projectname=='hakkebakke',
		                          m.Sequence.code==self.SEQNAME)
		seq_audio = Path(seq.audio) if seq.audio else None
		if not seq_audio:
			QtGui.QMessageBox.warning(self, 'Unknown sequence audio',
			                          'The path to the sequence audio has not been entered. Please edit the ',
			                          QtGui.QMessageBox.Ok)

			# hohom, that command is pretty far away:
			grid = self.mainWindow().currentPage().GRID.CONTROLLER.viewManager.gridView
			grid.showColumn('audio')
			grid.showColumn('seq_grouping')
			grid.gridConfig['delegates']['verticalHighlight']=='audio'
			grid.model().layoutChanged.emit()
			return

		paths = take_paths.get_paths('hakkebakke', self.SEQNAME)
		if seq_audio and seq_audio.parent.exists():
			seq_audio.parent.startfile()

		audio_shot_dir = paths['audio_dir'] / 'shots'
		if paths['audio_dir'] != seq_audio.parent\
		   and audio_shot_dir.exists():
				paths['audio_dir'].startfile()

	def _open_xsheets_dir(self, *x):
		paths = take_paths.get_paths('hakkebakke', self.SEQNAME)
		xdir = paths['xsheet_root']
		if not xdir.exists():
			QtGui.QMessageBox.critical(self, 'Error',  'Could not find '+xdir,
			                           QtGui.QMessageBox.Ok)
			return
		xdir.startfile()

