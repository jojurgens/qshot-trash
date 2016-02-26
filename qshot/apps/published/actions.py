import fnmatch
import qshot
import integrator
import context
from qshot.qt import QtCore, QtGui, Qt
from qshot import Path
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
from qshot.qt import QtCore


##class _Action(qshot.Command):
##	def __init__(self, parent, context, lazy=False, **kwargs):
##		self.context = context
##		self.integrator = integrator.SceneOperation()
##		super(OpenAction, self).__init__(parent, lazy, **kwargs)

class _Action(QtCore.QObject):
	"""Not actually an action, but using Qt signals, so has to be QObject. This gonna be refactored"""

	shitCreated       = QtCore.Signal(unicode, object, object)
	"""Emits filepath, context, action; handles by ``on_shit_created``"""

	registeredPublish = QtCore.Signal(object, object, object)
	"""Emits ``WorkFile``, ``PublishEvent`` and ``Context``"""


	def __init__(self, parent):
		super(_Action, self).__init__(parent)
		self.integrator = integrator.SceneOperation(parent)

		self.shitCreated.connect(lambda *x: self.on_shit_created(*x))


	def on_shit_created(self, filepath, context, action):
		import qshot.entities.publishfile.page.publishfile_scratch as publishfile_scratch
		reload(publishfile_scratch)
		wf_record, pub_record, context = \
		    publishfile_scratch.register_new_workfile(filepath, context)


class OpenAction(_Action):
	__log = _loggers.register_logger(_LOGNAME+'.OpenAction')
##	def __init__(self, parent):
##		super(OpenAction, self).__init__(parent)
##		self._created_new_file = False
##	def execute_from_grid(self, view, index):
##		item = index.internalPointer()
##		data = item.sourceData()
##		self.execute(data['code'], data['context_data'])

	def execute(self, path, context):
		self.__log.info('%s %s' % (path, context))
		try:
			self.integrator.execute('open', path, context)
		except integrator.IntegratorFileMissingError as err:
			#if 'python' in qshot.EXECUTABLE:
			if integrator._check_error_message(str(err), 'file_and_folder_missing')\
		       or integrator._check_error_message(str(err), 'file_missing'):
				self.offfer_to_create_file(path, context)
		except Exception as err:
			self.show_traceback(err)


	def offfer_to_create_file(self, path, context):
		self.__log.debug('%s %s' % (path, context))
		reply = QtGui.QMessageBox.question(self.parent(),
		                        'File Missing',
		                        ("File does not exist:\n'%s'"
		                         "\nDo you want to create it now?") % path.replace('\\','/'),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.Yes:
			action = CreateAction(self.parent())
			action.execute(path, context)
			self.shitCreated.emit(path, context, action)
			self.execute(path, context)
		else:
			self.__log.debug('abort')



class CreateAction(_Action):
	def execute(self, filepath, context):
		filepath = Path(filepath)
		self.integrator.execute('create', filepath, context)

