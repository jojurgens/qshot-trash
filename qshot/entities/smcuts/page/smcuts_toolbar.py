import subprocess
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot._config as CONFIG
from qshot import Path
import qshot.gui.toolbar3 as tb3
import qshot.programs.dragon.commands as drcommands
import qshot.programs.dragon.paths as take_paths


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
		if self.__dict__.get('SEQNAME') in (None,''):
			QtGui.QMessageBox.warning(self, 'No!', 'No sequence selected',
			                          QtGui.QMessageBox.Ok)
			return
		#drcommands._export_audio_command('solan2', self.SEQNAME, bat=True)
		self.setCursor(Qt.BusyCursor)
		callback_messages = []
		def callback(level, message, **kwargs):
			if level != 'error':
				callback_messages.append(message)
		try:
			drcommands.export_audio(self.config_page['projectname'],
			                        self.SEQNAME,
			                        callback=callback)
		except Exception as err:
			drcommands.export_audio_exception_message(self, err)

		if callback_messages:
			QtGui.QMessageBox.information(self, 'Done', '\n'.join(callback_messages),
		                                  QtGui.QMessageBox.Ok)

		self.setCursor(Qt.ArrowCursor)


	def _create_xsheets(self, *x):
		import qshot.programs.dragon.commands
		missing_audio = qshot.programs.dragon.commands.get_missing_audio('solan2', self.SEQNAME)
		if missing_audio:
			message = 'Missing %i audio file%s' \
			    % (len(missing_audio), ['','s'][len(missing_audio)>1])
			if len(missing_audio)<11:
				message += ':\n' + '\n'.join(missing_audio)
			QtGui.QMessageBox.critical(self, 'Error',  message,
				                       QtGui.QMessageBox.Ok)
			return

		callback_messages = []
		def callback(level, message, **kwargs):
			if level != 'error':
				callback_messages.append(message)

		try:
			drcommands._create_xsheets_command('solan2', self.SEQNAME, callback)
		except Exception as err:
			drcommands.export_audio_exception_message(self, err)

		if callback_messages:
			QtGui.QMessageBox.information(self, 'Done', '\n'.join(callback_messages),
		                                  QtGui.QMessageBox.Ok)


	def _open_audiodir(self, *x):
		paths = take_paths.get_paths('solan2', self.SEQNAME)
		paths['audio_dir'].startfile()

	def _open_xsheets_dir(self, *x):
		paths = take_paths.get_paths('solan2', self.SEQNAME)
		xdir = paths['xsheet_root']
		if not xdir.exists():
			QtGui.QMessageBox.critical(self, 'Error',  'Could not find '+xdir,
			                           QtGui.QMessageBox.Ok)
			return
		xdir.startfile()

