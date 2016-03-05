import fnmatch
import qshot
import integrator
import context
from qshot.qt import QtCore, QtGui, Qt
from qshot import Path
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
from qshot.qt import QtCore


##class Command(qshot.Command):
##	def __init__(self, parent, context, lazy=False, **kwargs):
##		self.context = context
##		self._integrator = integrator.SceneOperation()
##		super(OpenCommand, self).__init__(parent, lazy, **kwargs)

class CommandManager(QtCore.QObject):
	"""Not actually an action, but using Qt signals, so has to be QObject. This gonna be refactored"""
	__log = _loggers.register_logger(_LOGNAME+'.Manager')
	something_happened = QtCore.Signal(str, dict)

	def __init__(self, widget, APP):
		super(CommandManager, self).__init__(widget)
		self.APP = APP
		self._integrator = integrator.SceneOperation()
		self._open_file   = OpenCommand(widget, self, self._integrator)
		self._create_file = CreateCommand(widget, self, self._integrator)
		self._commands = {
		    'open_file': self._open_file,
		    'create_file': self._create_file,
		}
##		self._commands['open_file'].shit_created.connect(
##		    lambda *x: self.on_shit_created(*x))
		self._create_file.shit_created.connect(
		    lambda *x: self.on_shit_created(*x))

	def open_file(self, filepath, context):
		self._commands['open_file'].execute(filepath, context)
		self.something_happened.emit('open_file', {'filepath':filepath,
		                                           'context':context})

	def create_file(self, filepath, context):
		self._commands['create_file'].execute(filepath, context)
		self.something_happened.emit('create_file', {'filepath':filepath,
		                                             'context':context})

	def on_shit_created(self, filepath, context):
		import qshot.entities.publishfile.page.publishfile_scratch as publishfile_scratch
		reload(publishfile_scratch)
		wf_record, pub_record, context = \
		    publishfile_scratch.register_new_workfile(filepath, context)
		self.something_happened.emit('register_workfile',
		                             {'filepath':filepath,
		                              'context':context,
		                              'workfile': wf_record,
		                              'publish': pub_record})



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



def screenGrab(APP, entities):

	def onGrabbedImage(dlg, filepath):
		print 'GRABBED', filepath
		#APP.window.show()
		dlg.raise_()
		APP.app_widgets['screen_grab'].show()

	def onStartGrab():
		APP.window.hide()

	def saveImage(images):
		APP.window.show()
		QtGui.QApplication.processEvents()
		import qshot.thumbnail.create_thumbnail as cr_thumb
		cr_thumb.create(entities[0], source=images[-1])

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