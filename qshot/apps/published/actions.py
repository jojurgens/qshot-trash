from __future__ import division
import os, sys, time
import fnmatch
import weakref
import datetime as dt
import warnings

import qshot
from qshot import Path
import qshot.core
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import integrator
import lib
import qshot.loggers as _loggers
import publish_scratch
##__crashprint = qshot.crashprint

##def refresh():
##	reload(integrator)
##	#reload(lib)
##	reload(publish_scratch)


_LOGNAME = _loggers.get_logname(__file__)
MAYA = 'maya' in sys.executable
if MAYA:
	import pymel.all as p

FILE_NOT_REGISTERED = 'FILE_NOT_REGISTERED'
SNAPSHOT_SAVE_FIRST = True
ZIP_SUBPROCESS = True

if MAYA:
	import pymel.all as p

def _tooltip(command, text):
	if 'qshot-dev' in __file__:
		return '<b>%s</b><br>%s' % (command, text)
	return text


_ACTIONS = {

    'integrator_launch_file': {'label': 'Launch',
                               'icon': qicons.qshot.maya_launch_20,
                               'shortcut': 'Ctrl+L',
                               'tooltip': _tooltip('integrator_launch_file',
                                                  "Open file in new Maya. On Elias, the correct"
                                                  " bat startup' file will be used. On all other"
                                                  " projects, vanilla Maya 2016 is used")},

    'integrator_create_file': {'label': 'Create',
                               'icon': qicons.qshot.maya_create,
                               'shortcut': 'Ctrl+K',
                               'tooltip': _tooltip('integrator_create_file',
                                                  'Create file and add to database')},

    'integrator_open_file': {'label': 'Open',
                             'icon': qicons.qshot.maya3_open,
                             'shortcut': 'Ctrl+O',
                             'tooltip': _tooltip('integrator_open_file',
                                                'Open file')},

    'integrator_import_file': {'label': 'Import',
                               'icon': qicons.qshot.maya3_import,
                               'shortcut': 'Ctrl+I',
                               'tooltip': _tooltip('integrator_import_file',
                                                  'Import file')},

    'integrator_reference_file': {'label': 'Reference',
                                  'icon': qicons.qshot.maya3_reference,
                                  #'shortcut': 'Ctrl+Shift+R',
                                  'tooltip': _tooltip('integrator_reference_file',
                                                      'Create reference')},

    'integrator_reference_workfile': {'label': 'Reference WorkFile (ma)',
                                      'icon': qicons.qshot.maya3_reference,
                                      'tooltip': _tooltip('integrator_reference_workfile',
                                                          'Create reference to the master dev file.')},

    'integrator_reference_default': {'label': 'Reference',
                                      'icon': qicons.qshot.maya3_reference,
                                      'shortcut': 'Ctrl+R',
                                      'tooltip': _tooltip('integrator_reference_workfile',
                                                          'Create reference to default file (usually _rig.mb')},

    'integrator_reference_pubfile': {'label': 'Reference PubFile (mb)',
                                     'icon': qicons.qshot.maya3_reference,
                                     'tooltip': _tooltip('integrator_reference_pubfile',
                                                         'Create reference to the published mb file (if it exists)')},

    'integrator_unload_reference': {'label': 'Unload Reference',
                                     'icon': qicons.qshot.maya3_reference_unload,
                                     'tooltip': _tooltip('integrator_unload_reference',
                                                         'Unload Reference')},

    'integrator_load_reference': {'label': 'Load Reference',
                                  'icon': qicons.qshot.maya3_reference_unload,
                                  'tooltip': _tooltip('integrator_load_reference',
                                                      'Unload Reference')},

    'integrator_remove_reference': {'label': 'Remove Reference',
                                     'icon': qicons.qshot.maya3_reference_remove,
                                     'tooltip': _tooltip('integrator_remove_reference',
                                                         'Remove Reference')},

    'register_existing_file': {'label': 'Register',
                               #'menulabel':'Register in database',
                               'icon': qicons.actions.database_add,
                               'shortcut': '',
                               'tooltip': _tooltip('register_existing_file',
                                                  'Add file to database')},

    'integrator_save_snapshot': {'label': 'Snapshot',
                                 #'menulabel':'Save Snapshot',
                                 'icon': qicons.actions.save_blue,
                                 'shortcut': 'Ctrl+S',
                                 'tooltip': _tooltip('integrator_save_snapshot',
                                                    'Save a snapshot of currently open file')},

    'integrator_save_as': {'label': 'Save As',
                           #'menulabel':'Save Snapshot',
                           'icon': qicons.actions.save_blue,
                           'shortcut': 'Ctrl+S',
                           'tooltip': _tooltip('integrator_save_as',
                                              ('Save the currently open file as selected file.\n'
                                               'If a file already exists in that location, it will be overwritten'))},

    'integrator_publish': {'label': 'Publish',
                           'icon': qicons.qshot.qpublish16,
                           'shortcut': 'Ctrl+P',
                           'tooltip': _tooltip('integrator_publish',
                                              'Publish currently open file')},

##    'integrator_save_as': {'label': 'Save to',
##                           #'menulabel':'Save Current As',
##                           'icon': qicons.actions.save_as,
##                           'shortcut': 'Ctrl+Shift+S',
##                           'tooltip': _tooltip('integrator_save_as',
##                                              'Save current file as the default workfile for selected task')},
}


##		actions['integrator_import_file'] = \
##		    qth.makeAction(self, 'Import',
##		                   lambda: emit('integrator_import_file'),
##		                   maya_impr,
##		                   shortcut = 'Ctrl+I',
##		                   tooltip = _tooltip('integrator_create_file',
##		                                     'mport file'))



class CommandManager(QtCore.QObject):
	"""Not actually an action, but using Qt signals, so has to be QObject. This gonna be refactored"""
	__log = _loggers.register_logger(_LOGNAME+'.Manager')
	something_happened = QtCore.Signal(str, dict)

	def __init__(self, widget, APPX):
		super(CommandManager, self).__init__(widget)
		self.appx = APPX
		self._integrator = integrator.SceneOperation()
		args = {'widget': widget,
		        'manager': self,
		        'APPX': self.appx,
		        'integrator': self._integrator}

		self._open_file          = OpenCommand(operation='integrator_open_file', **args)
		self._create_file        = CreateCommand(operation='integrator_create_file', **args)
		self._save_snapshot      = SnapShotCommand(operation='integrator_create_file', **args)
		self._save_as            = SaveAsCommand(operation='integrator_save_as', **args)
		self._register_file      = RegisterCommand(operation='', **args)
		self._launch_file        = LaunchFile(operation='integrator_launch_file', **args)
		self._import_file        = ImportCommand(operation='integrator_import_file', **args)
		self._reference_file     = ReferenceCommand(operation='integrator_reference_file', **args)
		self._reference_workfile = ReferenceCommand(operation='integrator_reference_workfile', **args)
		self._reference_pubfile  = ReferenceCommand(operation='integrator_reference_pubfile', **args)
		self._reference_default  = ReferenceCommand(operation='integrator_reference_default', **args)
		self._unload_reference   = ReferenceCommand(operation='integrator_unload_reference', **args)
		self._load_reference     = ReferenceCommand(operation='integrator_load_reference', **args)
		self._remove_reference   = RemoveReferenceCommand(operation='integrator_remove_reference', **args)

		self._commands = {
			'integrator_open_file':          self._open_file,
			'integrator_launch_file':        self._launch_file,
			'integrator_create_file':        self._create_file,
			'integrator_save_as':            self._save_as,
			'integrator_save_snapshot':      self._save_snapshot,
			'register_default_file':         self._register_file,
			'register_existing_file':        self._register_file,
		    'integrator_import_file':        self._import_file,
		    'integrator_reference_file':     self._reference_file,
		    'integrator_reference_default':  self._reference_default,
		    'integrator_reference_workfile': self._reference_workfile,
		    'integrator_reference_pubfile':  self._reference_pubfile,
		    'integrator_load_reference':     self._load_reference,
		    'integrator_unload_reference':   self._unload_reference,
		    'integrator_remove_reference':   self._remove_reference,
		}

		self._create_file.shit_created.connect(
			lambda *x: self.on_shit_created(*x))

	def __iter__(self):
		# keys = [k for k in self.rows if k not in ('_ROWNUM','_SOURCE_DATA')]:
		for row in self._commands:
			yield row

	def _execute_command(self, operation, filepath, context):
		import qshot.lib.helpers as h
		print 'EXECUTE', h.address(self), operation

		if operation.startswith('register'):
			result =  self.register_file(filepath, context, operation)
			command = None
		else:
			filepath = filepath or context.filepath
			command = self._commands[operation]
			result = command.execute(filepath, context)

		# This is a bit clunky... After executing the command, we *may* want to
		# do additional stuff - such as registering something in the db.
		# Currently, all commands are executed in the main thread, but in the
		# future, some things may be handled by QThreads. So we need som kind'a
		# sensible callback system. Just hack it for now...
		if operation=='integrator_save_as':
			sourcepath = 'PYTHON BOOBS'
			if MAYA:
				sourcepath = p.sceneName()

			# Fixme: Should have a better, standardised way of telling if a file
			# has been registered
			workfile = qshot.api.resolve('ProjectFile', filepath,
	                         project=context.project,
	                         errors='ignore')
			if workfile:
				# Should maybe offer saving snapshot at this point
				pass
			else:
				self.register_file(filepath, context, 'register_existing_file',
			               show_thumbnail_dialog=True,
			               message='Save as of %s' % sourcepath)

		# todo: Command should have signal that is connected to
		# CommandManager.something_happened.emit; dont use result from execute method
		#if result is False:
		joju_hack = (qshot.USERNAME in ('jo','joju')\
		             and operation=='integrator_open_file')
		if result:
			if joju_hack:
				# CURRENT_FILE is a hack used while debugging, to pretend that
				# selected file is loaded in Maya
				import __main__
				__main__.CURRENT_FILE = filepath
			self.something_happened.emit(operation, {'filepath':filepath,
			                                         'context':context,
			                                         'command': command})

			return
		elif result is False:
			return
##			self.something_happened.emit(operation, {'filepath':filepath,
##						                             'context':context,
##						                             'command': command})
		else:
			raise ValueError('%s excute method returned None' % self._commands[operation])


	def integrator_open_file(self, filepath, context):
		self._execute_command('integrator_open_file', filepath, context)


	def integrator_launch_file(self, filepath, context=None):
		# this command has no context, but we allow passing it, to make life easier
		if context:
			warnings.warn('The `integrator_launch_file` command has no context')
		self._execute_command('integrator_launch_file', filepath, None)


	def integrator_create_file(self, filepath, context):
		# If trying to open a file that does not exist...
		# OpenCommand.execute() > self._manager.integrator_create_file(path, context)
		created_scene = self._execute_command('integrator_create_file',
		                                      filepath, context)
		if created_scene:
			self.register_file(filepath, context, 'register_default_file')


	def on_shit_created(self, filepath, context):
		# Called when CreateCommand.shit_created is emitted, after that class has created a file

		# `something_happened` refreshes the gui
		self.something_happened.emit('create_default_file',
		                             {'filepath':filepath,
		                              'context':context})
		self.register_file(filepath, context, 'register_default_file')


	def register_file(self, filepath, context, operation='register_default_file',
	                  show_thumbnail_dialog=True, message=''):
		filepath = filepath or context.filepath
		command = self._commands[operation]
		return command.execute(filepath, context, operation, show_thumbnail_dialog, message)

	# --------------------------------------------------------------------------
	# Just testing the following to see how it looks - not in use yet.
	# Same code exists on App, AppCommands, CommandManager

	def _execute_integrator_command(self, operation, filepath=''):
		args =  {'filepath': filepath or self.app.context.filepath,
		         'context': self.app.context}
		return #self._commands._execute_command(operation, filepath, self.context)

	#def launch_file(self, *args, **kwargs):
	#	raise NotImplementedError('launch_file')

	def open_file(self, *args, **kwargs):
		raise NotImplementedError('open_file')

	def reference_file(self, *args, **kwargs):
		raise NotImplementedError('reference_file')

	def reference_workfile(self, *args, **kwargs):
		raise NotImplementedError('reference_workfile')

	def reference_default(self, *args, **kwargs):
		raise NotImplementedError('reference_default')

	def reference_pubfile(self, *args, **kwargs):
		raise NotImplementedError('reference_pubfile')

	def unload_reference(self, *args, **kwargs):
		raise NotImplementedError('unload_reference')

	def load_reference(self, *args, **kwargs):
		raise NotImplementedError('load_reference')

	def remove_reference(self, *args, **kwargs):
		raise NotImplementedError('remove_reference')

	def register_existing_file(self, *args, **kwargs):
		raise NotImplementedError('register_existing_file')

	def save_snapshot(self, *args, **kwargs):
		raise NotImplementedError('save_snapshot')

	def publish(self, *args, **kwargs):
		raise NotImplementedError('publish')




class Command(QtCore.QObject):
	"""Not actually an action, but uses Qt signals, so it has to be a
	QObject instance. This gonna be refactored"""
	__log = _loggers.register_logger(_LOGNAME+'.Command')

	def __init__(self, widget, manager, APPX, integrator, operation='', **kwargs):
		self.__log.debug('')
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

		self.__log.debug(self._name)

	def raise_exception(self, err):
		self.__log.error(repr(err))
		raise type(err), err, sys.exc_info()[2]

	def execute(self, filepath, context):
		self.__log.info('%s - %s' % (filepath, context))
		self.result = self._integrator.execute(self._operation, filepath,
		                                       context, self._options)
		return self.result



class OpenCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.OpenCommand')

	def execute(self, path, context, errors='interactive'):
		self.__log.info('%s %s' % (path, context))
		if Path(path).exists():
			self._integrator.execute(self._operation, path, context)
			return True
		else:
			if self.parent():
				reply = self._offer_to_create_file(path, context)
				if reply:
					# just make Manager create the file, ho hey
					self._manager.integrator_create_file(path, context)

					# okay, now open it
					self._integrator.execute(self._operation, path, context)
				else:
					return False
			else:
				raise integrator.IntegratorFileMissingError(path)
		return True
##		try:
##			self._integrator.execute('integrator_open_file', path, context)
##		except integrator.IntegratorFileMissingError as err:
##			self.__log.info("ERROR: self._integrator.execute('integrator_open_file', path, context)")
##			if self.parent()\
##			   and errors=='interactive'\
##			   and  (integrator._check_error_message(str(err), 'file_and_folder_missing')\
##					 or integrator._check_error_message(str(err), 'file_missing')):
##				# show QMessageBox offering to create the file
##				reply = self._offer_to_create_file(path, context)
##				if reply:
##					# just make Manager create the file, ho hey
##					self._manager.integrator_create_file(path, context)
##
##					# okay, now open it
##					self._integrator.execute('integrator_open_file', path, context)
##				else:
##					return False
##			else:
##				# Not in gui mode; just raise the original exception
##				self.raise_exception(err)
##		return True


	def _offer_to_create_file(self, path, context):
		self.__log.debug('%s %s' % (path, context))
		reply = QtGui.QMessageBox.question(self.parent(),
				                           'File Missing',
				                           ("File does not exist:\n'%s'"
				                            "\nDo you want to create it now?") % path.replace('\\','/'),
				                           QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                           QtGui.QMessageBox.Yes)
		return reply==QtGui.QMessageBox.Yes


	def on_shit_created(self, filepath, context, command):
		# bump the signal upstairs
		self.__log.debug('%s %s %s' % (path, context, command))
		super(OpenCommand, self).on_shit_created(filepath, context, command)
		self.execute(path, context, 'strict')


class CreateCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.CreateCommand')
	shit_created = QtCore.Signal(str, object) # filepath, context

	def execute(self, filepath, context):
		# If trying to open a file that does not exist...
		# OpenCommand.execute() > self._manager.integrator_create_file(path, context)
		self.__log.info('%s - %s' % (filepath, context))
		filepath = Path(filepath)
		if filepath.exists():
			self.appx.gui.show_info('File already exists: %s' % filepath)
			return False
		self.result = self._integrator.execute(self._operation, filepath, context)
		self.shit_created.emit(filepath, context)
		return self.result


class _SnapShot_Register_base(Command):
	__log = _loggers.register_logger(_LOGNAME+'._SnapShot_Register_base')
	_screengrabWindowTitle = ''
##	def __init__(self, *args, **kwargs):
##		super(_SnapShot_Register_base, self).__init__(*args, **kwargs)
##		self.appx


	def logEntry(self, operation, **args):
		args['operation'] = operation
		self._manager.something_happened.emit('log', args)


	def execute(self, filepath, context, operation='',
	            show_thumbnail_dialog=True, message=''):
		self.__log.info('op=%s %s %s' % (operation, filepath, context))
		assert show_thumbnail_dialog is None or isinstance(show_thumbnail_dialog, bool)
		assert message is None or isinstance(message, basestring)
		self.filepath = filepath
		self.context = context

		if operation == 'register_default_file':
			# fixme: message is set elsewhere when doing Save As, but have to set it here for this. Fix later
			return self._do_it(message or 'Register existing file', '')
		elif MAYA and Path(p.sceneName()).equal(filepath) and show_thumbnail_dialog:
			if not message and operation=='register_existing_file':
				message = 'Registered existing file'
			self._show_thumbnail_dialog(message)
		else:
			self._do_it(message, '')

		# CommandManager expects to get the result back from execute() and will
		# emit signals depending on the result. But since we're using a dialog
		# here, we just return False, pretending that nothing happened, then do the
		# rest of the work in _do_save(), which is called by the dialog's
		# callback, _do_it()
		return False


	SCREENGRAB = False

	def _show_thumbnail_dialog(self, message=''):
		self.__log.debug('')
##		if not MAYA:
##			self._do_it('', '')
##			# dev branch:
##			#self._do_it('', 'S:/pipeline/qshot_storage2/animando/placeholders/maya_default_thumbnail_16.9')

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
				import snapshot_widget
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

			if MAYA:
				if self.SCREENGRAB:
					# We need a little bit of time to hide the main gui, so run the remaining
					# with a QTimer that waits a tenth of a second before doing anything
					def grab():
						##__crashprint('qload_thumbnail', 'dlg.grabImage')
						dlg.grabImage()
						self._on_end_grab(dlg)
						self.logEntry('show SaveSnapShotDialog')
						##__crashprint('qload_thumbnail', 'dlg.grabImage done')
					# Grab a default screenshot of the whole screen, or the Maya/Nuke window
					# First Hide parent gui, this dialog and Maya/Nuke windows (when applicable)
					self._on_start_grab(dlg)
					QtCore.QTimer.singleShot(100, lambda: grab())
				else:
					dlg.grabImage(self.context.step)
					dlg.show()
					dlg._gui.commit_message.setFocus()

			else:
				pixmap = QtGui.QPixmap('S:/pipeline/qshot_storage2/animando/placeholders/maya_default_thumbnail_16.9')
				dlg._gui.screenGrabButton.setImage(pixmap)
				dlg.pixmap = ''
				dlg.show()
				self._on_end_grab(dlg)


	def _on_start_grab(self, dialog):
		if not self.SCREENGRAB:
			return
		self.__log.debug('')
		##__crashprint('qload_thumbnail', '_on_start_grab 1')
		dialog.hide()
		##__crashprint('qload_thumbnail', '_on_start_grab 2')
		self.parent().hide()
		self.parent().setWindowOpacity(0)
		##__crashprint('qload_thumbnail', '_on_start_grab 4')
		QtGui.QApplication.processEvents()
		##__crashprint('qload_thumbnail', '_on_start_grab 5')

##		import qshot.programs.maya.playblast as blast
##		blast.blastSetup(hud=False,
##		                 loadReferences=False,
##		                 quality='',
##		                 imageFormat='jpeg')

	def _on_end_grab(self, dialog):
		self.__log.debug('')
		##__crashprint('qload_thumbnail', '_on_end_grab 1')
		self.parent().show()
		self.parent().setWindowOpacity(100)
		dialog.show()
		dialog._gui.commit_message.setFocus()
		##__crashprint('qload_thumbnail', '_on_end_grab 5')

##		import qshot.programs.maya.playblast as blast
##		blast.blastRestore()


	def validate(self, operation, filepath, context, quiet=False):
		self.__log.debug('%s, %s, %s' % (operation, filepath, context))
		# make sure the file actually exists
		if not Path(filepath).exists():
			self.appx.gui.show_error('File does not exist or is not accessible')
			return False

		# Find any matching WorkFile record first, just to make sure it
		# hasnt been registered
		workfile = qshot.api.resolve('ProjectFile', filepath,
		                             project=context.project,
		                             errors='ignore')

		if workfile and operation=='register':
			if not quiet:
				self.appx.gui.show_error('File has already been registered')
			return False
		elif not workfile and operation=='save_snapshot':
			if not quiet:
				self.appx.gui.show_error('Found no matching database record for file.\n'
				                        'This may be because it hasn\'t been registered.')
			return FILE_NOT_REGISTERED

		return True


class RegisterCommand(_SnapShot_Register_base):
	__log = _loggers.register_logger(_LOGNAME+'.RegisterCommand')
	_screengrabWindowTitle = 'Register File'

	def execute(self, filepath, context, operation,
	            show_thumbnail_dialog=True,
	            message=''):
		self.__log.info('%s %s %s' % (operation, filepath, context))
		self.operation = operation
		if not self.validate('register', filepath, context):
			return False
		return _SnapShot_Register_base.execute(self, filepath, context, operation,
		                                       show_thumbnail_dialog, message) # super


	def _do_it(self, message, thumbnail_path, *x):
		self.__log.debug('%s - %s' % (message, thumbnail_path))
		# todo: context should be passed here, you know
		# todo: Make snapshot of initial register?

		self.__log.debug('accept SaveSnapShotDialog')
		self.appx.gui.setBusyCursor()

		##__crashprint('qload_thumbnail', 'reload %s'%publish_scratch)
		from qshot.lib.qpath import FILETYPES_IMAGE
		if not thumbnail_path and os.path.splitext(self.filepath)[1][1:] in FILETYPES_IMAGE:
			thumbnail_path = self.filepath

		wf_record, pub_record = \
			publish_scratch.register_new_workfile(self.filepath, self.context,
		                                          self.operation,
		                                          message, thumbnail_path)
		self.result = {
			'workfile_record': wf_record,
			'publish_record': pub_record}

		self.appx.gui.setArrowCursor()
		self._manager.something_happened.emit(self.operation,
		                                      {'context': self.context,
		                                       'filepath': self.filepath})

##	def register(self, message, thumbnail_path):
##		self.__log.debug('%s - %s' % (message, thumbnail_path))
##		import publish_scratch
##		reload(publish_scratch)
##		pub_record = \
##			publish_scratch.register_snapshot(self.appx.context.filepath,
##				                              self.snapshot_file,
##				                              self.appx.context,
##				                              message, thumbnail_path)
##		# do thumbnail here?
##		self.result = {
##			'publish_record': pub_record,
##			'thumbnail': pub_record.thumbnail}
##		return self.result


"""
C:\qvisten_pipeline\qscripts_local\qscripts\apps\maya-packages\svn_integration\svnSave.mel
	int $qloadSnapshot = python("import qshot;qshot.snapshot()");
	if ($qloadSnapshot==123){
		print "Made Snapshot - cancel SVN commit";
		return 1;
	}
"""
class SnapShotCommand(_SnapShot_Register_base):
	__log = _loggers.register_logger(_LOGNAME+'.SnapShotCommand')
	_screengrabWindowTitle = 'Save Snapshot'

	def execute(self, filepath, context):
		self.__log.info('%s - %s' % (filepath, context))
		validate = self.validate('save_snapshot', filepath, context, quiet=True)
		if validate == FILE_NOT_REGISTERED:
			reply = self.appx.gui.show_question2('File must be added to the database '
			                                    ' before snapshots can be saved.'
			                                    ' Do you want to do that now?')
			if reply == QtGui.QMessageBox.Yes:
				##__crashprint('qload_thumbnail', 'reload %s'%publish_scratch)
				reload(publish_scratch)

				publish_scratch.register_new_workfile(filepath, context,
				                                      'register_existing_file',
				                                      '', '')
			else:
				return False
		return super(SnapShotCommand, self).execute(filepath, context)


	def _do_it(self, message, thumbnail_path, save_file=SNAPSHOT_SAVE_FIRST):
		self.__log.debug('%s - %s' % (message, thumbnail_path))
		"""
		Save the file, copy it to the snapshot folder, zip it and delete the copy.
		Finally, call register() to add a db entry"""
		# todo: context should be passed here, you know

		# Do a save of the file, then copy it to snapshot folder
		self.logEntry('accept SaveSnapShotDialog')
		#self.appx.setBusyCursor() # QtCore.QTimer.singleShot(100, lambda: grab())
		self._manager.something_happened.emit('integrator_save_snapshot-START',
	                                          {'context': self.context,
		                                       'filepath': self.context.filepath})
		QtGui.QApplication.processEvents()

		if save_file and MAYA:
			p.mel.eval('file -save')

		scene = self.filepath = Path(self.context.filepath)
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
		self.__log.debug('%s - %s' % (message, thumbnail_path))
		print 'basj'

		pub_record = \
			publish_scratch.register_snapshot(self.context.filepath,
		                                      self.snapshot_file,
		                                      self.context,
		                                      message, thumbnail_path)
		# do thumbnail here?
		self.result = {
			'publish_record': pub_record,
			'thumbnail': pub_record.thumbnail}
		return self.result


	def _compress(self, qt_thread=ZIP_SUBPROCESS):
		self.__log.debug('')
		import os, time
		tm = time.time()
		zip_command = r'"C:\Program Files\7-Zip\7z.exe" a -t7z {0}.7z {0}'.format(self.snapshot_dir)
		#print zip_command
		self._time = time.time()

		def handleOutput(*x):
			print 'handleOutput', x
		def handleError(*x):
			print 'handleError', x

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
		self.__log.debug('compressed file: %s' % self.snapshot_file)
		self.logEntry(msg, filepath=self.snapshot_file)

		self.register(self._message, self._thumbnail_path)
		self.appx.setArrowCursor()

		self._manager.something_happened.emit('integrator_save_snapshot',
	                                          {'context': self.context,
	                                           'filepath': self.snapshot_compressed})


class SaveAsCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.SaveAsCommand')

	def execute(self, filepath, context):
		filepath = Path(filepath)
		message = "Do you want to save the currently open file as '%s'?" % filepath.name
		if filepath.exists():
			message += '\nThe file that currently exists in this location will be overwritten.'
		else:
			message += '\nNo file currently exists in this location.'

		if self.appx.gui.show_question(message, "Save As"):
			self._integrator.execute(self._operation, filepath, context)
			return True
		return False


class ImportCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.ImportCommand')

##	def execute(self, filepath, context):
##		self.__log.info('%s - %s' % (filepath, context))
##		self.result = self._integrator.execute('integrator_import_file',
##		                                       filepath, context, self._options)
##		return self.result

class ReferenceCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.ReferenceCommand')


##	def execute(self, filepath, context):
##		self.__log.info('%s - %s' % (filepath, context))
##		self.result = self._integrator.execute(self._options['operation'],
##		                                       filepath, context, self._options)
##		return self.result


class RemoveReferenceCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.ReferenceCommand')

	def execute(self, filepath, context):
		self.__log.info('%s - %s' % (filepath, context))
		if self.appx.gui.show_question(
			('Are you sure you want to remove the reference to %s. '
			 'This can not be undone') % Path(filepath).name):
			self.result = self._integrator.execute(self._operation,
				                                   filepath, context, self._options)
			return self.result
		return False


class LaunchFile(Command):
	__log = _loggers.register_logger(_LOGNAME+'.LaunchFile')

	def execute(self, filepath, context):
		self.__log.info('%s - %s' % (filepath, context))
		return publish_scratch.launch_maya(filepath, context)


import qshot.apps.published.paths as paths
def enabled_actions(projectfile, context):
	enabled = ['open_parent']
	current_selected = lib.is_loaded_in_hostapp(projectfile)
	current_referenced = lib.is_referenced_in_hostapp(projectfile)

	if not projectfile['id'] and projectfile['dev']['exists']:
		if not MAYA or current_selected:
			enabled.append('register')
	else:
		enabled.append('integrator_create_thumbnail')

	if projectfile['dev']['exists']:
		enabled.append('integrator_launch_file')
		if current_selected:
			enabled.extend(['integrator_launch_file',
		                    'integrator_publish',
			                'integrator_open_file',
		                    'integrator_import_file',
		                    'integrator_save_snapshot',])
		elif current_referenced:
			enabled.extend(['integrator_unreference_file',])
		else:
			if MAYA:
				enabled.append('integrator_import_file')
				if projectfile['dev']['exists']:
					#'integrator_reference_file',
					enabled.extend(['integrator_reference_workfile',
					                'integrator_open_file',
					                'integrator_save_as'])
				if projectfile['pub']['exists']:
					enabled.append('integrator_reference_pubfile')
	elif projectfile['pub']['exists']:
		if MAYA:
			enabled.extend(['integrator_import_file',
		                    'integrator_reference_file',
		                    'integrator_reference_default-FUCKNO',
		                    'integrator_reference_pubfile',
		                    'integrator_open_file',
		                    'integrator_save_as'])
			enabled.append('integrator_create_file')

	if MAYA and p.sceneName() != context.filepath:
			enabled.append('integrator_save_as')

	default_paths = paths.get_default_paths([context.entity])
	rigfile = [x for x in default_paths if x['step'] == 'rig']
	if rigfile and rigfile!=projectfile and rigfile[0]['pub']['exists']:
		enabled.append('integrator_reference_default-FUCKNO')

	return enabled


def _set_actions_enable(self, sourceData):
	enable = enabled_actions(sourceData, self.context)
	for k,v in self._toolBar._actions.items():
		if k=='integrator_save_snapshot'\
		   and hasattr(self, 'SAVING_SNAPSHOT_DONT_ENABLE_BUTTON'):
			v.setEnabled(False)
		else:
			v.setEnabled(k in enable)

if __name__=='__main__':
	from qshot.qt.darkscheme import applyScheme
	qapp = QtGui.QApplication([])
	dlg = SaveSnapShotDialog(None, restrict_16_9=True)
	applyScheme(dlg)
	def onCapture(image):
		print image
	dlg._gui.screenGrabButton.grabbedImage.connect(onCapture)
	dlg.grabImage()
	#dlg.capture()
	print dlg.show()
	qapp.exec_()