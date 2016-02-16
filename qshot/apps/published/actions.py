import fnmatch
import qshot
import hooks
import context
from qshot.qt import QtCore, QtGui, Qt
from qshot import Path


##class _Action(qshot.Command):
##	def __init__(self, parent, context, lazy=False, **kwargs):
##		self.context = context
##		self.hooks = hooks.SceneOperation()
##		super(OpenAction, self).__init__(parent, lazy, **kwargs)

class _Action(qshot.Command):
	def __init__(self, parent):
		super(_Action, self).__init__(parent)
		self.hooks = hooks.SceneOperation(parent)

class OpenAction(_Action):
##	def execute_from_grid(self, view, index):
##		item = index.internalPointer()
##		data = item.sourceData()
##		self.execute(data['code'], data['context_data'])

	def execute(self, path, context):
		try:
			self.hooks.execute('open', path, context)
		except hooks.HookFileMissingError as err:
			#if 'python' in qshot.EXECUTABLE:
			if hooks._check_error_message(str(err), 'file_and_folder_missing')\
		       or hooks._check_error_message(str(err), 'file_missing'):
				print 'create folder here'
				self.offfer_to_create_file(path, context)
		except Exception as err:
			self.show_traceback(err)


	def offfer_to_create_file(self, path, context):
		reply = QtGui.QMessageBox.question(self.parent,
		                        'File Missing',
		                        ("File does not exist:\n'%s'"
		                         "\nDo you want to create it now?") % path.replace('\\','/'),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.Yes:
			action = CreateAction(self.parent).execute(path, context)
			self.execute(path, context)


class CreateAction(_Action):
	def execute(self, filepath, context):
		self.hooks.execute('create', filepath, context)

		# Use the project's default template if any exists
		#templatedir = Path(context['project']['path_root']
