import os, sys, time
import datetime as dt

import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.apps.snapshot.snapshot_widget as snapshot_widget

import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))
MAYA = 'maya' in sys.executable.lower()
if MAYA:
	import pymel.all as p

PLACEHOLDER_SCREENGRAB_IMAGE=r"S:\pipeline\qshot_storage2\placeholders\IndianHeadTestPattern16x9.png"
SNAPSHOT_SAVE_FIRST = MAYA
ZIP_SUBPROCESS = False

class SaveSnapShotDialog(snapshot_widget.SaveSnapShotDialog):
	def __init__(self, *args, **kwargs):
		super(SaveSnapShotDialog, self).__init__(*args, **kwargs)
		#if not MAYA:
		self._gui.progressBar.hide()
		self._gui.bottomLabel.setStyleSheet('color:darkgrey')

	def keyPressEvent(self, event): #QKeyEvent
		if event.key() == Qt.Key_Enter:
			print 'del key pressed'

		# pass the event up the chain or we will eat the event
		super(SaveSnapShotDialog, self).keyPressEvent(event)

	def accept(self):
		filepath = ''
		if self._images:
			# Not sure if this is ever called
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 1')
			self.grabbedImages.emit(self._images)
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 2')
			filepath = str(self._images[-1])
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 3')
			self.ok.emit(self._gui.commit_message.toPlainText(), self._images[-1],
			             self._gui.checkBox_saveFile.isChecked())
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 4')
		elif self._snapfile:
			# capture.snap() image has already been saved to file
			# Todo: Maybe just create QPixMap from clipboard
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._snapfile,
			             self._gui.checkBox_saveFile.isChecked())
		elif self.pixmap:
			# Shotgun screengrab only stores image as pixmap, so it needs to be saved first
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			filepath = tempfile.str
			#tempfile.startfile()
			self.ok.emit(self._gui.commit_message.toPlainText(), filepath,
			             self._gui.checkBox_saveFile.isChecked())
		else:
			self.ok.emit(self._gui.commit_message.toPlainText(), '',
			             self._gui.checkBox_saveFile.isChecked())

	def reject(self):
		if MAYA:
			##if p.sceneName():
			##	#p.confirmDialog(m='File has not been saved. Cannot create snapshot', b='Duh...')
			##	#return
			# Save no matter what
			self.hide()
			if p.sceneName():
				p.saveFile()
		super(SaveSnapShotDialog, self).reject()


class SnapshotPaths(object):
	def __init__(self, filepath):
		self.filepath = Path(filepath).bslash
		self.snapshot_date = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
		self.snapshot_dir = Path(self.filepath.parent, '_snapshots',
		                         self.filepath.name, self.snapshot_date)

		self.snapshot_file = self.snapshot_dir / self.filepath.name
		self.snapshot_compressed =  self.snapshot_file + '.7z'

		self.screengrab_path = self.snapshot_dir / 'screengrab.png'

	def print_(self):
		for k in sorted(self.__dict__):
			print k.rjust(20)+': '+self.__dict__[k]

class SnapShot(object):
	def __init__(self, filepath,
	             message='',
	             save_file=SNAPSHOT_SAVE_FIRST,

	             qt_widget=None,
	             dialog =True,
	             dialog_hide_parent=True,
	             close_when_done = True,

	             screengrab_aspect_ratio = '16:9',
	             screengrab_path = '',

	             compress_file=True,
	             copy_sourcefile=True,
	             delete_snapshot_file=True,
	             use_default_screengrab=True,

	             qt_thread = None,
	             lazy = False):
		self.args = locals().copy(); del(self.args['self'],self.args['filepath'])
		self.args['maya'] = MAYA
		if MAYA and not qt_widget:
			from qshot.qt import getWindowParent
			args['qt_widget'] = getWindowParent()

		self.filepath = Path(filepath)
		self.paths = SnapshotPaths(filepath)

		print '-'*100
		self.paths.print_()
		print '-'*100

		self._progress = 0
		if not lazy:
			self.execute()

	def execute(self):
		args = self.args
		if args['dialog']:
			self.show_thumbnail_dialog(parent = args['qt_widget'],
			                           filepath = self.filepath,
			                           callback = lambda *x: self._dialog_callback(*x),
			                           **args)
		else:
			self.create_snapshot('', '')

	def show_thumbnail_dialog(self, parent, filepath='', callback=None,
	                          screengrab_aspect_ratio = '16:9',
	                          restrict_1_1 = False,
	                          message = 'default_message', **swallow):
		LOG.debug("show_thumbnail_dialog(%s, '%s', %s)")
		args = self.args
		dlg = SaveSnapShotDialog(args['qt_widget'],
			                     restrict_16_9 = args['screengrab_aspect_ratio'] in ('16:9',1.7),
			                     restrict_1_1 = args['screengrab_aspect_ratio'] in ('1',1),
			                     hideParent = False,
			                     windowTitle = 'Create Snapshot',
			                     message = args['message'])
		dlg.ok.connect(lambda *x: callback(filepath, *x))
		dlg.setModal(True)
		self.dialog = dlg

		if MAYA:
			LOG.debug("Maya: grabImage")
			dlg.grabImage()#self.context.step)
			dlg.show()
			dlg._gui.commit_message.setFocus()
		else:
			screenGrab = QtGui.QPixmap.grabWindow(QtGui.QApplication.desktop().winId())
			tempfile = Path().tempdir() / 'qshot_screengrab.png'
			screenGrab.save(tempfile)
			LOG.debug("Standalone: Saved screenshot to '%s'" % tempfile)
			#pixmap = QtGui.QPixmap(PLACEHOLDER_SCREENGRAB_IMAGE)
			dlg._gui.screenGrabButton.setImage(screenGrab)
			dlg.pixmap = screenGrab
		dlg.show()


	def _dialog_callback(self, snapshot_file, message, screengrab_tempfile, tm=None):
		self._show_progress('Starting')
		self.create_snapshot(message, screengrab_tempfile)

	def create_snapshot(self, message, screengrab_tempfile):
		"""
		Save the file, copy it to the snapshot folder, zip it and delete the copy.
		Finally, call register() to add a db entry
		"""

		args, paths = self.args, self.paths
		# filepath should no longer be passed around by Snapshot dialog!
		args['message'] = message
		screengrab_tempfile = Path(screengrab_tempfile)
		LOG.info("create_snapshot('%s', '%s', '%s')"
		         % (self.filepath, message, screengrab_tempfile))

		if self.args['save_file'] and self.args['maya']:
			self._show_progress('Save scene')
			LOG.debug("Save Maya file %s" % p.sceneName())
			p.mel.eval('file -save')
			self._show_progress('Save scene done')
		elif not self.args['maya']:
			# just pretend
			self._show_progress('Save scene')
			time.sleep(2)
			self._show_progress('Save scene done')

		self._show_progress('Copy file')
		LOG.debug("Copy '%s' to '%s'" % (self.filepath, paths.snapshot_file))

		self.filepath.copy(paths.snapshot_file)

		if screengrab_tempfile.exists():
			target = paths.snapshot_dir/'screengrab.png'
			self._show_progress('Copy screengrab')
			LOG.debug("Move '%s' to '%s'" % (screengrab_tempfile, target))
			screengrab_tempfile.rename(paths.snapshot_dir/'screengrab.png')
		else:
			LOG.debug('no screengrab tempfile')

		self.write_metadata()
		self.compress()


	def write_metadata(self):
		data = {'self.filepath':  self.filepath,
		        'message':        self.args['message'],
		        'screengrab_path':self.paths.screengrab_path,
		        'snapshot_date':  self.paths.snapshot_date,
		        'file_modified':  self.filepath.modified().datetime,
		        'snapshot_dir':   self.paths.snapshot_dir,
		        'snapshot_file':  self.paths.snapshot_file,
		        'snapshot_compressed': self.paths.snapshot_compressed
		        }
		self.metadata = data

		for k, v in self.metadata.items():
			if isinstance(v, Path):
				data[k] = unicode(v)
			##if isinstance(v, unicode):
			##	try:
			##		data[k] = str(v)
			##	except UnicodeEncodeError:
			##		pass
			if isinstance(v, dt.datetime):
				data[k] = v.strftime('%Y-%m-%d %H.%M.%S')

		filename = self.filepath.name
		yaml_file = self.paths.snapshot_dir / 'snapshot.yml'
		json_file = self.paths.snapshot_dir / 'snapshot.json'

		try:
			from yaml import safe_dump
			with open(yaml_file, 'w') as f:
				safe_dump(data, f, default_flow_style=False)
		except ImportError:
			try:
				sys.path.append(qshot.ROOT_EXTERNAL)
				from yaml import safe_dump
				with open(yaml_file, 'w') as f:
					safe_dump(data, f, default_flow_style=False)
				sys.path.pop(-1)
			except ImportError:
				print 'Dumping Yaml failed'

		import json
		with open(json_file, 'w') as f:
			json.dump(data, f, indent=4)


	def compress(self, qt_thread=False):
		#compress(self.paths.snapshot_file, self.paths.snapshot_compressed, self._compress_callback)
		self._tm = time.time()
		zip_command = self.zip_command()
		LOG.debug(zip_command)

		if self.args['qt_thread']:
			def readyRead(*x):
				text = self.process.readAll()
				if not text:
					text = self.process.readAllStandardError()
				text = '\n  *  '.join(unicode(text).split('\n'))
				LOG.info(text)
				print text

			self.process = QtCore.QProcess()
			self.process.readyRead.connect(readyRead)
			self.process.finished.connect(self._compress_callback)

			LOG.debug('Run QProcess')
			self._show_progress('Compress file')

			flags = self.zip_command(as_list=True)
			self.process.start(flags[0], flags[1:])
		else:
			LOG.debug('Run subprocess')
			from qshot.lib.helpers import subprocess
			process, stdout, stderr = subprocess(zip_command, communicate=True)
			self._zip_stdout = stdout
			self._zip_stderr = stderr
			self._compress_callback()


	def zip_command(self, as_list=False):
		tokens = [r'"C:\Program Files\7-Zip\7z.exe"',
		          'a',
		          '-t7z',
		          '"%s"' % self.paths.snapshot_compressed,
		          '-bt',
		          '"%s"' % self.paths.snapshot_file]
		if as_list:
			return [x.replace('"', '') for x in tokens]
		else:
			return ' '.join(tokens)


	def _compress_callback(self, *x):
		snapshot_file_size =  round(self.paths.snapshot_file.size_kb()/1024, 2)

		msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
				   % (round(time.time()-self._tm, 3),
				      round(self.paths.snapshot_file.size_kb()/1024, 2),
				      round(self.paths.snapshot_compressed.size_kb()/1024, 2)))
		print msg
		LOG.info(msg)
		self._show_progress('Done')

		if self.args['delete_snapshot_file']:
			self.paths.snapshot_file.remove()

		if self.dialog and self.args['close_when_done']:
			time.sleep(0.4)
			self.dialog.close()


	def _show_progress(self, message):
		if message=='Starting':
			self.dialog._gui.progressBar.show()
			self.dialog._gui.bottomLabel.setText('')
			self.dialog._gui.bottomLabel.setStyleSheet('')
			self._progress = 5
		elif message=='Save scene':
			self._progress = 15
		if message=='Save scene done':
			self._progress = 40
		elif message=='Compress file':
			self._progress = 70
		elif message=='Done':
			self._progress = 100
		else:
			self._progress += 10

		self.dialog._gui.progressBar.show()
		self.dialog._gui.bottomLabel.show()
		if self.dialog:
			self.dialog._gui.progressBar.setValue(self._progress)
			self.dialog._gui.bottomLabel.setText(message)
			QtGui.QApplication.processEvents()


def main(filepath):
	app = QtGui.QApplication([])
	from qshot.qt.darkscheme import applyScheme
	applyScheme(app, style='Plastique')
	widget = QtGui.QTextEdit()

	snap = SnapShot(filepath, dialog=True, lazy=True,
	                qt_widget=widget, qt_thread=True)
	snap.execute()
	app.exec_()

if __name__=='__main__':
	print sys.argv
	main(sys.argv[1])