import sys
import fnmatch
import qshot
import integrator
import context
from qshot.qt import QtCore, QtGui, Qt, mayaWindow
from qshot import Path
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
MAYA = 'maya' in sys.executable


class CommandManager(QtCore.QObject):
	"""Not actually an action, but using Qt signals, so has to be QObject. This gonna be refactored"""
	__log = _loggers.register_logger(_LOGNAME+'.Manager')
	something_happened = QtCore.Signal(str, dict)

	def __init__(self, widget, APP):
		super(CommandManager, self).__init__(widget)
		self.APP = APP
		self._integrator    = integrator.SceneOperation()
		self._open_file     = OpenCommand(widget, self, self._integrator)
		self._create_file   = CreateCommand(widget, self, self._integrator)
		self._register_file = RegisterCommand(widget, self, None)
		self._launch_file   = LaunchFile(widget, self, None)

		self._commands = {
			'open_file': self._open_file,
			'launch_file': self._launch_file,
			'create_file': self._create_file,
			'register_file': self._register_file,
		}
##		self._commands['open_file'].shit_created.connect(
##		    lambda *x: self.on_shit_created(*x))
		self._create_file.shit_created.connect(
			lambda *x: self.on_shit_created(*x))

	def _execute_command(self, operation, filepath, context):
		filepath = filepath or context.filepath
		command = self._commands[operation]
		command.execute(filepath, context)
		self.something_happened.emit(operation, {'filepath':filepath,
				                                 'context':context,
				                                 'command': command})

	def open_file(self, filepath, context):
		self._execute_command('open_file', filepath, context)

	def launch_file(self, filepath, context=None):
		# this command has no context, but we allow passing it, to make life easier
		if context:
			print 'Warning: The `launch_file` command has no context'
		self._execute_command('launch_file', filepath, None)

	def create_file(self, filepath, context):
		self._execute_command('create_file', filepath, context)

	def register_file(self, filepath, context, operation='register_default_file'):
		filepath = filepath or context.filepath
		command = self._commands['register_file']
		command.execute(filepath, context, operation)
		self.something_happened.emit(operation,
				                     {'filepath':filepath, 'context':context,
				                      'command': command})

	def on_shit_created(self, filepath, context):
		self.register_file(filepath, context, 'register_default_file')

"""
published_window.py,  line 632
  sys.exit(qapp.exec_())
controller.py,  line 470, in <lambda>
  self.signal_doubleClick, vm.gridView, x))
controller.py,  line 285, in emitSignal
  signal.emit(*args)
published_window.py,  line 191, in onFileListDoubleClick
  self.APP._commands.open_file(filepath, self.context)
actions.py,  line 33, in open_file
  self._commands['open_file'].execute(filepath, context)
actions.py,  line 100, in execute
  self._manager.create_file(path, context)
actions.py,  line 38, in create_file
  self._commands['create_file'].execute(filepath, context)
actions.py,  line 133, in execute
  self.shit_created.emit(filepath, context)
actions.py,  line 30, in <lambda>
  lambda *x: self.on_shit_created(*x))
actions.py,  line 54, in on_shit_created
  self.register_file(filepath, context)
actions.py,  line 43, in register_file
  import qshot.entities.publishfile.page.publishfile_scratch as publishfile_scratch
"""


class Command(QtCore.QObject):
	"""Not actually an action, but using Qt signals, so has to be QObject. This gonna be refactored"""
	__log = _loggers.register_logger(_LOGNAME+'.Command')

	def __init__(self, widget, manager, integrator):
		super(Command, self).__init__(widget)
		self._integrator = integrator
		self._manager = manager
		self._name = self.__class__.__name__
		#self.shit_created.connect(lambda *x: self.on_shit_created(*x))
		self.__log.debug(self._name)

	def raise_exception(self, err):
		self.__log.error(repr(err))
		raise type(err), err, _sys.exc_info()[2]


class OpenCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.OpenCommand')
##	shit_created = QtCore.Signal(str, object)
##	def __init__(self, parent):
##		super(OpenCommand, self).__init__(parent)
##		self._created_new_file = False
##	def execute_from_grid(self, view, index):
##		item = index.internalPointer()
##		data = item.sourceData()
##		self.execute(data['code'], data['context_data'])

	def execute(self, path, context, errors='interactive'):
		self.__log.info('%s %s' % (path, context))
		try:
			self._integrator.execute('open', path, context)
		except integrator.IntegratorFileMissingError as err:
			self.__log.info("ERROR: self._integrator.execute('open', path, context)")
			if self.parent()\
			   and errors=='interactive'\
			   and  (integrator._check_error_message(str(err), 'file_and_folder_missing')\
					 or integrator._check_error_message(str(err), 'file_missing')):
				# show QMessageBox offering to create the file
				create_file = self.offfer_to_create_file(path, context)
				if create_file:
					# just make Manager create the file, ho hey
					self._manager.create_file(path, context)

					# okay, now open it
					self._integrator.execute('open', path, context)
			else:
				# Not in gui mode; just raise the original exception
				self.raise_exception(err)


	def offfer_to_create_file(self, path, context):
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
		super(OpenCommand, self).on_shit_created(filepath, context, command)
		self.execute(path, context, 'strict')



class CreateCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.OpenCommand')
	shit_created = QtCore.Signal(str, object) # filepath, context

	def execute(self, filepath, context):
		filepath = Path(filepath)
		self.result = self._integrator.execute('create', filepath, context)
		self.shit_created.emit(filepath, context)



class RegisterCommand(Command):
	__log = _loggers.register_logger(_LOGNAME+'.RegisterCommand')

	def execute(self, filepath, context, operation):
		import qshot.entities.publishfile.page.publishfile_scratch as publishfile_scratch
		reload(publishfile_scratch)
		wf_record, pub_record, context = \
			publishfile_scratch.register_new_workfile(filepath, context, operation)
		self.result = {
			'workfile_record': wf_record,
			'publish_record': pub_record}

class LaunchFile(Command):
	def execute(self, filepath, context):
		# todo: Start with correct environment
		if Path(r'G:\ProgramFiles\Autodesk\Maya2016\bin\maya.exe').exists():
			maya = r'G:\ProgramFiles\Autodesk\Maya2016\bin\maya.exe'
		else:
			maya = r'C:\Program Files\Autodesk\Maya2016\bin\maya.exe'

		import subprocess
		subprocess.Popen('%s %s' % (maya, filepath))


def screenGrab(APP, entities):
	if MAYA:
		import qshot.programs.maya.gui as mayagui

	def onGrabbedImage(dlg, filepath):
		print 'GRABBED', filepath
		#APP.window.show()
		dlg.raise_()
		APP.app_widgets['screen_grab'].show()

	def onStartGrab():
		if MAYA:
			mayagui.toggleWindows(True, True)
		APP.window.hide()
		QtGui.QApplication.processEvents()

	def saveImage(images):
		if MAYA:
			mayagui.toggleWindows(False, True)
		APP.window.show()
		grab.hide()
		QtGui.QApplication.processEvents()
		import qshot.thumbnail.create_thumbnail as cr_thumb
		cr_thumb.create(entities[0], source=images[-1])
		APP._something_happened('maya_thumbnail',
				                {'filepath':images[-1],
				                 'context':None,
				                 'entity': entities[0]})

	if 'screen_grabX' not in APP.app_widgets:
		import qshot.qt.tank.screen_grab as screen_grab
		grab = screen_grab.ScreenGrabDialog(APP.window, restrict_16_9=True)
		grab._gui.screenGrabButton.grabbedImage.connect(lambda x:onGrabbedImage(grab, x))
		grab._gui.screenGrabButton.startGrab.connect(onStartGrab)
		grab.grabbedImages.connect(saveImage)
		grab.rejected.connect(APP.window.show)
		#APP.window.leftLayout.addWidget(grab)
		APP.app_widgets['screen_grab'] = grab

	APP.app_widgets['screen_grab'].capture()

import qshot.qt.tank.screen_grab as screen_grab

class SaveSnapShotDialog(screen_grab.ScreenGrabDialog):
	def __init__(self, parent,
		         restrict_1_1 = False,
		         restrict_16_9 = False,
		         message = ''):
		super(SaveSnapShotDialog, self).__init__(parent, restrict_1_1, restrict_16_9,
		                                         showTextEdit=True)
		self.setWindowTitle('Save Snapshot')
		import qshot.icons2 as qicons
		self.setWindowIcon(qicons.actions.save_grey.QIcon)
		self._gui.commit_message.setPlainText(message)
		self._gui.commit_message.setFocus()

	def grabImage(self):
		if MAYA:
			import qshot.programs.maya.gui as mayagui
			self.pixmap = mayagui.grabWindow()
		else:
			winId = QtGui.QApplication.instance().desktop().winId()
			self.pixmap = QtGui.QPixmap.grabWindow(winId)
		self._gui.screenGrabButton.setImage(self.pixmap)

	def accept(self):
		if self._images:
			#print self._images[-1]
			#Path(self._images[-1]).startfile()
			self.grabbedImages.emit(self._images)
		else:
			tempfile = Path().tempfile(suffix='.png')
			self.pixmap.save(tempfile, 'png')
			#tempfile.startfile()
			self.grabbedImages.emit([tempfile])
		QtGui.QDialog.accept(self)

"""
import pymel.all as p
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/_dependencies.mel")
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/svnInit.mel")
p.mel.source("S:/pipeline/qscripts/qScripts_beta/qscripts/apps/maya-packages/svn_integration/svnSave.mel")

import qshot.apps.published.actions as ac
reload(ac)

def dialogCallback(files):
	print files[-1]

ac.showSnapshotDialog(None, "sdksjdkjskdjksdjk", dialogCallback)
"""


def showSnapshotDialog(parent, message='', callback=None):
	if MAYA and not parent:
		parent = mayaWindow()
	dlg = SaveSnapShotDialog(parent, restrict_16_9=True, message=message)
	dlg.grabImage()
	dlg.show()
	if callback:
		dlg.grabbedImages.connect(lambda x: callback(x))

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


