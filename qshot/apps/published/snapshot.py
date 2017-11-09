import os, sys, time
import datetime as dt

import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.apps.published.snapshot_widget as snapshot_widget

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
		if not MAYA:
			self._gui.topTextLabel.hide()

	def keyPressEvent(self, event): #QKeyEvent
		if event.key() == Qt.Key_Enter:
			print 'del key pressed'

		# pass the event up the chain or we will eat the event
		super(SaveSnapShotDialog, self).keyPressEvent(event)

	def reject(self):
		if MAYA:
			##if p.sceneName():
			##	#p.confirmDialog(m='File has not been saved. Cannot create snapshot', b='Duh...')
			##	#return
			# Save no matter what
			if p.sceneName():
				p.saveFile()
			else:
				p.mel.File

		super(SaveSnapShotDialog, self).reject()

def show_thumbnail_dialog(parent, filepath='', callback=None,
                          screengrab_aspect_ratio = '16:9',
                          restrict_1_1 = False,
                          message = 'default_message', **swallow):
	LOG.info("show_thumbnail_dialog(%s, '%s', %s)" % (parent, filepath, callback))
	dlg = SaveSnapShotDialog(parent,
	                         restrict_16_9 = screengrab_aspect_ratio in ('16:9',1.7),
	                         restrict_1_1 = screengrab_aspect_ratio in ('1',1),
	                         hideParent = False,
	                         windowTitle = 'Create Snapshot',
	                         message = message)
	dlg.ok.connect(lambda *x: callback(filepath, *x))
	dlg.setModal(True)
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

##def create_snapshot(filepath, message, screengrab_path,
##                    save_file = SNAPSHOT_SAVE_FIRST,
##                    compress_file = True,
##                    compress_callback = None):
##	"""
##	Save the file, copy it to the snapshot folder, zip it and delete the copy.
##	Finally, call register() to add a db entry"""
##	LOG.info("create_snapshot('%s', '%s', '%s', %s)" % (filepath, message, screengrab_path, save_file))
##	if save_file and MAYA:
##		LOG.debug("Save Maya file %s" % p.sceneName())
##		p.mel.eval('file -save')
##
##	#paths = SnapshotPaths(filepath)
##	print '-'*100
##	#paths.print_()
##	print '-'*100
##
##	LOG.debug("Copy '%s' to '%s'" % (paths.filepath, paths.snapshot_file))
##	paths.filepath.copy(paths.snapshot_file)
##
##	LOG.debug("Move '%s' to '%s'" % (paths.screengrab_path, paths.snapshot_dir/'screengrab.png'))
##	screengrab_path = Path(screengrab_path)
##	if screengrab_path.exists():
##		screengrab_path.rename(paths.snapshot_dir/'screengrab.png')
##
##	data = {'filepath':       paths.filepath,
##            'message':        message,
##            'screengrab_path':   paths.screengrab_path,
##            'snapshot_date':  paths.snapshot_date,
##            'file_modified':  paths.filepath.modified().datetime,
##            'snapshot_dir':   paths.snapshot_dir,
##            'snapshot_file':  paths.snapshot_file,
##            'snapshot_compressed': paths.snapshot_compressed
##            }
##	write_metadata(data)
##
##	# todo: Save json and thumbnail; only compress file
##	#compress(paths.snapshot_dir, paths.snapshot_file, paths.snapshot_compressed,
##	#         callback = _compress_callback)
##	return data

##def write_metadata(data):
##	data = data.copy()
##	for k, v in data.items():
##		if isinstance(v, Path):
##			data[k] = unicode(v)
####		if isinstance(v, unicode):
####			try:
####				data[k] = str(v)
####			except UnicodeEncodeError:
####				pass
##		if isinstance(v, dt.datetime):
##			data[k] = v.strftime('%Y-%m-%d %H.%M.%S')
##	filename = Path(data['filepath']).name
##	yaml_file = data['snapshot_dir'] + '/snapshot.yml'
##	json_file = data['snapshot_dir'] + '/snapshot.json'
##	#import yaml
##	#yaml.d
##	Path(data['filepath'])
##	filename = Path(data['filepath']).name
##	#try:
##	from yaml import safe_dump
##	with open(yaml_file, 'w') as f:
##		safe_dump(data, f, default_flow_style=False)
##	#except:
##	#	print 'Dumping Yaml failed'
##	import json
##	with open(json_file, 'w') as f:
##		json.dump(data, f, indent=4)


def __compress(snapshot_file, snapshot_compressed, callback=None, qt_thread=False):
	# Bunch o
	##self.__log.debug('')
	tm = time.time()
	flags = ['a', '-t7z',
	         '"%s"' % snapshot_compressed,
	         '-bt',
	         '"%s"' % snapshot_file]
	zip_command = (r'"C:\Program Files\7-Zip\7z.exe" '+' '.join(flags))

	LOG.debug(zip_command)
	print zip_command
	if qt_thread:
		if not qt_thread_parent:
			raise qshot.ArgumentError('Need a Qt parent for the QProcess')
		# QProcess object for external qapp
		process = QtCore.QProcess(self)
		process.readyRead.connect(handleOutput)
		process.readyReadStandardError.connect(handleError)
		process.finished.connect(self._onFinishSave)

		self.process.start(r"C:\Program Files\7-Zip\7z.exe",
		                   ['a',
		                    '-t7z',
		                    self.snapshot_dir+'.7z',
		                    self.snapshot_dir])

	else:
		from qshot.lib.helpers import subprocess
		process, stdout, stderr = subprocess(zip_command, communicate=True)
		if callback is not None:
			callback(zip_command, stdout, stderr, tm)


	#if qt_thread:
	#	# QProcess object for external qapp
	#	process = QtCore.QProcess(self)
	#	process.readyRead.connect(handleOutput)
	#	process.readyReadStandardError.connect(handleError)
	#	process.finished.connect(self._onFinishSave)
    #
	#	self.process.start(r"C:\Program Files\7-Zip\7z.exe",
	#                      ['a',
	#                       '-t7z',
	#                       self.snapshot_dir+'.7z',
	#                       self.snapshot_dir])
	#else:



##def _compress_callback(snapshot_dir, snapshot_compressed, snapshot_file, tm=None):
##	tm = tm or time.time()
##	#self._manager.something_happened.emit('zip done', {})
##
##	#if snapshot_compressed.exists():
##	snapshot_file_size =  round(snapshot_file.size_kb()/1024, 2)
##	#snapshot_file.remove()
##
##	#try:
##	#	self.snapshot_dir.rmdir()
##	#except:
##	#	pass
##	msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
##           % (round(time.time()-tm, 3),
##              snapshot_file_size,
##              round(snapshot_compressed.size_kb()/1024, 2)))
##	print msg
##	LOG.info(msg)
##	#self.__log.debug('compressed file: %s' % self.snapshot_file)
##	#self.logEntry(msg, filepath=self.snapshot_file)
##
##	#self.register(self._message, self._screengrab_path)
##	#self.appx.setArrowCursor()
##
##	##self._manager.something_happened.emit('integrator_save_snapshot',
##	##                                      {'context': self.context,
##	##                                       'filepath': self.snapshot_compressed})


##def snapshot(filepath='', parent=None, compress_file=True):
##	"""Standalone snapshot command. Probably deprecate and merge with SnapShot class"""
##	def snapshot_dialog_callback(filepath, message, screengrab_path, save_file=SNAPSHOT_SAVE_FIRST):
##		result = create_snapshot(filepath, message, screengrab_path, save_file, compress_file)
##	if MAYA:
##		filepath = filepath or p.sceneName()
##		if not filepath:
##			print 'SNAPSHOT: file has not been saved. Continue with standard save'
##			p.mel.FileMenu_SaveItem()
##			return
##	if parent is None:
##		from qshot.qt import getWindowParent
##		parent = getWindowParent()
##
##	dlg = show_thumbnail_dialog(parent, filepath, snapshot_dialog_callback)
##
##	if MAYA:
##		return 1

# qshot snapshot -gui -compress "N:/kutoppen/asset/char/klara/model/dev/klara_model JOTEST.ma"

class SnapShot(object):
	def __init__(self, filepath,
	             message='',
	             save_file=SNAPSHOT_SAVE_FIRST,

	             qt_widget=None,
	             dialog =True,
	             dialog_hide_parent=True,

	             screengrab_aspect_ratio = '16:9',
	             screengrab_path = '',

	             compress_file=True,
	             copy_sourcefile=True,
	             delete_sourcefile_copy=True,
	             use_default_screengrab=True,

	             qt_thread = None,
	             callback = None,
	             lazy = False):
		self.args = locals().copy(); del(self.args['self'],self.args['filepath'],self.args['callback'])
		self.args['maya'] = MAYA
		if MAYA and not qt_widget:
			from qshot.qt import getWindowParent
			args['qt_widget'] = getWindowParent()

		self.callback = callback
		if callback is None:
			def print_(*x):
				print x[0]
			self.callback = lambda *x: print(x[0])

		self.filepath = Path(filepath)
		self.paths = SnapshotPaths(filepath)
		if not lazy:
			self.execute()

	def execute(self):
		args = self.args
		if args['dialog']:
			self.callback('Show screengrab dialog')
			show_thumbnail_dialog(parent = args['qt_widget'],
			                      filepath = self.filepath,
			                      callback = lambda *x: self._dialog_callback(*x),
			                      **args)
		else:
			self.create_snapshot('', '')

	def _dialog_callback(self, snapshot_file, message, screengrab_tempfile, tm=None):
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
			LOG.debug("Save Maya file %s" % p.sceneName())
			p.mel.eval('file -save')

		#self.paths = SnapshotPaths(self.filepath)
		print '-'*100
		paths.print_()
		print '-'*100

		msg = "Copy '%s' to '%s'" % (self.filepath, paths.snapshot_file)
		self.callback(msg); LOG.debug(msg)
		self.filepath.copy(paths.snapshot_file)

		if screengrab_tempfile.exists():
			target = paths.snapshot_dir/'screengrab.png'
			msg = "Move '%s' to '%s'" % (screengrab_tempfile, target)
			self.callback(msg); LOG.debug(msg)
			screengrab_tempfile.rename(paths.snapshot_dir/'screengrab.png')
		else:
			msg = 'no screengrab tempfile'
			self.callback(msg); LOG.debug(msg)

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
		zip_command = ' '.join(self.zip_command())
		self.callback(zip_command); LOG.debug(zip_command)
		print zip_command

		if self.args['qt_thread']:
			def readyRead(*x):
				print 'handleOutput', x
			def readyReadStandardError(*x):
				print 'readyReadStandardError', x
			def readyReadStandardOutput(*x):
				print 'readyReadStandardOutput', x

			self.process = QtCore.QProcess()#args['qt_widget']

			self.process.readyRead.connect(readyRead)
			self.process.readyReadStandardError.connect(readyReadStandardError)
			self.process.readyReadStandardOutput.connect(readyReadStandardOutput)

			self.process.finished.connect(self._compress_callback)

			self.callback('Run QProcess'); LOG.debug('Run QProcess')
			flags = self.zip_command()
			self.process.start(flags[0], flags[1:])
		else:
			self.callback('Run subprocess...'); LOG.debug('Run subprocess')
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

	def _compress_callback(self, *x):#zip_command, stdout, stderr, tm):
		#tm = tm or time.time()
		#self._manager.something_happened.emit('zip done', {})
		print 'FITTESVINERI'
		#if snapshot_compressed.exists():
		snapshot_file_size =  round(self.paths.snapshot_file.size_kb()/1024, 2)
		if self.args['delete_snapshot_file']:
			self.paths.delete_sourcefile_copy.remove()

		#try:
		#	self.snapshot_dir.rmdir()
		#except:
		#	pass
		msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
				   % (round(time.time()-self._tm, 3),
				      round(self.paths.snapshot_file.size_kb()/1024, 2),
				      round(self.paths.snapshot_compressed.size_kb()/1024, 2)))
		print msg
		LOG.info(msg)
		self.callback(msg)
		LOG.debug(msg)
		#self.__log.debug('compressed file: %s' % self.snapshot_file)
		#self.logEntry(msg, filepath=self.snapshot_file)

		#self.register(self._message, self._screengrab_path)
		#self.appx.setArrowCursor()

		##self._manager.something_happened.emit('integrator_save_snapshot',
		##                                      {'context': self.context,
		##                                       'filepath': self.snapshot_compressed})


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = QtGui.QTextEdit()
	#widget.move(widget.pos().x(), widget.pos().y()-200)
	widget.resize(600, 300)
	widget.show()
	def callback(text):
		if widget.toPlainText():
			text = widget.toPlainText()+'\n\n'+text
		widget.setText(text)
		app.processEvents()
	#snapshot(sys.argv[1]
	snap = SnapShot(sys.argv[1], dialog=False, lazy=True, callback=callback,
	                qt_widget=widget, qt_thread=True)
	snap.callback
	snap.execute()
	app.exec_()