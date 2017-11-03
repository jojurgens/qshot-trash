import qshot
import application

class BaseApplication(object):
	"""
	Experiment with NOT having the whole App shebang on simple app classes
	that don't need everything - such as MsSync"""
	__version__ = qshot.__detailed_version__

	__name__ = None
	__id__ = None
	_log = lambda x: x
	_classes = {}

	def __init__(self,
	             errorlogger='',
	             application_name='',
	             window = None):
		if not self.__id__:
			raise Exception('Application.__id__ not set')

		if application_name:
			self.__name__ = application_name
		elif not self.__name__:
			tempname = str(self).split('<')[-1].split(' ')[0]
			warnings.warn('Application.__name__ not set on <%s>' % tempname)
			self.__class__.__name__ = tempname

		self.debug = application._init_class('debug', self)
		isinstance(self.debug, application.Debug)

		if errorlogger:
			# Attach an errorlogger right away if one is specified. Currently,
			# we only support RollBar, but this may change in the future
			self._errorlogger = self.debug._add_errorlogger(errorlogger, attach=True,
			                                                swallow_stdout=False)
		else:
			self._errorlogger = None

		self.registry = application._init_class('registry', self)
		isinstance(self.registry, application.AppRegistry)

		self.api = application._init_class('api', self)
		isinstance(self.api, application.Api)

		self.cache = application._init_class('Cache', self)
		isinstance(self.cache, application.Cache)

		#self.window = window
		self.gui = Gui(window)

	@property
	def dbconfig(self):
		import qshot.api.config2 as api_config2
		return api_config2.Config2()

	def raise_exception(self, err):
		"""Re-raise an exception with the original message and traceback."""
		#self.__log.error(repr(err))
		raise type(err), err, sys.exc_info()[2]

	def __rollbar(self): pass

	def report_exception(self, exc_info=None, extra_data=None,
		                 request=None, payload_data=None, level=None,
	                     print_=False, ignore_if_attached=False):
		"""Helper method for calling ``App.debug.errorlogger.report_rollbar_exception``"""
		args = locals().copy()
		del(args['self'])
		if not self._errorlogger:
			# Add the error logger, but do NOT attach it, since that wasn't done at startup
			self._errorlogger = self.debug._add_errorlogger(attach=False)
		return self._errorlogger.report_rollbar_exception(**args)

	def report_message(self, message, level='debug', extra_data=None,
	                   request=None, payload_data=None, test=False):
		"""Helper method for calling ``App.debug.errorlogger.report_rollbar_message``"""
		args = locals().copy()
		del(args['self'])
		if not self._errorlogger:
			# Add the error logger, but do NOT attach it, since that wasn't done at startup
			self._errorlogger = self.debug._add_errorlogger('rollbar', attach=False)
		if args.pop('test'):
			raise ArithmeticError('deprecated argument: test')
		return self._errorlogger.report_rollbar_message(**args)


class Gui(object):
	"""
	Quick hack to support having calls to a few basic gui methods, for
	showing messages, setting BusyCursor, etc in standalone apps without
	having them fail because no gui exists."""
	def __init__(self, widget):
		self.widget = widget

	def _show_messagebox(self, level, message, title=''):
		#self.__log.debug('%s %s' % (level, message))
		if self.widget is None:
			print('='*100)
			print(title)
			print(message)
		else:
			from qshot.qt.QtGui import QMessageBox
			from qshot.qt import QtGui
			if level=='info':
				box = QMessageBox.information
				title = title or 'Qshot'
			elif 'warn' in level:
				box = QMessageBox.warning
				title = title or 'Warning'
			else:
				box = QMessageBox.critical
				title = title or 'Error'

			box(self.window, title, message, QMessageBox.Ok)


	def show_info(self, message, title=''):
		self._show_messagebox('info', message, title)

	def show_warning(self, message, title=''):
		self._show_messagebox('warn', message, title)

	def show_error(self, message, title=''):
		if isinstance(message, Exception):
			if not title:
				self._show_messagebox('critical', message.message,
				                      message.__class__.__name__)
			else:
				self._show_messagebox('critical', repr(message), title)
		else:
			self._show_messagebox('critical', message, title)

	def setBusyCursor(self, *args, **kwargs):
		return
	def setArrowCursor(self, *args, **kwargs):
		return
