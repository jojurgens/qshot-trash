from __future__ import print_function
__all__ = ['SnapShot','main']

import os, sys, time
import datetime as dt
from fnmatch import fnmatch

MAYA = 'maya' in sys.executable.lower()
if MAYA:
	import pymel.all as p

import snapshot_widget # local imports first (long story)
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt, getWindowParent
import qshot.lib.helpers as h
from qshot.thumbnail import DEFAULT_THUMBNAILS, DEFAULT_THUMBNAIL_FILES

import qshot.loggers2 as _loggers
from qshot.lib.error_reporting import catch_errors, ErrorLogger
from qshot.apps.snapshot._debug import GlobalTimer
#REPORTER = ErrorLogger(environment='qshot', suppress_reinit_warning=False)

PLACEHOLDER_SCREENGRAB_IMAGE = qshot.STORAGE + "/placeholders/IndianHeadTestPattern16x9.png"
MAYA_SAVE_FILE = False
SHOW_PROGRESS = not MAYA

DEBUG = False # not MAYA
COMPRESS_FILE = False # debug hack - NOT compressing files isnt recommended, as json data will still contain the 7zip path
MULTI_COMPRESS = False
OPEN_SNAPDIR = DEBUG
DIALOG = not DEBUG
DONT_WAIT_FOR_INPUT = DEBUG

def refresh():
	import register
	reload(register)

LOG = _loggers.getLogger(_loggers.getLogName(__file__))

class SnapshotPaths(object):
	def __init__(self, sourcefile):
		self.sourcefile = Path(sourcefile).bslash
		self.snapshot_date = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
		self.snapshot_dir = Path(self.sourcefile.parent, '_snapshots',
		                         self.sourcefile.name, self.snapshot_date)

		self.snapshot_file = self.snapshot_dir / self.sourcefile.name
		self.snapshot_compressed =  self.snapshot_file + '.7z'

		self.screengrab_path = self.snapshot_dir / 'screengrab.png'

	def print_(self):
		for k in sorted(self.__dict__):
			print(k.rjust(20)+': '+self.__dict__[k])
			LOG.debug(k.ljust(20)+': '+self.__dict__[k])


class SnapShot(object):
	_log = LOG

	def __init__(self, sourcefile,
	             extra_files = None,
	             message = '',
	             save_file = MAYA_SAVE_FILE,

	             qt_widget=None,
	             dialog = DIALOG,
	             dialog_hide_parent=True,
	             close_when_done = True,

	             thumbnail_data = None,
	             screengrab_tempfile = '',
	             screengrab_aspect_ratio = '16:9',

	             compress_file = True,
	             copy_sourcefile = True,
	             delete_snapshot_file = False,

	             projectfile = None,
	             qt_thread = True,
	             lazy = False,
	             metadata = None):
		self._log.info('Snapshot %s' % sourcefile)
		self.args = locals().copy(); del(self.args['self'],self.args['sourcefile'])
		self.args['maya'] = MAYA
		#self._log.info(str(self.args))

		if MAYA and not qt_widget:
			from qshot.qt import getWindowParent
			self.args['qt_widget'] = getWindowParent()

		# The file that we're snapshotting. Usually the current Maya file
		self.sourcefile = Path(sourcefile)

		# Get paths to snapshot folder, screengrab etc
		self.paths = SnapshotPaths(sourcefile)
		self.dialog = None

		if extra_files:
			assert isinstance(extra_files, dict), TypeError('extra_files')

		# Additional files we want to save, such as Alembic stuff
		self.extra_files = extra_files or {}

		print('\n','-'*100)
		self.paths.print_()
		print('-'*100)

		self._progress = 0

		self._timer = GlobalTimer('Snapshot')
		if not lazy:
			self.execute(screengrab_tempfile)

	@catch_errors
	def execute(self, screengrab_tempfile=''):
		self._log.info('')
		if self.args['dialog']: # Make a screengrab and show the dialog
			self.show_thumbnail_dialog()
			self._log.debug('Waiting for user input...')
		else:
			self.create_snapshot(self.args['message'],
			                     screengrab_tempfile=screengrab_tempfile)


	def show_thumbnail_dialog(self, parent=None):
##		self._log.info('')
		if self.args['thumbnail_data']:
			raise qshot.exc.ArgumentError('Write boring error message here')
		self._log.debug("show_thumbnail_dialog(%s, '%s', %s)")
		args = self.args
		dlg = snapshot_widget.MainDialog(
		                         parent or args['qt_widget'],
			                     restrict_16_9 = args['screengrab_aspect_ratio'] in ('16:9',1.7),
			                     restrict_1_1 = args['screengrab_aspect_ratio'] in ('1',1),
			                     hideParent = False,
			                     windowTitle = 'Create Snapshot - %s' % self.sourcefile.name,
		                         message = args['message'])
		dlg.ok.connect(lambda *x: self._dialog_callback(self.sourcefile, *x))
		dlg.setModal(True)
		self.dialog = dlg
		self._timer.log('Showing dialog')

		if MAYA:
			self._log.debug("Maya: grabImage")
			# Stupid hack - whether to just use Qt to grab the main Maya window,
			# or playblast (we don't use playblast on animation scenes, as that
			# can easily be very slow, dependig on how heavy the scene is)
			fancyScreenGrab = not any([fnmatch(self.paths.sourcefile.fslash, '*footage*anim/q*'),
			                           fnmatch(self.paths.sourcefile.fslash, '*footage*light/q*')])
			dlg.grabImage(fancyScreenGrab=fancyScreenGrab)# step=self.context.step)
			dlg.show()
			dlg._gui.commit_message.setFocus()
		else:
			if self.sourcefile.ext2 in ('ma','mb'):
				# use a default image for supported file types (Maya, etc)
				dlg._images.append(DEFAULT_THUMBNAILS['maya_file']['thumbnail_path'])
				screenGrab = QtGui.QPixmap(DEFAULT_THUMBNAILS['maya_file']['thumbnail_path'])
			else:
				# Take a screenshot of the desktop. Will most likely be useless, but at least
				# we'll have something to show in the gui
				screenGrab = QtGui.QPixmap.grabWindow(QtGui.QApplication.desktop().winId())
				tempfile = Path().tempdir() / 'qshot_screengrab.png'
				screenGrab.save(tempfile)
				self._log.debug("Standalone: Saved screenshot to '%s'" % tempfile)
			dlg._gui.screenGrabButton.setImage(screenGrab)
			dlg.pixmap = screenGrab
		self._timer.log('Created screengrab')
		dlg.show()

		if DONT_WAIT_FOR_INPUT:
			dlg.accept()

	def _dialog_callback(self, snapshot_file, message, screengrab_tempfile, tm=None):
		self._log.info('')
		self._show_progress('Starting')
		# Write the json and yaml files to the snapshot folder,
		# then call register.RegisterDb
		self.create_snapshot(message, screengrab_tempfile)

	def create_snapshot(self, message, screengrab_tempfile):
		"""
		Save the file, copy it to the snapshot folder, zip it and delete the copy.
		Finally, call register() to add a db entry
		"""
		args, paths = self.args, self.paths
		# sourcefile should no longer be passed around by Snapshot dialog!
		args['message'] = message
		self._add_xgen_files()

		# Copy the script for the Snapshot History dialog to the main snapshot dir
		self._copy_snapshot_log_pyw()

		#screengrab_tempfile = Path(screengrab_tempfile)

		msg = "Start create_snapshot('%s', '%s', '%s')" % (self.sourcefile, message, screengrab_tempfile)
		self._timer.log(msg); self._log.info(msg)

		if self.args['save_file'] and self.args['maya']:
			self._show_progress('Save scene')
			self._log.debug("Save Maya file %s" % p.sceneName())
			p.mel.eval('file -save')
			self._show_progress('Save scene done')
			self._timers('Save scene done')

		self._copy_sourcefile(paths)

		#if screengrab_tempfile and screengrab_tempfile.exists():
		self._do_screengrab_things(screengrab_tempfile)
		#else:
		#	self._log.debug('no screengrab tempfile')

		if self.extra_files and MULTI_COMPRESS:
			self.multi_compress()
		else:
			self.compress()
		self.write_metadata()
		self._timer.echo(reset_all=True)

	def _add_xgen_files(self):
		"""Look for xgen folder in the sourcefile\s parent folder, and add them"""
		xgens = self.sourcefile.parent.files('*.xgen')
		if xgens:
			self._log.debug('Add %i xgen files' % len(xgens))
			self.extra_files['xgen'] = map(str, xgens)

	def _copy_sourcefile(self, paths):
		# TODO: File copy should run in thread as well, so that we can hide the
		# dialog as quickly as possible
		# Actually, copying the file doesn't make all that much sense - might as
		# well compress the original (as long as user doesnt save it *again*,
		# but not much chance of that, I hope). Copying with RoboCopy is fast
		# enough though.
		self._log.info('')
		self._show_progress('Copy file')

		files = [self.sourcefile]
		if self.extra_files:
			for v in self.extra_files.values():
				if isinstance(v, (list, tuple)):
					files.extend(v)
				else:
					files.append(v)

		for source in files:
			source = Path(source)
			target = paths.snapshot_dir / source.name
			self._log.debug("Copy '%s' to '%s'" % (source, target))

			cmd = (r'robocopy "%s" "%s" "%s"' \
				   % (source.parent, paths.snapshot_dir, source.name))
			process, stdout, stderr = h.subprocess(cmd, communicate=True)
			if SHOW_PROGRESS:
				print(stdout)
			msg = "Copied '%s' to '%s'" % (source, target)
			self._timer.log(msg); self._log.info('  # '+msg)

	def _copy_snapshot_log_pyw(self):
		"""
		Make a copy of the pyw file for launching the Snapshot History dialog
		from any snapshot folder"""
		snapshot_log = (self.paths.sourcefile.parent / '_snapshots/snapshot_log.pyw')
		if not snapshot_log.exists():
			self._log.nag('')
			pyw = Path(__file__).parent / 'ui/snapshot_log.pyw'
			pyw.copy(snapshot_log)

	def _do_screengrab_things(self, screengrab_tempfile):
		# `screengrab_tempfile` will usually be created by the SnapShot dialog.
		# When running without gui, we may pass a complete thumbnail_data dict,
		# containing the info that is saved to Qshot for each thumbnail. This is
		# the case, for example, when a snapshot is created as part of a publish,
		# in which case we reuse the ProjectFile record's thumbnail and
		# screengrab
		self._log.info('')
		paths = self.paths
		screengrab_tempfile = Path(screengrab_tempfile)
		self._show_progress('Copy screengrab')

		if self.args['thumbnail_data'] and not screengrab_tempfile:
			# Use thumbnail data that's been passed by caller
			thm = self.args['thumbnail_data']
			thumb, thumb_source = Path(thm['thumbnail_path']), Path(thm['thumbnail_source'])
			thumb_source.copy(paths.snapshot_dir/'screengrab.png')
			thumb.copy(paths.snapshot_dir/'thumbnail.png')
			self._default_screengrab = thm.get('default_thumbnail',False)
		else:
			self._log.debug("Move '%s' to '%s'" % (screengrab_tempfile,
			                                       paths.snapshot_dir/'screengrab.png'))
			if screengrab_tempfile.name in DEFAULT_THUMBNAIL_FILES:
				screengrab_tempfile.copy(paths.snapshot_dir/'screengrab.png')
				screengrab_tempfile.copy(paths.snapshot_dir/'thumbnail.png')
				self._default_screengrab = True
			elif screengrab_tempfile:
				if not screengrab_tempfile.exists():
					print('Screengrab tempfile doesnt exist for some reason (%s)' % screengrab_tempfile)
					self._default_screengrab = None
				else:
					# Copy screengrab file from its current location (usually temp folder)
					# Fixme: just move it if it's in the temp folder (but then we'll
					# need to change the path that will be passed tos RegisterDb)
					screengrab_tempfile.rename(paths.snapshot_dir/'screengrab.png')
					self._default_screengrab = False
			else:
				self._default_screengrab = None

	def write_metadata(self):
		"""Writes the json and yaml files to the snapshot folder, then calls register.RegisterDb"""
		self._log.debug('')
		paths = self.paths
		self._show_progress('Save metadata')
		import qshot.apps.snapshot.register as register

		args = dict(sourcefile = self.sourcefile,
		            extra_files = self.extra_files,
		            snapshot_compressed = (self.paths.snapshot_compressed if COMPRESS_FILE
		                                   else self.paths.snapshot_file),
		            snapshot_dir = self.paths.snapshot_dir,
		            message = self.args['message'],
		            #projectfile = self.args['projectfile'],
		            default_screengrab = self._default_screengrab,
		            #thumbnail_data = self.args['thumbnail_data'],
		            #projectfile = self.args['projectfile']
		            metadata = self.args['metadata'])
		self.metadata = register.WriteMeta(**args)
		self._timer.log('Saved metadata')

		saved_data, json_file, yaml_file = self.metadata.save()

		##def __init__(self, data, screengrab_path, thumbnail_dict, project, entity, lazy=False):
		if self.args['thumbnail_data']:
			screengrab_path = ''
		else:
			screengrab_path = self.paths.snapshot_dir / 'screengrab.png'

		self.register_db = \
		    register.RegisterDb(data = saved_data,
		                        screengrab_path = screengrab_path,
		                        thumbnail_data = self.args['thumbnail_data'],
		                        json_path = json_file,
		                        yaml_path = yaml_file)
		self._timer.log('Registered entry in database')


	def compress(self, qt_thread=False):
		self._log.info('')
		#compress(self.paths.snapshot_file, self.paths.snapshot_compressed, self._compress_callback)
		self._tm = time.time()
		#self._log.debug(zip_command)

		if self.args['qt_thread']:
			def readyRead(*x):
				text = self.process.readAll()
				if not text:
					text = self.process.readAllStandardError()
				text = '\n  *  '.join(unicode(text).split('\n'))
				print_message(1, text, self._timer) # dont log this, and printing should probably be disabled or optional
				self._log.info('  # Finished compressing file')
				self._timer.log('Compressed file')

			self.process = QtCore.QProcess()
			if SHOW_PROGRESS:
				self.process.readyRead.connect(readyRead)
			self.process.finished.connect(self._compress_callback)

			if COMPRESS_FILE: # debug hack
				self._show_progress('Compress file')

				flags = self.zip_command(sourcefile = self.paths.snapshot_file,
					                     zipfile = self.paths.snapshot_compressed,
					                     as_list = True)
				self._log.debug('Run QProcess')
				print_message(1,'Compressing file. This may take a while, and will run in the background', self._timer)
				self.process.start(flags[0], flags[1:])
			else:
				self._log.warn('COMPRESS_FILE is False')
				self._compress_callback()
		else:
			self._log.debug('Run subprocess')
			from qshot.lib.helpers import subprocess
			if COMPRESS_FILE:
				process, stdout, stderr = subprocess(zip_command, communicate=True)
				self._zip_stdout = stdout
				self._zip_stderr = stderr
			self._compress_callback()

		if self.dialog:
			QtGui.QDialog.accept(self.dialog)


	if MULTI_COMPRESS:
		def multi_compress(self, qt_thread=False):
			self._log.info('')
			def readyRead(*x):
				text = self.process.readAll()
				if not text:
					text = self.process.readAllStandardError()
				text = '\n  *  '.join(unicode(text).split('\n'))
				print_message(1, text, self._timer)# info

			#compress(self.paths.snapshot_file, self.paths.snapshot_compressed, self._compress_callback)
			# fixme: It's pointless to compress super-small files, like py
			self._tm = time.time()
			files = [self.sourcefile] + self.extra_files.values()
			for source in files:
				# paths for default file is set on SnapshotPaths - should clean up
				source = Path(source)
				copied_file = self.paths.snapshot_dir / source.name
				zipped_file = copied_file + '.7z'

				if source==self.sourcefile:
					assert copied_file==self.paths.snapshot_file
					assert zipped_file==self.paths.snapshot_compressed
				self._log.debug('zipped_file: %s'%zipped_file)

				self.process = QtCore.QProcess()
				if SHOW_PROGRESS: # debug hack
					self.process.readyRead.connect(readyRead)
				self.process.finished.connect(self._compress_callback)

				self._log.debug('Run QProcess')
				self._show_progress('Compress file')

				flags = self.zip_command(as_list=True)
				if COMPRESS_FILE:
					self.process.start(flags[0], flags[1:])
				else:
					# Hack: We use _compress_callback even when not compressing,
					# since that runs the final cleanup code. Fix later
					self._compress_callback()

			print_message(1,'Compressing file. This may take a while, and will run in the background', self._timer)
			if self.dialog:
				QtGui.QDialog.accept(self.dialog)


	def zip_command(self, sourcefile, zipfile, as_list=False):
		tokens = [r'"C:\Program Files\7-Zip\7z.exe"',
		          'a',
		          '-t7z',
		          #'"%s"' % self.paths.snapshot_compressed,
		          '"%s"' % zipfile,
		          '-bt',
		          #'"%s"' % self.paths.snapshot_file
		          '"%s"' % sourcefile]
		if as_list:
			result = [x.replace('"', '') for x in tokens]
		else:
			result = ' '.join(tokens)
		self._log.info(unicode(result))
		return result

	def _compress_callback(self, *x):
		self._log.info('')
		# S:\pipeline\test_projects\qshot_test_project\asset\prop\thing_01\model\dev\_snapshots\thing_01_model.ma\2017-12-04_02.57.12\thing_01_model.ma
		if COMPRESS_FILE:
			snapshot_file_size =  round(self.paths.snapshot_file.size_kb()/1024, 2)
			zipfile_size = 0
			zip_exists = self.paths.snapshot_compressed.exists()
			if zip_exists: # S:\pipeline\test_projects\qshot_test_project\asset\prop\thing_01\model\dev\_snapshots\thing_01_model.ma\2017-12-04_02.57.12\thing_01_model.ma.7z
				zipfile_size = round(self.paths.snapshot_compressed.size_kb()/1024, 2)

			msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
				       % (round(time.time()-self._tm, 3),
				          round(self.paths.snapshot_file.size_kb()/1024, 2),
				          zipfile_size))
			print_message(1, msg, self._timer); self._log.info('  # '+msg)

		self._show_progress('Done')

# Oh, darn
##			if self.args['delete_snapshot_file'] and zip_exists:
##				self.paths.snapshot_file.remove()

		if self.dialog and self.args['close_when_done']:
			time.sleep(0.4)
			# Calling close on dialog will lead to calling reject() in PySide2,
			# which we don't want, since it will attempt to save the file over again
			QtGui.QDialog.accept(self.dialog)

		if OPEN_SNAPDIR:
			self.paths.snapshot_dir.startfile()

	if MULTI_COMPRESS:
		def _multi_compress_callback(self, zip_sourcefile, zipped_file):
			"""Callback for 7zip QProcess.

			``zip_sourcefile`` is the file that was compressed - and which will be deleted.
			For example *_snapshots\thing_01_model.ma\2017-12-04_02.57.12\thing_01_model.ma**.

			``zipped_file`` is the resulting file.
			For example *_snapshots\thing_01_model.ma\2017-12-04_02.57.12\thing_01_model.ma.7z**
			"""
			self._log.info('')
			# Implementing support for zipping extra_files
			snapshot_file_size =  round(self.paths.snapshot_file.size_kb()/1024, 2)
			zipfile_size = 0
			zip_exists = self.paths.snapshot_compressed.exists()
			if zip_exists:
				zipfile_size = round(self.paths.snapshot_compressed.size_kb()/1024, 2)

			msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
				       % (round(time.time()-self._tm, 3),
				          round(self.paths.snapshot_file.size_kb()/1024, 2),
				          zipfile_size))
			print_message(1, msg, self._timer); self._log.info('  # '+msg)
			self._show_progress('Done')
# FUCK
##			if self.args['delete_snapshot_file'] and zip_exists:
##				self.paths.snapshot_file.remove()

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
		self._log.nag('_show_progress %i %s' % (self._progress, message))

def print_message(level, text, timer=None):
	if timer:
		timer.log(text)
	else:
		print('# [snapshot] '+text)

def main(sourcefile='', **kwargs):
	if MAYA:
		if not sourcefile:
			sourcefile = p.sceneName()
		widget = getWindowParent()
	else:
		if not sourcefile:
			raise qshot.exc.ArgumentError('Missing sourcefile')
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

##if __name__=='__main__':
##	from qshot.sql.model import ProjectFile
##	projectfile = ProjectFile.find_one(ProjectFile.id==873)
##	main(
##	    #sourcefile=r"N:\kutoppen\footage\q001.0\shots\q001.0_s001.0\comp\q001.0_s001.0_comp_v001_jj.nk",
##	    sourcefile=r'N:\kutoppen\footage\q001.0\anim\q001.0_s004.0_s007.0_anim.ma',
##	    #thumbnail_data = projectfile.thumbnail,
##	    #projectfile = projectfile,
##	    dialog = False)

if __name__=='__main__':
	#ARGS = {
	#    'dialog': True,
	#    'extra_files': {'cache_info': u'S:/pipeline/test_projects/qshot_test_project/asset/prop/thing_01/.config/pub_model.py',
	#                    'official_abc': u'S:/pipeline/test_projects/qshot_test_project/asset/prop/thing_01/model\\thing_01_model.abc',
	#                    'official_model': u'S:/pipeline/test_projects/qshot_test_project/asset/prop/thing_01/model\\thing_01_model.mb'},
	#    #'message': 'Publish',
	#    'save_file': False,
	#    #'screengrab_tempfile': u'C:\\Users\\jo\\AppData\\Local\\Temp\\blast3.0085.jpg',
	#    'sourcefile': Path('S:/pipeline/test_projects/qshot_test_project/asset/prop/thing_01/model/dev/thing_01_model.ma'),
	#    'metadata': {'publish': True,
	#                 'fuckadoodle': True}
	#}
	#main(**ARGS)
	ARGS = {
	    'dialog': True,
	    'save_file': False,
	    #'screengrab_tempfile': u'C:\\Users\\jo\\AppData\\Local\\Temp\\blast3.0085.jpg',
	    'sourcefile': Path(r"N:\sabeltann\asset\char\pinky\model\dev\pinky_model.ma"),
	    'metadata': {'publish': True,
	                 'fuckadoodle': True}
	}
	main(**ARGS)

##	import sys
##	sys.path.insert(1, r'C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2')
##	from qshot.apps.snapshot import SnapShot
##	sourcefile = r'C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\qshot\apps\snapshot\snapshot.py' # replace this
##	snap = SnapShot(sourcefile, dialog=False)
##	snap.execute()