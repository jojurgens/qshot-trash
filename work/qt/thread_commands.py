

from future.utils import raise_
from qshot.qsix import unicode
class CommandThread(NoCrashThread):
	report = QtCore.Signal(unicode, unicode, object) # rollbar
	showMessage = QtCore.Signal(str, str, unicode) # level, title, message

	def __init__(self, parent, func, **kwargs):
		super(CommandThread, self).__init__(parent)
		self._func = func
		self._kwargs = kwargs
		self._callback = kwargs.pop('callback', self.callback)

	def run(self):
		result = self._func(callback=self._callback, **self._kwargs)
		self.done.emit(result)

	def callback(self, num, total, message):
		self.progress.emit(num, total, message)

##		if checkSqlite and os.getenv('QSHOT_SQLITE'):
##			self.run()
##		elif 'maya' in sys.executable:
##			self.run()
##		else:
##			self.start()

class CommandWrapper(qshot.Command):
	#command_run = QtCore.Signal(str, object)
	_lazy = True
	_extra_report_data = []
	_report = False

	def __init__(self, parent, lazy=None,
	             function=None, callback=None, **kwargs):
		assert parent is not None
		# todo 2015-09-02 - equivalent action in take_menu; merge it
		self._parent = parent
		self._args = kwargs
		self._function = function


	def execute(self):
		self.result = self._function(**self._args)
		if self._report:
			self.report()
		return self

	def execute_in_thread(self):
		from qshot.qt import CommandThread
		self.thread = CommandThread(self._parent, self.main, self._args)
		self.thread.report.connect(lambda *x: self.report(*x))
		self.thread.showMessage.connect(lambda *x: self.messageBox(*x))
		self.thread.start()
		return self


	def before(self):
		pass

	def main(self):
		raise Exception('The main() method must be implemented on the subclass')

	def after(self):
		pass

	# def messageBox(self, level, message, title=''):


	# def report(self, message='', level='info', **extra_data):


	# def raise_exception(self, err):
	#@	raise_(type(err), err, _sys.exc_info()[2])


	# def show_traceback(self, exception):


def _getThreadClass():
	# Wrapped inside a function so we dont have to import Qt too soon
	from qshot.qt import QtGui, QtCore, Qt

	class CommandThread(NoCrashThread):
		report = QtCore.Signal(unicode, unicode, object) # rollbar - level, text, extra_data
		showMessage = QtCore.Signal(unicode)
		warn   = QtCore.Signal(unicode)
		error  = QtCore.Signal(unicode)

		def __init__(self, parent, func, **kwargs):
			super(CommandThread, self).__init__(parent)
			self._func = func
			self._kwargs = kwargs
			self._callback = kwargs.pop('callback', self.callback)

		def run(self):
			result = self._func(callback=self._callback, **self._kwargs)
			self.done.emit(result)

		def callback(self, num, total, message):
			self.progress.emit(num, total, message)
	return CommandThread