from __future__ import print_function
__all__ = ['SnapShot','main']

import os, sys, time
import datetime as dt

MAYA = 'maya' in sys.executable.lower()
if MAYA:
	import pymel.all as p

import snapshot_widget # local imports first (long story)
import register
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt, getWindowParent
import qshot.lib.helpers as h

import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))


PLACEHOLDER_SCREENGRAB_IMAGE=r"S:\pipeline\qshot_storage2\placeholders\IndianHeadTestPattern16x9.png"
MAYA_SAVE_FILE = False

SHOW_PROGRESS = not MAYA
"""Keep the dialog open while compressing. Off
by default in Maya, so the artist can keep on working."""

##SAVE_FIRST = False
##"""When running inside Maya, save the file before displaying dialog"""

##class Foo(object):
##	def bar(self):
##		pass
##
##
##def Bar(Foo):
##	def bar(self):
##		super(Bar, self).bar()
##
##	def bar2(self):
##		Foo.bar(self)


class SaveSnapShotDialog(snapshot_widget.SaveSnapShotDialog):
	def __init__(self, parent,
	             restrict_1_1 = False,
	             restrict_16_9 = False,
	             hideParent = False,
	             message = '',
	             windowTitle = 'Save Snapshot',
	             screenGrab = False):
		kwargs = locals().copy(); del(kwargs['self'])
		#super(SaveSnapShotDialog, self).__init__(*args, **kwargs)
		snapshot_widget.SaveSnapShotDialog.__init__(self, **kwargs) # super
		#if MAYA:
		#	# What up with PySide2?
		##self._gui.buttonBox.accepted.connect(self.accept)
		##self._gui.buttonBox.rejected.connect(self.reject)
		#else:
		self._gui.okButton.clicked.connect(self.accept)
		self._gui.cancelButton.clicked.connect(self.reject)
		self._gui.bottomLabel.hide()
		self._gui.bottomLabel.hide()
		self._gui.progressBar.hide()
		self._gui.screengrabAspectRatioOptions.hide()
		#self._gui.widget_2.setStyleSheet('background-color:rgb(40,40,40)')

	def keyPressEvent(self, event): #QKeyEvent
		if event.key() == Qt.Key_Enter:
			print_message(3, 'Key_Enter pressed')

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
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._images[-1], MAYA_SAVE_FILE)
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 4')
		elif self._snapfile:
			# capture.snap() image has already been saved to file
			# Todo: Maybe just create QPixMap from clipboard
			self.ok.emit(self._gui.commit_message.toPlainText(),
			             self._snapfile, MAYA_SAVE_FILE)
		elif self.pixmap:
			# Shotgun screengrab only stores image as pixmap, so it needs to be saved first
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			filepath = tempfile.str
			#tempfile.startfile()
			self.ok.emit(self._gui.commit_message.toPlainText(), filepath, False)
		else:
			self.ok.emit(self._gui.commit_message.toPlainText(), '', False)

	def reject(self):
		if MAYA:
			# Save no matter what
			self.hide()
			if MAYA_SAVE_FILE and p.sceneName():
				print_message(1,'# Cancelled snapshot - saving file')
				p.saveFile()
				print_message(1,'# '+p.sceneName())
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
			print(k.rjust(20)+': '+self.__dict__[k])


class SnapShot(object):
	def __init__(self, filepath,
	             message='',
	             save_file=MAYA_SAVE_FILE,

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

		print('\n','-'*100)
		self.paths.print_()
		print('-'*100)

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
		print_message(2, "show_thumbnail_dialog(%s, '%s', %s)")
		args = self.args
		dlg = SaveSnapShotDialog(args['qt_widget'],
			                     restrict_16_9 = args['screengrab_aspect_ratio'] in ('16:9',1.7),
			                     restrict_1_1 = args['screengrab_aspect_ratio'] in ('1',1),
			                     hideParent = False,
			                     windowTitle = 'Create Snapshot - %s' % filepath.name,
			                     message = args['message'])
		dlg.ok.connect(lambda *x: callback(filepath, *x))
		dlg.setModal(True)
		self.dialog = dlg

		if MAYA:
			print_message(2, "Maya: grabImage")
			dlg.grabImage()#self.context.step)
			dlg.show()
			dlg._gui.commit_message.setFocus()
		else:
			screenGrab = QtGui.QPixmap.grabWindow(QtGui.QApplication.desktop().winId())
			tempfile = Path().tempdir() / 'qshot_screengrab.png'
			screenGrab.save(tempfile)
			print_message(2, "Standalone: Saved screenshot to '%s'" % tempfile)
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
		print_message(1, "create_snapshot('%s', '%s', '%s')"
		         % (self.filepath, message, screengrab_tempfile)) # info

		if self.args['save_file'] and self.args['maya']:
			self._show_progress('Save scene')
			print_message(2, "Save Maya file %s" % p.sceneName())
			p.mel.eval('file -save')
			self._show_progress('Save scene done')

		# TODO: File copy should run in thread as well, so that we can hide the
		# dialog as quickly as possible
		# Actually, copying the file doesn't make all that much sense - might as
		# well compress the original (as long as user doesnt save it *again*,
		# but not much chanse of that, I hope). Copying with RoboCopy is fast
		# enough though.
		tm = time.time()
		self._show_progress('Copy file')
		print_message(2, "Copy '%s' to '%s'" % (self.filepath, paths.snapshot_file))

		cmd = (r'robocopy "%s" "%s" "%s"' \
		       % (self.filepath.parent, paths.snapshot_dir, self.filepath.name))
		process, stdout, stderr = h.subprocess(cmd, communicate=True)
		if SHOW_PROGRESS:
			print(stdout)
		print_message(1, 'Copied file in %s seconds' % round(time.time()-tm, 3))

		if screengrab_tempfile.exists():
			target = paths.snapshot_dir/'screengrab.png'
			self._show_progress('Copy screengrab')
			print_message(2, "Move '%s' to '%s'" % (screengrab_tempfile, target))
			screengrab_tempfile.rename(paths.snapshot_dir/'screengrab.png')
		else:
			print_message(2, 'no screengrab tempfile')

		self.write_metadata()
		self.compress()


	def write_metadata(self):
		import socket
		try:
			user_record = qshot.LoggedInUser.user
			userdata = dict((k, user_record[k])
			                for k in ('id','code','name','shortname'))
		except:
			userdata = {}
			user_record = None
		import qshot.projectpaths.resolve_path2 as res
		project, asset, step = '','',''
		try:
			projectname = unicode(res.project(self.filepath)   )
			assetname   = unicode(res.asset(self.filepath)     )
			step    = unicode(res.asset_step(self.filepath))
		except Exception as err:
			print('Resolve error:',repr(err))

		data = \
		    {'sourcefile':     self.filepath.str, # db sourcefile - what if multi/folder?
		     'message':        self.args['message'],
		     'user':           userdata,
		     'user_record':    user_record,
		     'hostname':       socket.gethostname(),
		     'snapshot':       True,
		     'code':           '%s/%s' % (self.filepath.name, self.paths.snapshot_dir.name),
		     'link_type':      'Asset' if asset else '',
		     'link_code':      assetname,
		     'step':           step,
		     'projectname':    project,
		     'snapshot_file':  self.paths.snapshot_compressed.name,
		     'snapshot_dir':   self.paths.snapshot_dir.str,
		     #'screengrab_path':self.paths.screengrab_path,
		     #'snapshot_date':  self.paths.snapshot_date,
		     'file_modified':  self.filepath.modified().datetime,
		     #'snapshot_dir':   self.paths.snapshot_dir.str,
		     #'snapshot_file':  self.paths.snapshot_file.str,
		     #'snapshot_compressed': self.paths.snapshot_compressed
		     }
		self.metadata = data
		self._resolve_entities(projectname, data, assetname)

		if self.filepath.ext2=='ma':
			import qshot.programs.maya.scene.read_ascii as read
			import qshot.programs.maya.scene.scene as scene
			data['maya_info'] = {
			    'range': read.readRange(self.filepath),
			    'fileInfo': scene.FileInfoRead(self.filepath).all(),
			    'references': read.readReferences(self.filepath)}


		jsondata = data.copy()
		jsondata.pop('user_record')
		for k, v in self.metadata.items():
			if isinstance(v, Path):
				jsondata[k] = unicode(v)
			##if isinstance(v, unicode):
			##	try:
			##		data[k] = str(v)
			##	except UnicodeEncodeError:
			##		pass
			if isinstance(v, dt.datetime):
				jsondata[k] = v.strftime('%Y-%m-%d %H.%M.%S')

		yaml_file = self.paths.snapshot_dir / 'snapshot.yml'
		json_file = self.paths.snapshot_dir / 'snapshot.json'

		try:
			from yaml import safe_dump
		except ImportError:
			sys.path.append(qshot.ROOT_EXTERNAL)
			from yaml import safe_dump
			sys.path.pop(-1)

		try:
			with open(yaml_file, 'w') as f:
				safe_dump(jsondata, f, default_flow_style=False)
		except Exception as err:
			print_message(1, 'Dumping Yaml failed: %s' % repr(err))

		import json
		with open(json_file, 'w') as f:
			json.dump(jsondata, f, indent=4)

	def _resolve_entities(self, projectname, data, assetname):
			import qshot.api as api
			if projectname:
				project = api.find('Project', code=projectname)
				if project:
					data['project'] = {'type': 'Project',
					                   'code': project[0].code,
					                   'name': project[0].name,
					                   'id': project[0].id}
			if assetname:
				asset = api.find('Asset', code=assetname, projectname=projectname)
				if asset:
					data['asset'] = {'type': 'Asset',
						             'code': asset[0].code,
						             'id': asset[0].id}


	def compress(self, qt_thread=False):
		#compress(self.paths.snapshot_file, self.paths.snapshot_compressed, self._compress_callback)
		self._tm = time.time()
		zip_command = self.zip_command()
		print_message(2, zip_command)

		if self.args['qt_thread']:
			def readyRead(*x):
				text = self.process.readAll()
				if not text:
					text = self.process.readAllStandardError()
				text = '\n  *  '.join(unicode(text).split('\n'))
				print_message(1, text)# info

			self.process = QtCore.QProcess()
			if SHOW_PROGRESS:
				self.process.readyRead.connect(readyRead)
			self.process.finished.connect(self._compress_callback)

			print_message(2, 'Run QProcess')
			self._show_progress('Compress file')

			flags = self.zip_command(as_list=True)
			self.process.start(flags[0], flags[1:])
		else:
			print_message(2, 'Run subprocess')
			from qshot.lib.helpers import subprocess
			process, stdout, stderr = subprocess(zip_command, communicate=True)
			self._zip_stdout = stdout
			self._zip_stderr = stderr
			self._compress_callback()

		if not SHOW_PROGRESS:
			print_message(1,'Compressing file. This may take a while, and will run in the background')
			QtGui.QDialog.accept(self.dialog)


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
		print_message(1, msg) # info
		self._show_progress('Done')

		if self.args['delete_snapshot_file']:
			self.paths.snapshot_file.remove()

		if self.dialog and self.args['close_when_done']:
			time.sleep(0.4)
			# calling close on dialog will lead to calling reject() in PySide2, which we dont want, since it will attempt to save the file over again
			QtGui.QDialog.accept(self.dialog)


	def _show_progress(self, message):
		if message=='Starting':
			self.dialog._gui.progressBar.show()
			self.dialog._gui.bottomLabel.setText('')
			self.dialog._gui.bottomLabel.setStyleSheet('')
			self._progress = 5
		#elif message=='Save scene':
		#	self._progress = 15
		#if message=='Save scene done':
		#	self._progress = 40
		elif message=='Compress file':
			self._progress = 50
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

def print_message(level, text):
	print('# [snapshot] '+text)

def main(filepath=''):
	if MAYA:
		if not filepath:
			filepath = p.sceneName()
		widget = getWindowParent()
	else:
		if not filepath:
			raise qshot.ArgumentError('Missing filepath')
		app = QtGui.QApplication([])
		from qshot.qt.darkscheme import applyScheme
		applyScheme(app, style='Plastique')
		widget = QtGui.QTextEdit()

	snap = SnapShot(filepath, dialog=True, lazy=True,
	                qt_widget=widget, qt_thread=True)
	snap.execute()
	if not MAYA:
		app.exec_()

if __name__=='__main__':
	print(sys.argv)
	main(sys.argv[1])