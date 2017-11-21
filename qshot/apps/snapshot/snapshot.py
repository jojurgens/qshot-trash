from __future__ import print_function
__all__ = ['SnapShot','main']

import os, sys, time
import datetime as dt

MAYA = 'maya' in sys.executable.lower()
if MAYA:
	import pymel.all as p

import snapshot_widget # local imports first (long story)
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt, getWindowParent
import qshot.lib.helpers as h
from qshot.thumbnail import DEFAULT_THUMBNAILS, DEFAULT_THUMBNAIL_FILES

import qshot.loggers as _loggers
LOG = _loggers.register_logger(_loggers.get_logname(__file__))


PLACEHOLDER_SCREENGRAB_IMAGE=r"S:\pipeline\qshot_storage2\placeholders\IndianHeadTestPattern16x9.png"
MAYA_SAVE_FILE = False
SHOW_PROGRESS = not MAYA

DEBUG = False#not MAYA
COMPRESS_FILE = not DEBUG # debug hack - NOT compresing files isnt reccomended, as json data will still contain the 7zip path
OPEN_SNAPDIR = True
DIALOG = not DEBUG
DONT_WAIT_FOR_INPUT = DEBUG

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
		sourcefile = ''
		if self._images:
			# Not sure if this is ever called
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 1')
			self.grabbedImages.emit(self._images)
			##__crashprint('qload_thumbnail', 'SaveSnapShotDialog.accept 2')
			sourcefile = str(self._images[-1])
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
			sourcefile = tempfile.str
			#tempfile.startfile()
			self.ok.emit(self._gui.commit_message.toPlainText(), sourcefile, False)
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
	def __init__(self, sourcefile):
		self.sourcefile = Path(sourcefile).bslash
		self.snapshot_date = '1908-05-01_34.78.61'
		self.snapshot_date = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
		self.snapshot_dir = Path(self.sourcefile.parent, '_snapshots',
		                         self.sourcefile.name, self.snapshot_date)

		self.snapshot_file = self.snapshot_dir / self.sourcefile.name
		self.snapshot_compressed =  self.snapshot_file + '.7z'

		self.screengrab_path = self.snapshot_dir / 'screengrab.png'

	def print_(self):
		for k in sorted(self.__dict__):
			print(k.rjust(20)+': '+self.__dict__[k])


class SnapShot(object):
	def __init__(self, sourcefile,
	             message = '',
	             save_file = MAYA_SAVE_FILE,

	             qt_widget=None,
	             dialog = DIALOG,
	             dialog_hide_parent=True,
	             close_when_done = True,

	             thumbnail_data = None,
	             screengrab_aspect_ratio = '16:9',

	             compress_file = True,
	             copy_sourcefile = True,
	             delete_snapshot_file = True,

	             workfile = None,
	             qt_thread = None,
	             lazy = False):
		self.args = locals().copy(); del(self.args['self'],self.args['sourcefile'])
		self.args['maya'] = MAYA
		if MAYA and not qt_widget:
			from qshot.qt import getWindowParent
			args['qt_widget'] = getWindowParent()

		self.sourcefile = Path(sourcefile)
		self.paths = SnapshotPaths(sourcefile)

		print('\n','-'*100)
		self.paths.print_()
		print('-'*100)

		self._progress = 0
		if not lazy:
			self.execute()

	def execute(self):
		if self.args['dialog']:
			self.show_thumbnail_dialog()

##(parent = args['qt_widget'],
##			                           sourcefile = self.sourcefile,
##			                           thumbnail_data = self.args['thumbnail_data'],
##			                           callback = lambda *x: self._dialog_callback(*x),
##			                           **args)
		else:
			self.dialog = None
			self.create_snapshot('', '')


	def show_thumbnail_dialog(self):
##		, parent, sourcefile='', callback=None,
##	                          screengrab_aspect_ratio = '16:9',
##	                          restrict_1_1 = False,
##	                          message = 'default_message', **swallow):
		if self.args['thumbnail_data']:
			raise qshot.ArgumentError('Write boring error message here')
		print_message(2, "show_thumbnail_dialog(%s, '%s', %s)")
		args = self.args
		dlg = SaveSnapShotDialog(parent or args['qt_widget'],
			                     restrict_16_9 = args['screengrab_aspect_ratio'] in ('16:9',1.7),
			                     restrict_1_1 = args['screengrab_aspect_ratio'] in ('1',1),
			                     hideParent = False,
			                     windowTitle = 'Create Snapshot - %s' % sourcefile.name,
			                     message = args['message'])
		dlg.ok.connect(lambda *x: self._dialog_callback(sourcefile, *x))
		dlg.setModal(True)
		self.dialog = dlg

		if MAYA:
			print_message(2, "Maya: grabImage")
			dlg.grabImage()#self.context.step)
			dlg.show()
			dlg._gui.commit_message.setFocus()
		else:
			if sourcefile.ext2 in ('ma','mb'):
				# use a default image for supported file types (Maya, etc)
				dlg._images.append(DEFAULT_THUMBNAILS['maya']['thumbnail_path'])
				screenGrab = QtGui.QPixmap(DEFAULT_THUMBNAILS['maya']['thumbnail_path'])
			else:
				# Take a screenshot of the desktop. Will most likely be useless, but at least
				# we'll have something to show in the gui
				screenGrab = QtGui.QPixmap.grabWindow(QtGui.QApplication.desktop().winId())
				tempfile = Path().tempdir() / 'qshot_screengrab.png'
				screenGrab.save(tempfile)
				print_message(2, "Standalone: Saved screenshot to '%s'" % tempfile)
				#pixmap = QtGui.QPixmap(PLACEHOLDER_SCREENGRAB_IMAGE)
			dlg._gui.screenGrabButton.setImage(screenGrab)
			dlg.pixmap = screenGrab
		dlg.show()

		if DONT_WAIT_FOR_INPUT:
			dlg.accept()

	def _dialog_callback(self, snapshot_file, message, screengrab_tempfile, tm=None):
		self._show_progress('Starting')
		self.create_snapshot(message, screengrab_tempfile)


	def create_snapshot(self, message, screengrab_tempfile):
		"""
		Save the file, copy it to the snapshot folder, zip it and delete the copy.
		Finally, call register() to add a db entry
		"""
		args, paths = self.args, self.paths
		# sourcefile should no longer be passed around by Snapshot dialog!
		args['message'] = message

		screengrab_tempfile = Path(screengrab_tempfile)
		print_message(1, "create_snapshot('%s', '%s', '%s')"
		         % (self.sourcefile, message, screengrab_tempfile)) # info

		if self.args['save_file'] and self.args['maya']:
			self._show_progress('Save scene')
			print_message(2, "Save Maya file %s" % p.sceneName())
			p.mel.eval('file -save')
			self._show_progress('Save scene done')

		self._copy_sourcefile(paths)

		#if screengrab_tempfile and screengrab_tempfile.exists():
		self._do_screengrab_things(screengrab_tempfile)
		#else:
		#	print_message(2, 'no screengrab tempfile')

		self.compress()
		self.write_metadata()


	def _copy_sourcefile(self, paths):
		# TODO: File copy should run in thread as well, so that we can hide the
		# dialog as quickly as possible
		# Actually, copying the file doesn't make all that much sense - might as
		# well compress the original (as long as user doesnt save it *again*,
		# but not much chanse of that, I hope). Copying with RoboCopy is fast
		# enough though.
		tm = time.time()
		self._show_progress('Copy file')
		print_message(2, "Copy '%s' to '%s'" % (self.sourcefile, paths.snapshot_file))

		cmd = (r'robocopy "%s" "%s" "%s"' \
	           % (self.sourcefile.parent, paths.snapshot_dir, self.sourcefile.name))
		process, stdout, stderr = h.subprocess(cmd, communicate=True)
		if SHOW_PROGRESS:
			print(stdout)
		print_message(1, 'Copied file in %s seconds' % round(time.time()-tm, 3))


	def _do_screengrab_things(self, screengrab_tempfile):
		# `screengrab_tempfile` will ussually be created by the SnapShot dialog.
		# When running without gui, we may pass a complete thumbnail_data dict,
		# containing the info that is saved to Qshot for each thumbnail. This is
		# the case, for example, when a snapshot is created as part of a publish,
		# in which case we reuse the ProjectFile record's thumbnail and
		# screengrab
		paths = self.paths
		self._show_progress('Copy screengrab')
		if self.args['thumbnail_data'] and not screengrab_tempfile:
			thm = self.args['thumbnail_data']
			thumb, thumb_source = Path(thm['thumbnail_path']), Path(thm['thumbnail_source'])
			thumb_source.copy(paths.snapshot_dir/'screengrab.png')
			thumb.copy(paths.snapshot_dir/'thumbnail.png')
			self._default_screengrab = thm.get('default_thumbnail',False)
		else:
			print_message(2, "Move '%s' to '%s'" % (screengrab_tempfile,
			                                        paths.snapshot_dir/'screengrab.png'))
			if screengrab_tempfile.name in DEFAULT_THUMBNAIL_FILES:
				screengrab_tempfile.copy(paths.snapshot_dir/'screengrab.png')
				screengrab_tempfile.copy(paths.snapshot_dir/'thumbnail.png')
				self._default_screengrab = True
			else:
				screengrab_tempfile.rename(paths.snapshot_dir/'screengrab.png')
				self._default_screengrab = False


	def write_metadata(self):
		paths = self.paths
		self._show_progress('Save metadata')
		import qshot.apps.snapshot.register as register
		self.metadata = register.WriteMeta(self.sourcefile,
		                                   snapshot_compressed = self.paths.snapshot_compressed,
		                                   snapshot_dir = self.paths.snapshot_dir,
		                                   message = self.args['message'],
		                                   #workfile = self.args['workfile'],
		                                   default_screengrab = self._default_screengrab,
		                                   #thumbnail_data = self.args['thumbnail_data'],
		                                   #workfile = self.args['workfile']
		                                   )
		self.metadata.save()

		#def __init__(self, data, screengrab_path, thumbnail_dict, project, entity, lazy=False):
		if self.args['thumbnail_data']:
			screengrab_path = ''
		else:
			screengrab_path = self.paths.snapshot_dir / 'screengrab.png'

		self.register_db = \
		    register.RegisterDb(data = self.metadata.json_data(),
		                        screengrab_path = screengrab_path,
		                        thumbnail_data = self.args['thumbnail_data'],
		                        project = self.metadata._project,
		                        entity = self.metadata._entity,
		                        json_path = self.metadata.json_file,
		                        yaml_path = self.metadata.yaml_file,
		                        workfile = self.args['workfile'])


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
			if COMPRESS_FILE:
				self.process.start(flags[0], flags[1:])
			else:
				self._compress_callback()
		else:
			print_message(2, 'Run subprocess')
			from qshot.lib.helpers import subprocess
			if COMPRESS_FILE:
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
		zipfile_size = 0
		zip_exists = self.paths.snapshot_compressed.exists()
		if zip_exists:
			zipfile_size = round(self.paths.snapshot_compressed.size_kb()/1024, 2)

		msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
				   % (round(time.time()-self._tm, 3),
				      round(self.paths.snapshot_file.size_kb()/1024, 2),
				      zipfile_size))
		print_message(1, msg) # info
		self._show_progress('Done')

		if self.args['delete_snapshot_file'] and zip_exists:
			self.paths.snapshot_file.remove()

		if self.dialog and self.args['close_when_done']:
			time.sleep(0.4)
			# calling close on dialog will lead to calling reject() in PySide2, which we dont want, since it will attempt to save the file over again
			QtGui.QDialog.accept(self.dialog)
		if OPEN_SNAPDIR:
			self.paths.snapshot_dir.startfile()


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
		elif message=='Save metadata':
			self._progress = 50
		elif message=='Compress file':
			self._progress = 65
		elif message=='Done':
			self._progress = 100
		else:
			self._progress += 10

		if self.dialog:
			self.dialog._gui.progressBar.show()
			self.dialog._gui.bottomLabel.show()
			self.dialog._gui.progressBar.setValue(self._progress)
			self.dialog._gui.bottomLabel.setText(message)
			QtGui.QApplication.processEvents()

def print_message(level, text):
	print('# [snapshot] '+text)

def main(sourcefile='', **kwargs):
	if MAYA:
		if not sourcefile:
			sourcefile = p.sceneName()
		widget = getWindowParent()
	else:
		if not sourcefile:
			raise qshot.ArgumentError('Missing sourcefile')
		app = QtGui.QApplication([])
		from qshot.qt.darkscheme import applyScheme
		applyScheme(app, style='Plastique')
		widget = QtGui.QTextEdit()

	snap = SnapShot(sourcefile, lazy=True,
	                qt_widget=widget, qt_thread=True,
	                **kwargs)
	snap.execute()
	if not MAYA:
		app.exec_()

##if __name__=='__main__':
##	print(sys.argv)
##	if len(sys.argv)==2:
##		main(sys.argv[1])
##	else:
##		main(r'N:\kutoppen\asset\char\klara\model\dev\klara_model.ma')
if __name__=='__main__':
	from qshot.sql.model import ProjectFile
	workfile = ProjectFile.find_one(ProjectFile.id==873)
	main(sourcefile=r"S:\pipeline\test_projects\qshot_test_project\asset\animal\kill\model\dev\kill_model.ma",
	     thumbnail_data = workfile.thumbnail,
	     workfile = workfile,
	     dialog = False)