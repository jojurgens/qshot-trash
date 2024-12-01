from __future__ import division, print_function
from qshot.qsix import basestring
import six

import os, sys, time
import datetime as dt
import weakref


import qshot
import qshot.core
import qshot.core.support

##import qshot.icons2 as qicons
from qshot import Path
from qshot import loggers
from qshot.qt import QtCore, QtGui
from qshot.api import publish as api_publish
from qshot.api import _base as api_base
import qshot.thumbnail as thumb

from ..datatypes import AssetVariant
from .. import constants as c
from . import command_manager
from .register_helpers import register_new_workfile, register_snapshot

if c.MAYA:
	import maya.cmds as mc  # type: ignore
	import maya.mel as mel  # type: ignore
	from qscripts.apps.maya import qload_commands as qcm  # type: ignore
elif qshot.EXECUTABLE == 'nuke':
	import nuke  # type: ignore

FILE_NOT_REGISTERED = 'FILE_NOT_REGISTERED'
SNAPSHOT_SAVE_FIRST = True
ZIP_SUBPROCESS = True


def _tooltip(command, text):
	if qshot.DEBUGMODE:
		return '<b>%s</b><br>%s <font color=grey># 83471</font>' % (command, text)
	return text


class _SnapShot_Register_base(command_manager.Command):
	_log = loggers.getLogger(__name__ + '._SnapShot_Register_base')
	_screengrabWindowTitle = ''

	def logEntry(self, operation, **args):
		args['operation'] = operation
		self._manager.something_happened.emit('log', args)


	def execute(self, filepath, variation, operation='',
	            show_thumbnail_dialog=True, message='', create_snapshot=True):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariant)

		self._log.debug(
		    '_SnapShot_Register_base - op=%s %s %s' % (operation, filepath, variation)
		)
		assert show_thumbnail_dialog is None or isinstance(show_thumbnail_dialog, bool)
		assert message is None or isinstance(message, basestring)
		self.filepath = filepath
		self.variation = variation  # yes, it's used

		if operation == c.REGISTER_DEFAULT_FILE:
			# fixme: message is set elsewhere when doing Save As, but have to set it
			# here for this. Fix later
			return self._do_it(message or 'Register existing file', '')

		elif (
		    c.MAYA
		    and Path(command_manager._sceneName())._path_equal(filepath)
		    and show_thumbnail_dialog
		    ):
			self._log.debug('Show save prompt')
			import qshot.programs.maya.scene as scene

			scene.savePrompt(ignoreEmptyScene=True)  # FixMe: Do we really wanna save?

			if not message and operation == c.REGISTER_EXISTING_FILE:
				message = 'Registered existing file'
			self._show_thumbnail_dialog(variation.step, message)
		else:
			self._do_it(message, '', create_snapshot=create_snapshot)

		# CommandManager expects to get the result back from execute() and will
		# emit signals depending on the result. But since we're using a dialog
		# here, we just return False, pretending that nothing happened, then do the
		# rest of the work in _do_save(), which is called by the dialog's
		# callback, _do_it()
		return False

	SCREENGRAB = False

	def _show_thumbnail_dialog(self, step, message=''):
		self._log.debug('')

		if 1:
			REUSE_SCREENGRAB_DLG = False
			# TODO: should only show thumbnail dialog if registering curently open file
			if (not REUSE_SCREENGRAB_DLG
			    and self.app.registry.things['screenGrabDialog']):
				# just delete each sucker for now
				dlg = self.app.registry.things['screenGrabDialog'][0]
				self.app.__dict__.setdefault('_deleted', [])
				self.app._deleted.append(dlg)
				dlg.deleteLater()
				self.app.registry.things['screenGrabDialog'] = []

			if not self.app.registry.things['screenGrabDialog']:
				import qsnap.snapshot_widget as snapshot_widget

				dlg = snapshot_widget.SaveSnapShotDialog(
				    parent=self.parent(),
				    restrict_16_9=True,
				    hideParent=True,
				    windowTitle=self._screengrabWindowTitle,
				    message=message,
				)
				dlg._gui.screenGrabButton.startGrab.connect(
				    lambda: self._on_start_grab(dlg)
				)
				dlg._gui.screenGrabButton.endGrab.connect(
				    lambda: self._on_end_grab(dlg)
				)
				# dlg._gui.screenGrabButton.after_grab = self._on_end_grab
				dlg.ok.connect(lambda *x: self._do_it(*x))
				self.app.registry.things['screenGrabDialog'].append(weakref.proxy(dlg))
			else:
				dlg = self.app.registry.things['screenGrabDialog'][-1]

			if c.MAYA:
				if self.SCREENGRAB:
					# We need a little bit of time to hide the main gui, so run the remaining
					# with a QTimer that waits a tenth of a second before doing anything
					def grab():
						dlg.grabImage()
						self._on_end_grab(dlg)
						self.logEntry('show SaveSnapShotDialog')

					# Grab a default screenshot of the whole screen, or the Maya/Nuke window
					# First Hide parent gui, this dialog and Maya/Nuke windows (when applicable)
					self._on_start_grab(dlg)
					QtCore.QTimer.singleShot(100, lambda: grab())
				else:
					dlg.grabImage(step)
					dlg.show()
					dlg._gui.commit_message.setFocus()

			else:
				pixmap = QtGui.QPixmap(
				    qshot.environment.STORAGE + '/animando/placeholders/maya_default_thumbnail_16.9'
				)
				dlg._gui.screenGrabButton.setImage(pixmap)
				dlg.pixmap = ''
				dlg.show()
				self._on_end_grab(dlg)

	def _on_start_grab(self, dialog):
		if not self.SCREENGRAB:
			return
		self._log.debug('')
		dialog.hide()
		self.parent().hide()
		self.parent().setWindowOpacity(0)
		QtGui.QApplication.processEvents()

	def _on_end_grab(self, dialog):
		self._log.debug('')
		self.parent().show()
		self.parent().setWindowOpacity(100)
		dialog.show()
		dialog._gui.commit_message.setFocus()

	def validate(self, operation, filepath, variation, quiet=False):
		self._log.debug('%s, %s, %s' % (operation, filepath, variation))
		# make sure the file actually exists
		if not Path(filepath).exists():
			self.app.window.showError(
			    'File does not exist or is not accessible: %s' % filepath
			)
			return False

		# Find any matching WorkFile record first, just to make sure it
		# hasnt been registered
		workfile = qshot.api.resolve(
		    'ProjectFile', filepath, project=variation.project, errors='ignore'
		)

		if workfile and operation == 'register':
			if not quiet:
				self.app.window.showError(
				    'File has already been registered', report_exception=False
				)
			return False
		elif not workfile and operation == 'save_snapshot':
			if not quiet:
				self.app.window.showError(
				    'Found no matching database record for file.\n'
				    'This may be because it hasn\'t been registered.'
				)
			return FILE_NOT_REGISTERED
		return True


class RegisterCommand(_SnapShot_Register_base):
	_log = loggers.getLogger(__name__+'.RegisterCommand')
	_screengrabWindowTitle = 'Register File'

	def execute(self, filepath, variation, operation='',
	            show_thumbnail_dialog=True,
	            message='', create_snapshot=True):
		operation = operation or self._operation
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariant)

		self._log.info('RegisterCommand %s %s %s' % (operation, filepath, variation))
		self.operation = operation
		if not self.validate('register', filepath, variation):
			return False
		if 0:
			_SnapShot_Register_base.execute # nav helper
		return super(RegisterCommand, self).execute(
		    filepath, variation, operation,
		    show_thumbnail_dialog, message, create_snapshot
		    )

	def _do_it(self, message, thumbnail_path, create_snapshot=False):
		# self._log.debug('%s - %s' % (message, thumbnail_path))
		# todo: Make snapshot of initial register?

		self._log.debug('accept SaveSnapShotDialog')
		self.app.window.setBusyCursor()

		from qshot.lib.qpath import FILETYPES_IMAGE

		if (
		    not thumbnail_path
		    and os.path.splitext(self.filepath)[1][1:] in FILETYPES_IMAGE
		    ):
			thumbnail_path = self.filepath

		wf_record, pub_record = register_new_workfile(
		    filepath = self.filepath,
		    variation = self.variation,
		    operation = self.operation,
		    message = message,
		    screengrab_path = thumbnail_path,
		    create_snapshot = create_snapshot,
		)
		self.result = {'workfile_record': wf_record, 'publish_record': pub_record}
		self.app.window.setArrowCursor()
		self._manager.something_happened.emit(
		    self.operation, {'variation': self.variation, 'filepath': self.filepath}
		)
		self._log.debug('Finished RegisterCommand')


class SnapShotCommand(_SnapShot_Register_base):
	_log = loggers.getLogger(__name__ + '.SnapShotCommand')
	_screengrabWindowTitle = 'Save Snapshot'

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariant)

		self._log.info('%s - %s' % (filepath, variation))
		validate = self.validate('save_snapshot', filepath, variation, quiet=True)
		if validate == FILE_NOT_REGISTERED:
			if self.app.window._showWindowQuestion(
			    'File must be added to the database '
			    ' before snapshots can be saved.'
			    ' Do you want to do that now?'
			    ):
				register_new_workfile(
				    filepath, variation, c.REGISTER_EXISTING_FILE, '', ''
				)
			else:
				return False
		return super(SnapShotCommand, self).execute(filepath, variation)

	def _do_it(self, message, thumbnail_path, save_file=SNAPSHOT_SAVE_FIRST):
		self._log.debug('%s - %s' % (message, thumbnail_path))
		"""
		Save the file, copy it to the snapshot folder, zip it and delete the copy.
		Finally, call register() to add a db entry"""
		# todo: variation should be passed here, you know

		# Do a save of the file, then copy it to snapshot folder
		self.logEntry('accept SaveSnapShotDialog')
		# self.app.setBusyCursor() # QtCore.QTimer.singleShot(100, lambda: grab())
		self._manager.something_happened.emit(
		    'save_snapshot-START',
		    {'variation': self.variation, 'filepath': self.filepath},
		)
		QtGui.QApplication.processEvents()

		if save_file and c.MAYA:
			mel.eval('file -save')

		scene = self.filepath = Path(self.filepath)
		self.date = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
		self.snapshot_dir = Path(
		    scene.parent, 'snapshots', scene.stem + '__' + self.date
		)
		self.snapshot_file = self.snapshot_dir / scene.name
		self.snapshot_compressed = self.snapshot_dir + '.7z'

		scene.copy(self.snapshot_file)
		self.logEntry('copied file', filepath=self.snapshot_file)

		self._message = message
		self._thumbnail_path = thumbnail_path
		self._compress()

	def register(self, message, thumbnail_path):
		self._log.debug('%s - %s' % (message, thumbnail_path))

		pub_record = register_snapshot(
		    self.filepath, self.snapshot_file, self.variation, message, thumbnail_path
		)
		# do thumbnail here?
		self.result = {
			'publish_record': pub_record,
			'thumbnail': pub_record.thumbnail
		}
		return self.result

	def _compress(self, qt_thread=ZIP_SUBPROCESS):
		self._log.debug('')
		import os, time

		tm = time.time()
		zip_command = (
			r'"C:\Program Files\7-Zip\7z.exe" a -t7z {0}.7z {0}'.format(self.snapshot_dir)
		)
		# print zip_command
		self._time = time.time()

		def handleOutput(*x):
			print('handleOutput %s' % x)

		def handleError(*x):
			print('handleError %s' % x)

		if qt_thread:
			# QProcess object for external qapp
			self.process = QtCore.QProcess(self)
			self.process.readyRead.connect(handleOutput)
			self.process.readyReadStandardError.connect(handleError)
			self.process.finished.connect(self._onFinishSave)

			self.process.start(
			    r"C:\Program Files\7-Zip\7z.exe",
			    ['a', '-t7z', self.snapshot_dir + '.7z', self.snapshot_dir],
			)
		else:
			os.system(zip_command)
			self._onFinishSave()

	def _onFinishSave(self):
		self._manager.something_happened.emit('zip done', {})

		if self.snapshot_compressed.exists():
			self.snapshot_file.remove()
			try:
				self.snapshot_dir.rmdir()
			except:
				pass
		msg = 'Zipped file in %s seconds. Before: %s mb, after %s mb' % (
		    round(time.time() - self._time, 3),
		    round(self.filepath.size_kb() / 1024, 2),
		    round(self.snapshot_compressed.size_kb() / 1024, 2),
		)
		self._log.debug('compressed file: %s' % self.snapshot_file)
		self.logEntry(msg, filepath=self.snapshot_file)

		self.register(self._message, self._thumbnail_path)
		self.app.window.setArrowCursor()

		self._manager.something_happened.emit(
		    c.SAVE_SNAPSHOT,
		    {'variation': self.variation, 'filepath': self.snapshot_compressed},
		)
