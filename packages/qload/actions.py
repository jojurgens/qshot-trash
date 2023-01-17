from __future__ import division, print_function as _print_function
from qshot.qsix import basestring, reload
import six

import os, sys, time
import datetime as dt
import warnings
import weakref


import qshot
import qshot.core
import qshot.core.support
import qshot.icons2 as qicons
from qshot import Path
from qshot import loggers
from qshot.qt import QtCore, QtGui

from . import constants as c
from . import integrator
from . import lib
from . import publish_scratch
from constants import HOOKS
from .paths import AssetVariation
if 0:
    import qload

if c.MAYA:
	import maya.cmds as mc
	import maya.mel as mel

FILE_NOT_REGISTERED = 'FILE_NOT_REGISTERED'
SNAPSHOT_SAVE_FIRST = True
ZIP_SUBPROCESS = True

def _tooltip(command, text):
	if qshot.DEBUGMODE:
		return '<b>%s</b><br>%s <font color=grey># 83471</font>' % (command, text)
	return text


_ACTIONS = {

    HOOKS.launch_file:          {'label': 'Launch',
                                 'icon': qicons.qshot.maya_launch_20,
                                 'shortcut': 'Ctrl+L',
                                 'tooltip': _tooltip(HOOKS.launch_file,
                                                    "Open file in new Maya, using the"
													" studio environment setting for"
													" parent project")},

    HOOKS.create_file:          {'label': 'Create',
                                 'icon': qicons.qshot.maya_create,
                                 'shortcut': 'Ctrl+K',
                                 'tooltip': _tooltip(HOOKS.create_file,
                                               'Create file and add to database')},

    HOOKS.open_file:            {'label': 'Open',
                                'icon': qicons.qshot.maya3_open,
                                'shortcut': 'Ctrl+O',
                                'tooltip': _tooltip(HOOKS.open_file, 'Open file')},

    HOOKS.import_file:          {'label': 'Import',
                                 'icon': qicons.qshot.maya3_import,
                                 'shortcut': 'Ctrl+I',
                                 'tooltip': _tooltip(HOOKS.import_file, 'Import file')},

    HOOKS.reference_file:       {'label': 'Reference',
                                 'icon': qicons.qshot.maya3_reference,
                                 #'shortcut': 'Ctrl+Shift+R',
                                 'tooltip': _tooltip(HOOKS.reference_file, 'Create reference')},

    HOOKS.reference_workfile:   {'label': 'Reference WorkFile (ma)',
                                 'icon': qicons.qshot.maya3_reference,
                                 'tooltip': _tooltip(HOOKS.reference_workfile,
                                                     'Create reference to the master dev file.')},

    HOOKS.reference_default:    {'label': 'Reference',
                                 'icon': qicons.qshot.maya3_reference,
                                 'shortcut': 'Ctrl+R',
                                 'tooltip': _tooltip(HOOKS.reference_workfile,
                                                     'Create reference to default file (usually _rig.mb')},

    HOOKS.reference_pubfile:    {'label': 'Reference PubFile (mb)',
                                 'icon': qicons.qshot.maya3_reference,
                                 'tooltip': _tooltip(HOOKS.reference_pubfile,
                                                     'Create reference to the published mb file (if it exists)')},

    HOOKS.unload_reference:     {'label': 'Unload Reference',
                                 'icon': qicons.qshot.maya3_reference_unload,
                                 'tooltip': _tooltip(HOOKS.unload_reference, 'Unload Reference')},

    HOOKS.load_reference:       {'label': 'Load Reference',
                                 'icon': qicons.qshot.maya3_reference_unload,
                                 'tooltip': _tooltip(HOOKS.load_reference, 'Unload Reference')},

    HOOKS.remove_reference:     {'label': 'Remove Reference',
                                 'icon': qicons.qshot.maya3_reference_remove,
                                 'tooltip': _tooltip(HOOKS.remove_reference, 'Remove Reference')},

    HOOKS.register_existing_file: {'label': 'Register',
                                   #'menulabel':'Register in database',
                                   'icon': qicons.actions.database_add,
                                   'shortcut': '',
                                   'tooltip': _tooltip(HOOKS.register_existing_file,
                                                      'Add file to database')},

    HOOKS.save_snapshot:        {'label': 'Snapshot',
                                 #'menulabel':'Save Snapshot',
                                 'icon': qicons.actions.save_blue,
                                 'shortcut': 'Ctrl+S',
                                 'tooltip': _tooltip(HOOKS.save_snapshot,
                                                    'Save a snapshot of currently open file')},

    HOOKS.save_as:              {'label': 'Save As',
                                 #'menulabel':'Save Snapshot',
                                 'icon': qicons.actions.save_blue,
                                 'shortcut': 'Ctrl+S',
                                 'tooltip': _tooltip(HOOKS.save_as,
                                                    ('Save the currently open file as selected file.\n'
                                                     'If a file already exists in that location, it will be overwritten'))},

    HOOKS.publish:              {'label': 'Publish',
                                 'icon': qicons.qshot.qpublish16,
                                 'shortcut': 'Ctrl+P',
                                 'tooltip': _tooltip(HOOKS.publish,
                                                    'Publish currently open file')},
}



##    HOOKS.save_as: {'label': 'Save to',
##                           #'menulabel':'Save Current As',
##                           'icon': qicons.actions.save_as,
##                           'shortcut': 'Ctrl+Shift+S',
##                           'tooltip': _tooltip(HOOKS.save_as,
##                                              'Save current file as the default workfile for selected task')},
##		actions[HOOKS.import_file] = \
##		    qth.makeAction(self, 'Import',
##		                   lambda: emit(HOOKS.import_file),
##		                   maya_impr,
##		                   shortcut = 'Ctrl+I',
##		                   tooltip = _tooltip(HOOKS.create_file,
##		                                     'mport file'))



class CommandManager(QtCore.QObject):
	"""Not actually an action, but using Qt signals, so has to be QObject. This gonna be refactored"""
	_log = loggers.getLogger(__name__+'.Manager')
	something_happened = QtCore.Signal(str, dict)

	def __init__(self, widget, APPX):
		super(CommandManager, self).__init__(widget)
		self.appx = APPX
		self._integrator = integrator.SceneOperation()
		args = {'widget': widget,
		        'manager': self,
		        'APPX': self.appx,
		        'integrator': self._integrator}

		self._open_file          = OpenCommand(operation=HOOKS.open_file, **args)
		self._create_file        = CreateCommand(operation=HOOKS.create_file, **args)
		self._save_snapshot      = SnapShotCommand(operation=HOOKS.create_file, **args)
		self._save_as            = SaveAsCommand(operation=HOOKS.save_as, **args)
		self._register_file      = RegisterCommand(operation='', **args)
		self._launch_file        = LaunchFile(operation=HOOKS.launch_file, **args)
		self._import_file        = ImportCommand(operation=HOOKS.import_file, **args)
		self._reference_file     = ReferenceCommand(operation=HOOKS.reference_file, **args)
		self._reference_workfile = ReferenceCommand(operation=HOOKS.reference_workfile, **args)
		self._reference_pubfile  = ReferenceCommand(operation=HOOKS.reference_pubfile, **args)
		self._reference_default  = ReferenceCommand(operation=HOOKS.reference_default, **args)
		self._unload_reference   = ReferenceCommand(operation=HOOKS.unload_reference, **args)
		self._load_reference     = ReferenceCommand(operation=HOOKS.load_reference, **args)
		self._remove_reference   = RemoveReferenceCommand(operation=HOOKS.remove_reference, **args)

		self._commands = {
			HOOKS.open_file:          self._open_file,
			HOOKS.launch_file:        self._launch_file,
			HOOKS.create_file:        self._create_file,
			HOOKS.save_as:            self._save_as,
			HOOKS.save_snapshot:      self._save_snapshot,
		    HOOKS.import_file:        self._import_file,
		    HOOKS.reference_file:     self._reference_file,
		    HOOKS.reference_default:  self._reference_default,
		    HOOKS.reference_workfile: self._reference_workfile,
		    HOOKS.reference_pubfile:  self._reference_pubfile,
		    HOOKS.load_reference:     self._load_reference,
		    HOOKS.unload_reference:   self._unload_reference,
		    HOOKS.remove_reference:   self._remove_reference,
			HOOKS.register_default_file:  self._register_file,
			HOOKS.register_existing_file: self._register_file,
		}
		self._log.debug('inited %i commands' % len(self._commands))

		self._create_file.shit_created.connect(
			lambda *x: self.on_shit_created(*x))


	def __iter__(self):
		# keys = [k for k in self.rows if k not in ('_ROWNUM','_SOURCE_DATA')]:
		for row in self._commands:
			yield row

	def _execute_command(self,
	                     operation, # type: str
	                     filepath,  # type: Path
	                     variation # type: AssetVariation
	                     ):
		self._log.debug('_execute_command: %s, %s' % (operation, filepath))

		if operation.startswith('register'):
			result =  self.register_file(filepath, variation, operation)
			command = None
		else:
			filepath2 = Path(filepath or variation.path_dev)
			command = self._commands[operation]
			assert isinstance(filepath2, Path)
			assert isinstance(variation, AssetVariation)
			result = command.execute(filepath2, variation)

		# This is a bit clunky... After executing the command, we *may* want to
		# do additional stuff - such as registering something in the db.
		# Currently, all commands are executed in the main thread, but in the
		# future, some things may be handled by QThreads. So we need som kind'a
		# sensible callback system. Just hack it for now...
		if operation==HOOKS.save_as:
			sourcepath = 'PYTHON BOOBS'
			if c.MAYA:
				sourcepath = _sceneName()

			# Fixme: Should have a better, standardised way of telling if a file
			# has been registered
			workfile = qshot.api.resolve('ProjectFile', filepath,
			                             project=variation['project'],
			                             errors='ignore')
			if workfile:
				# TODO: offer saving snapshot at this point
				pass
			else:
				self.register_file(filepath, variation, HOOKS.register_existing_file,
			               show_thumbnail_dialog=True,
			               message='Save as of %s' % sourcepath)

		# todo: Command should have signal that is connected to
		# CommandManager.something_happened.emit; dont use result from execute method
		#if result is False:
		if result:
			if c.MOCK_MAYA and not c.MAYA and operation==HOOKS.open_file:
				# CURRENT_FILE is a hack used while debugging, to pretend that
				# selected file is loaded in Maya
				import __main__
				__main__.CURRENT_FILE = filepath
			self.something_happened.emit(operation, {'filepath': filepath,
			                                         'variation': variation,
			                                         'command': command})
		elif result is None:
			raise ValueError('%s execute method returned None' % self._commands[operation])

	def integrator_open_file(self, filepath, variation): # type: (Path, paths.AssetVariation) -> None
		OpenCommand.execute # navigation helper
		self._log.nag(filepath)
		self._execute_command(HOOKS.open_file, filepath, variation)

	def integrator_launch_file(self, filepath, variation=None):
		# his command has no variation, but we allow passing it, to make life easier
		LaunchFile.execute # navigation helper
		self._log.nag(filepath)
		self._execute_command(HOOKS.launch_file, filepath, variation)

	def integrator_create_file(self, filepath, variation):
		# If trying to open a file that does not exist...
		# OpenCommand.execute() > self._manager.integrator_create_file(path, variation)
		CreateCommand.execute # navigation helper
		self._log.nag(filepath)
		created_scene = self._execute_command(HOOKS.create_file,
		                                      filepath, variation)
		if created_scene:
			self.register_file(filepath, variation, HOOKS.register_default_file)

	def on_shit_created(self, filepath, variation):
		"""
		A bit confusing maybe:

		* `CreateCommand` emits `shit_created`, after that class has created a file
		* `CommandManager` picks this up and
		  - emits `something_happened` - for updating gui etc
		  - calls CommandManager.register_file(), which executes `register_default_file` command
		"""
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		self._log.debug(filepath)
		self.something_happened.emit('create_default_file',
		                             {'filepath': filepath,
		                              'variation': variation})
		self.register_file(filepath, variation, HOOKS.register_default_file)


	def register_file(self,
					  filepath,
					  variation, # type:
					  operation=HOOKS.register_default_file,
	                  show_thumbnail_dialog=True,
					  message='',
					  create_snapshot=False):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		self._log.debug(filepath)
		filepath = filepath or variation.dev_path
		command = self._commands[operation]

		# Most of the methods that are called during register. This is just so we can use Go To in IDE
		RegisterCommand.execute
		_SnapShot_Register_base.execute
		_SnapShot_Register_base.validate
		RegisterCommand._do_it
		publish_scratch.register_new_workfile
		qshot.api.publish.register_workfile
		import qload.application
		qload.application.QloadApp._something_happened

		return command.execute(filepath, variation,
							   operation,
							   show_thumbnail_dialog,
							   message, create_snapshot)

	# --------------------------------------------------------------------------
	# Just testing the following to see how it looks - not in use yet.
	# Same code exists on App, AppCommands, CommandManager

	def _execute_integrator_command(self, operation, filepath=''):
		args =  {'filepath': filepath or self.app.context.filepath,
		         'context': self.app.context}
		return

class Command(QtCore.QObject):
	"""Not actually an action, but uses Qt signals, so it has to be a
	QObject instance. This gonna be refactored"""
	_log = loggers.getLogger(__name__+'.Command')

	def __init__(self, widget, manager, APPX, integrator, operation='', **kwargs):
		if kwargs:
			kwargs

		##self._log.debug(str(self))
		if not widget:
			raise Exception('no parent')
		super(Command, self).__init__(widget)

		# Domt register to App - this is recreated on App restart
		self.appx = APPX
		isinstance(self.appx, qshot.core.Application)
		self._integrator = integrator
		self._manager = manager
		self._options = kwargs
		self._operation = operation
		self._name = self.__class__.__name__
		self.DICT = self.__dict__

		self._log.nag(self._name)

	def raise_exception(self, err):
		self._log.error(repr(err))
		six.reraise(*sys.exc_info())

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)
		self._log.info('%s - %s' % (filepath, variation))
		self.result = self._integrator.execute(self._operation, filepath,
		                                       variation, self._options)
		return self.result


class OpenCommand(Command):
	_log = loggers.getLogger(__name__+'.OpenCommand')

	def execute(self, filepath, variation=None, errors='interactive', **swallow):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		filepath = Path(filepath or variation['dev_path'])
		self._log.info('open %s' % filepath)
		if filepath.exists():
			self._integrator.execute(self._operation, filepath, variation)
			return True
		else:
			if self.parent():
				reply = self._offer_to_create_file(filepath, variation)
				if reply:
					# just make Manager create the file, ho hey
					self._manager.integrator_create_file(filepath, variation)

					# okay, now open it
					self._integrator.execute(self._operation, filepath, variation)
				else:
					return False
			else:
				raise integrator.IntegratorFileMissingError(filepath)
		return True

	def _offer_to_create_file(self, filepath):
		reply = QtGui.QMessageBox.question(self.parent(),
				                           'File Missing',
				                           ("File does not exist:\n'%s'"
				                            "\nDo you want to create it now?") % filepath.replace('\\','/'),
				                           QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                           QtGui.QMessageBox.Yes)
		return reply==QtGui.QMessageBox.Yes

	def on_shit_created(self, filepath, variation, command):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		# bump the signal upstairs
		self._log.debug('%s %s %s' % (filepath, variation, command))
		super(OpenCommand, self).on_shit_created(filepath, variation, command)
		self.execute(filepath, variation, 'strict')



class CreateCommand(Command):
	_log = loggers.getLogger(__name__+'.CreateCommand')
	shit_created = QtCore.Signal(str, object) # filepath, variation

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		# If trying to open a file that does not exist...
		# OpenCommand.execute() > self._manager.integrator_create_file(filepath, variation)
		self._log.info('%s - %s' % (filepath, variation))
		filepath = Path(filepath)
		if filepath.exists():
			self.appx.gui.show_info('File already exists: %s' % filepath)
			return False

		self.result = self._integrator.execute(self._operation, filepath, variation)

		if self.result is not False:
			"""
			A bit confusing maybe:

			* `CreateCommand` emits `shit_created`, after that class has created a file
			* `CommandManager` picks this up and
			  - emits `something_happened` - for updating gui etc
			  - calls CommandManager.register_file(), which executes `register_default_file` command
			"""
			self.shit_created.emit(filepath, variation)
		return self.result


class _SnapShot_Register_base(Command):
	_log = loggers.getLogger(__name__+'._SnapShot_Register_base')
	_screengrabWindowTitle = ''

	def logEntry(self, operation, **args):
		args['operation'] = operation
		self._manager.something_happened.emit('log', args)


	def execute(self, filepath, variation, operation='',
	            show_thumbnail_dialog=True, message='', create_snapshot=True):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		self._log.debug('_SnapShot_Register_base - op=%s %s %s' % (operation, filepath, variation))
		assert show_thumbnail_dialog is None or isinstance(show_thumbnail_dialog, bool)
		assert message is None or isinstance(message, basestring)
		self.filepath = filepath
		self.variation = variation # yes, it's used

		if operation == HOOKS.register_default_file:
			# fixme: message is set elsewhere when doing Save As, but have to set it here for this. Fix later
			return self._do_it(message or 'Register existing file', '')

		elif c.MAYA and Path(_sceneName())._path_equal(filepath) and show_thumbnail_dialog:
			self._log.debug('Show save prompt')
			import qshot.programs.maya_scene as scene
			scene.savePrompt(ignoreEmptyScene=True) # FixMe: Do we really wanna save?

			if not message and operation==HOOKS.register_existing_file:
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
			if not REUSE_SCREENGRAB_DLG \
			   and self.appx.registry.things['screenGrabDialog']:
				# just delet each sucker for now
				dlg = self.appx.registry.things['screenGrabDialog'][0]
				self.appx.__dict__.setdefault('_deleted', [])
				self.appx._deleted.append(dlg)
				dlg.deleteLater()
				self.appx.registry.things['screenGrabDialog'] = []

			if not self.appx.registry.things['screenGrabDialog']:
				import qsnap.snapshot_widget as snapshot_widget
				dlg = snapshot_widget.SaveSnapShotDialog(self.parent(),
					                                     restrict_16_9=True,
					                                     hideParent=True,
					                                     windowTitle=self._screengrabWindowTitle,
					                                     message=message)
				dlg._gui.screenGrabButton.startGrab.connect(lambda: self._on_start_grab(dlg))
				dlg._gui.screenGrabButton.endGrab.connect(lambda: self._on_end_grab(dlg))
				#dlg._gui.screenGrabButton.after_grab = self._on_end_grab
				dlg.ok.connect(lambda *x: self._do_it(*x))
				self.appx.registry.things['screenGrabDialog'].append(weakref.proxy(dlg))
			else:
				dlg = self.appx.registry.things['screenGrabDialog'][-1]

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
				pixmap = QtGui.QPixmap(qshot.STORAGE + '/animando/placeholders/maya_default_thumbnail_16.9')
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
			self.app.window.showError('File does not exist or is not accessible')
			return False

		# Find any matching WorkFile record first, just to make sure it
		# hasnt been registered
		workfile = qshot.api.resolve('ProjectFile', filepath,
		                             project = variation.project,
		                             errors ='ignore')

		if workfile and operation=='register':
			if not quiet:
				self.app.window.showError('File has already been registered')
			return False
		elif not workfile and operation=='save_snapshot':
			if not quiet:
				self.app.window.showError('Found no matching database record for file.\n'
				                        'This may be because it hasn\'t been registered.')
			return FILE_NOT_REGISTERED
		return True


class RegisterCommand(_SnapShot_Register_base):
	_log = loggers.getLogger(__name__+'.RegisterCommand')
	_screengrabWindowTitle = 'Register File'

	def execute(self, filepath, variation, operation,
	            show_thumbnail_dialog=True,
	            message='', create_snapshot=True):

		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		self._log.info('RegisterCommand %s %s %s' % (operation, filepath, variation))
		self.operation = operation
		if not self.validate('register', filepath, variation):
			return False
		return _SnapShot_Register_base.execute(self, filepath, variation, operation,
		                                       show_thumbnail_dialog, message, create_snapshot) # super

	def _do_it(self, message, thumbnail_path, create_snapshot=False):
		#self._log.debug('%s - %s' % (message, thumbnail_path))
		# todo: Make snapshot of initial register?

		self._log.debug('accept SaveSnapShotDialog')
		self.app.window.setBusyCursor()

		from qshot.lib.qpath import FILETYPES_IMAGE
		if not thumbnail_path and os.path.splitext(self.filepath)[1][1:] in FILETYPES_IMAGE:
			thumbnail_path = self.filepath

		wf_record, pub_record = \
			publish_scratch.register_new_workfile(self.filepath,
		                                          self.variation,
		                                          self.operation,
		                                          message = message,
												  screengrab_path = thumbnail_path,
												  create_snapshot = create_snapshot)
		self.result = {
			'workfile_record': wf_record,
			'publish_record': pub_record
		}
		self.app.window.setArrowCursor()
		self._manager.something_happened.emit(self.operation,
		                                      {'variation': self.variation,
		                                       'filepath': self.filepath})
		self._log.debug('Finished RegisterCommand')


class SnapShotCommand(_SnapShot_Register_base):
	_log = loggers.getLogger(__name__+'.SnapShotCommand')
	_screengrabWindowTitle = 'Save Snapshot'

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		self._log.info('%s - %s' % (filepath, variation))
		validate = self.validate('save_snapshot', filepath, variation, quiet=True)
		if validate == FILE_NOT_REGISTERED:
			reply = self.app.window.showQuestion2('File must be added to the database '
			                                      ' before snapshots can be saved.'
			                                      ' Do you want to do that now?')
			if reply == QtGui.QMessageBox.Yes:
				reload(publish_scratch)
				publish_scratch.register_new_workfile(filepath, variation,
				                                      HOOKS.register_existing_file,
				                                      '', '')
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
		#self.app.setBusyCursor() # QtCore.QTimer.singleShot(100, lambda: grab())
		self._manager.something_happened.emit('integrator_save_snapshot-START',
	                                          {'variation': self.variation,
		                                       'filepath': self.filepath})
		QtGui.QApplication.processEvents()

		if save_file and c.MAYA:
			mel.eval('file -save')

		scene = self.filepath = Path(self.filepath)
		self.date = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
		self.snapshot_dir = Path(scene.parent, 'snapshots',
				                 scene.stem + '__' + self.date)
		self.snapshot_file = self.snapshot_dir / scene.name
		self.snapshot_compressed =  self.snapshot_dir + '.7z'

		scene.copy(self.snapshot_file)
		self.logEntry('copied file', filepath=self.snapshot_file)

		self._message = message
		self._thumbnail_path = thumbnail_path
		self._compress()

	def register(self, message, thumbnail_path):
		self._log.debug('%s - %s' % (message, thumbnail_path))

		pub_record = \
			publish_scratch.register_snapshot(self.filepath,
		                                      self.snapshot_file,
		                                      self.variation,
		                                      message, thumbnail_path)
		# do thumbnail here?
		self.result = {
			'publish_record': pub_record,
			'thumbnail': pub_record.thumbnail}
		return self.result

	def _compress(self, qt_thread=ZIP_SUBPROCESS):
		self._log.debug('')
		import os, time
		tm = time.time()
		zip_command = r'"C:\Program Files\7-Zip\7z.exe" a -t7z {0}.7z {0}'.format(self.snapshot_dir)
		#print zip_command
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

			self.process.start(r"C:\Program Files\7-Zip\7z.exe",
			                  ['a',
			                   '-t7z',
			                   self.snapshot_dir+'.7z',
			                   self.snapshot_dir])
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
		msg = ('Zipped file in %s seconds. Before: %s mb, after %s mb' \
               % (round(time.time()-self._time, 3),
		          round(self.filepath.size_kb()/1024, 2),
                  round(self.snapshot_compressed.size_kb()/1024, 2)))
		self._log.debug('compressed file: %s' % self.snapshot_file)
		self.logEntry(msg, filepath=self.snapshot_file)

		self.register(self._message, self._thumbnail_path)
		self.app.window.setArrowCursor()

		self._manager.something_happened.emit(HOOKS.save_snapshot,
	                                          {'variation': self.variation,
	                                           'filepath': self.snapshot_compressed})


class SaveAsCommand(Command):
	_log = loggers.getLogger(__name__+'.SaveAsCommand')

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		filepath = Path(filepath)
		try:
			currentfile = _sceneName().name
			message = ("Do you want to save the currently open file (%s) as '%s'?"
			           % (currentfile, filepath.name))
		except:
			message = ("Do you want to save the currently open file as '%s'?" % filepath.name)

		if filepath.exists():
			message += '\nThe file that currently exists in this location will be overwritten.'
		else:
			message += '\nNo file currently exists in this location.'

		if self.app.window.showQuestion2(message, "Save As"):
			self._integrator.execute(self._operation, filepath, variation)
			return True
		else:
			raise qshot.exc.HandledError('User cancelled SaveAsCommand')



class ImportCommand(Command):
	_log = loggers.getLogger(__name__+'.ImportCommand')

class ReferenceCommand(Command):
	_log = loggers.getLogger(__name__+'.ReferenceCommand')


class RemoveReferenceCommand(Command):
	_log = loggers.getLogger(__name__+'.ReferenceCommand')

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		self._log.info('%s - %s' % (filepath, variation))
		if self.app.window.showQuestion2(
			('Are you sure you want to remove the reference to %s. '
			 'This can not be undone') % Path(filepath).name):
			self.result = self._integrator.execute(self._operation,
				                                   filepath, variation, self._options)
			return self.result
		return False


class LaunchFile(Command):
	_log = loggers.getLogger(__name__+'.LaunchFile')

	def execute(self, filepath, variation):
		assert isinstance(filepath, (Path, basestring))
		assert isinstance(variation, AssetVariation)

		self._log.info('%s - %s' % (filepath, qshot._entity_hash(variation['entity'])))
		command = 'start qstart maya %s' % variation.project['code']
		print(command)
		os.system(command)
		return True


def enabled_actions(projectfile, context):
	if not projectfile:
		return []
	enabled = ['open_parent', 'add_favorite']
	current_selected   = lib.is_loaded_in_hostapp(projectfile, caller='enabled_actions')
	current_referenced = lib.is_referenced_in_hostapp(projectfile, caller='gui_display')

	if not projectfile['id'] and projectfile['dev']['exists']:
		if not c.MAYA or current_selected: # maybe enable on all files that exist?
			enabled.extend('register')

	if projectfile['dev']['exists']:
		enabled.extend([HOOKS.launch_file,
		                HOOKS.create_thumbnail])
		if current_selected:
			# Current file is selected in gui
			enabled.extend([HOOKS.publish,
			                HOOKS.open_file,
			                HOOKS.save_snapshot,])
		else:
			if c.MAYA or c.MOCK_MAYA:
				if projectfile['dev']['exists']:
					enabled.extend([HOOKS.reference_workfile,
				                    HOOKS.open_file,
				                    HOOKS.save_as])
				if projectfile['pub']['exists']:
					enabled.extend([HOOKS.reference_pubfile,
					                HOOKS.import_file])

	elif projectfile['pub']['exists']:
		enabled.append(HOOKS.create_thumbnail)
		if c.MAYA or c.MOCK_MAYA:
			enabled.extend([HOOKS.import_file,
			                HOOKS.reference_file,
			                'integrator_reference_default-FUCKNO',
			                HOOKS.reference_pubfile,
			                HOOKS.open_file,
			                HOOKS.save_as])

	if not projectfile['dev']['exists']:
		enabled.append(HOOKS.create_file)

	if current_referenced:
		# Current file is referenced
		enabled.extend(['integrator_unreference_file',
						HOOKS.remove_reference])

	#if projectfile['dev']['exists'] or projectfile['pub']['exists']

	if  c.MOCK_MAYA or (c.MAYA and _sceneName() != context.filepath):
		enabled.append(HOOKS.save_as)

	# FixMe: This fails if right click happens before context has been set
	##default_paths = paths.get_default_paths([context.entity])
	##rigfile = [x for x in default_paths if x['step'] == 'rig']
	##if rigfile and rigfile!=projectfile and rigfile[0]['pub']['exists']:
	##	enabled.append('integrator_reference_default-FUCKNO')

	return enabled


def _set_actions_enable(self, sourceData, enable=None):
	if not enable:
		enable = enabled_actions(sourceData, self.context)
	for k, ac in self._toolBar._actions.items():
		if k==HOOKS.save_snapshot\
		   and hasattr(self, 'SAVING_SNAPSHOT_DONT_ENABLE_BUTTON'):
			ac.setEnabled(False)
		elif k in enable:
			ac.setEnabled(True)
		else:
			ac.setEnabled(False)

def _sceneName():
	return Path(mc.file(q=True, sceneName=True))

if __name__=='__main__':
	from qshot.qt.darkscheme import applyScheme
	qapp = QtGui.QApplication([])
	dlg = SaveSnapShotDialog(None, restrict_16_9=True)
	applyScheme(dlg)
	def onCapture(image):
		print(image)
	dlg._gui.screenGrabButton.grabbedImage.connect(onCapture)
	dlg.grabImage()
	#dlg.capture()
	print(dlg.show())
	qapp.exec_()
