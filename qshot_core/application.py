# This module is located outside the main qQshot filder, so that we can import it fast as fuck
import os, sys, time
import UserDict
import inspect
import database_config

"""
C:\qvisten_pipeline\programfiles\rv\src\python\sgtk\bundle_cache\manual\tk-multi-importcut\v1.0.33\python\tk_multi_importcut\edl_cut.py
C:\qvisten_pipeline\programfiles\rv\src\python\sgtk\bundle_cache\manual\tk-core\v1.0.33\python\tank\context.py
"""

# Set the default Qt version. This will be switched automatically to PySide
# inside Maya/Nuke when Qt is imported. To force using PySide with standalone
# Python, change this here
QT_VERSION = 'PyQt4'
if sys.version.startswith('2.6') and QT_VERSION=='PySide':
	raise NotImplementedError('PySide cannot be used with Python 2.6')
if any([x in sys.executable.lower() for x in ('maya', 'hiero', 'nuke')]):
	QT_VERSION = 'PySide'
MAYA = 'maya' in sys.executable.lower()

_version_txt = os.path.dirname(__file__) + '/version.txt'
if not os.path.exists(_version_txt):
	_version_txt = os.path.dirname(os.path.dirname(__file__)) + '/version.txt' # cxfreeze


class Application(object):
	def __init__(self, errorlogger=''):
		#self.database_config = database_config.get_config()
		self._applications = []

		if errorlogger=='rollbar':
			self._add_errorlogger(attach=True)
		else:
			self.errorlogger = None

	def execute_command(self, operation, args, app):
		if hasattr(self, operation):
			getattr(self, operation)(args, app)
		else:
			raise RuntimeError("Unknown operation: '%s'" % operation)

	def show_logwindow(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.show_logwindow()

	def wing_debug(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.wing()

	def reload_scripts(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.reload_scripts()

	def _add_errorlogger(self, attach=False):
		self.errorlogger = ErrorLogger()
		if attach:
			self.errorlogger.attach_rollbar(swallow_stdout=True)

	@property
	def dbconfig(self):
		import qshot.api.config2 as api_config2
		reload(api_config2)
		return api_config2.Config2()
##		if not self._dbconfig:
##			import qshot.api.config2 as api_config2
##			self._dbconfig = api_config2.Config2()
##		return self._dbconfig



##class Application(object):
	__id__ = None #qshot.__id__[0], qshot.__id__[1]+'-PublishedWindow3'
	#_log = loggers.register_logger(_LOGNAME+'.Application')

	def __init__(self, app=None, widget=None, projectname='', errorlogger=''):
		if not self.__id__:
			raise Exception('Application.__id__ not set')
		if app:
			self._parent_app = app
			self.engine = app.engine
		else:
			self._parent_app = None
			self.engine = Engine(errorlogger=errorlogger)
		self.engine._applications.append(self)
		self._dbconfig = None

		self.project = self._startup_get_project(projectname)

		self.context = None
		self.cache = Cache(self)
		self._install_commands()


	def _install_commands(self):
		"""Implement in subclass"""
		self._commands = Commands()


	def set_context(self, entity, project=None, task=None, version=None,
	                step='', filepath='', **swallow):
		self._log.debug('set_context %s' % entity)
		#self.logEntry('set_context')
		self.context = Context(entity, project, task, version, step, filepath)

		if self.window:
			self.window.context = self.context
			self.window._onContextChanged()
		return self.context


	def clear_context(self):
		self._log.debug('')
		self.context = None


	def set_project(self, project):
		self._log.info(str(project))
		if isinstance(project, basestring):
			raise TypeError('project')
		self.project = project
		self.set_context(project, project)
		self.window.assetList.load(project['code'])
		self.saveSettings()


	def execute_command(self, operation, args=None):
		# Very hacky way of extracting debug info from window/pages
		if hasattr(self, 'window') and hasattr(self.window, '_debug_info'):
			try:
				ERRLOG_window = self.window._debug_info()
			except Exception as err:
				ERRLOG_error = err

		if hasattr(self, operation):
			func = getattr(self, operation)
			if args:
				spec = inspect.getargspec(func)
				if len(spec.args) > 2:
					func(**args)
				elif len(spec.args) == 2:
					func(args)  # FIXME 7663 crappy signal_command
				else:
					func(args)

			else:
				func()

		elif self._commands and operation in self._commands._commands:
			self._commands._execute_command(operation, **args)

		else:
			if 'qshot-dev' in __file__:
				self.engine.execute_command(operation, args, self)
			else:
				try:
					self.engine.execute_command(operation, args, self)
				except UserWarning as err:
					self._show_messagebox('warn', unicode(err))
				except Exception as err:
					self.show_traceback(err)
					self.raise_exception(err)


	def raise_exception(self, err):
		#self.__log.error(repr(err))
		raise type(err), err, sys.exc_info()[2]

	def run_database_maintenance(self, *args, **kwargs):
		import qshot
		os.startfile(qshot.ROOT + '/sql/_maintenance/maintenance_2_6_x.py')

	def _something_happened(self, operation, data):
		"""Implement in subclass"""
		pass
##		self.window.logEntry(operation, data)
##		if operation in ('integrator_create_file', 'register_workfile', 'integrator_create_thumbnail'):
##			# may get two reloads on integrator_create_file/register_workfile
##			self.window.fileList.reloadGrid(highlight=1000)

	def __logging(self): pass

	def report_exception(self, exc_info=None, extra_data=None,
		                 request=None, payload_data=None, level=None,
	                     print_=False, ignore_if_attached=True):
		"""Helper method for calling ``Engine.errorlogger.report_rollbar_exception``"""
		args = locals().copy()
		del(args['self'])
		if not self.engine.errorlogger:
			self.engine._add_errorlogger(attach=True)
		if isinstance(exc_info[1], basestring):
			# How to extract traceback object? Might actually be really hard
			raise exc_info[0](exc_info[1])
		else:
			self.engine.errorlogger.report_rollbar_exception(**args)

	def report_message(self, message, level='debug', extra_data=None,
	                   request=None, payload_data=None, test=False):
		"""Helper method for calling ``Engine.errorlogger.report_rollbar_message``"""
		args = locals().copy()
		del(args['self'])
		if not self.engine.errorlogger:
			self.engine._add_errorlogger('rollbar')
		if args.pop('test'):
			args.update({'extra_data': {'extra_data':123},
			            'payload_data': {'payload_data':123}})
		self.engine.errorlogger.report_rollbar_message(**args)



class Commands(object):
	_commands = {}





class Cache(object):
	def __init__(self, app):
		self.APP = app
		self._things = {
		    'tags': None
		}

	@property
	def tags(self):
		if not self._things['tags']:
			import qshot.api.cache as api_cache
			self._things['tags'] = api_cache.Tags
		return self._things['tags']

	def update_and_get_and_stuff(self, what, insert_values=None): # 2.6.5 tags
		if what=='tags':
			if not self._things['tags'] or insert_values:
				import qshot.api.cache as api_cache
				self._things['tags'] = api_cache.Tags
				if insert_values:
					api_cache.Tags.insert(**insert_values)
			return self._things['tags']


	def get(self, what):
		return self.tags

def __startup_stuff(): pass

# FOUND THIS IN A STASH #834937
# 3.0 downport

class ErrorLogger(object):
	_rollbar = None
	_original_sys_stdout = None
	_original_sys_stderr = None

	def _get_rollbar(cls):
		if cls._rollbar is None:
			cls.init_rollbar()
		return cls._rollbar
	_get_rollbar=classmethod(_get_rollbar)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	rollbar = _ClassProperty(_get_rollbar, None)

	@classmethod
	def init_rollbar(cls):
		if cls._rollbar:
			raise RuntimeError('Rollbar already inited')
		import qshot
		try:
			if qshot.ROOT_EXTERNAL not in sys.path:
				sys.path.append(qshot.ROOT_EXTERNAL)

			import rollbar
			rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', qshot.__version__)
			cls._rollbar = rollbar
		except Exception as err:
			print repr(err)
			cls._rollbar = False

	def attach_rollbar(self, swallow_stdout=False):
##		import qshot
		if self._rollbar is False:
			raise RuntimeError("Rollbar wasn't inited correctly")
		if self.__class__._original_sys_stdout:
			raise RuntimeError('Rollbar already attached')

##		def excepthook(exctype, value, traceback):
##			print '-'*100
##			print 'FAIL'
##			print exctype, value, traceback
##			print '-'*100
##			print self.report_rollbar_exception((exctype, value, traceback))
##			print '-'*100

		class SwallowStdOut:
			def write(self, string):
				pass
			def close(self):
				pass
			def flush(self):
				pass

		if swallow_stdout:
			self.__class__._original_sys_stdout = sys.stdout
			sys.stdout = SwallowStdOut()

		self.__class__._original_sys_stderr = sys.stderr
		sys.excepthook = lambda *x: self.report_rollbar_exception(x, print_=True)


	def report_rollbar_exception(self, exc_info=None, extra_data=None,
	                             request=None, payload_data=None, level=None,
	                             print_=False, ignore_if_attached=False):
		"""
		Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

		exc_info: optional, should be the result of calling sys.exc_info(). If omitted, sys.exc_info() will be called here.
		request: optional, a WebOb or Werkzeug-based request object.
		extra_data: optional, will be included in the 'custom' section of the payload
		payload_data: optional, dict that will override values in the final payload
					  (e.g. 'level' or 'fingerprint')
		kw: provided for legacy purposes; unused.

		rollbar.init(access_token='YOUR_PROJECT_ACCESS_TOKEN')
		try:
			do_something()
		except:
			rollbar.report_exc_info(sys.exc_info(), request, {'foo': 'bar'}, {'level': 'warning'})
	    """
		if ignore_if_attached and self._original_sys_stderr is not None:
			return
		if print_:
			print '-'*100
			print 'FAIL'
			print exc_info
			print '-'*100

		if not extra_data:
			import qshot
			extra_data = qshot.get_environment()
			for k in ('mysqldb_path','pyqt_path','pysideqt_version', 'syspath',
			          'qshot_version_string','qt_version','uptime', 'rollbar',
			          'sqlalchemy_path', 'sqlalchemy_version'):
				extra_data.pop(k,'')
			extra_data['qshot_version'] = extra_data.pop('qshot_version_details')
			extra_data['started'] = extra_data['started'].strftime('%Y-%m-%d %H.%M.%S')
		self.rollbar.report_exc_info(exc_info, extra_data=extra_data)


	def report_rollbar_message(self, message, level='debug', extra_data=None,
	                           request=None, payload_data=None):
		"""
		Reports an arbitrary string message to Rollbar.

		message: the string body of the message
		level: level to report at. One of: 'critical', 'error', 'warning', 'info', 'debug'
		request: the request object for the context of the message
		extra_data: dictionary of params to include with the message. 'body' is reserved.
		payload_data: param names to pass in the 'data' level of the payload; overrides defaults.
		"""
		self.rollbar.report_message(message, level, request, extra_data, payload_data)


##if __name__=='__main__':
##	context = Context(['Project', u'elias', 1001],
##	                  ['Asset', u'big_blinky', 6632], [], [],
##	                  'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')
##	context2 = eval("Context(['Project', u'elias', 1001], ['Asset', u'big_blinky', 6632], [], [], 'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')")
##	assert context.__repr__() == context2.__repr__()
if __name__=='__main__':
	import qshot_main
	import _qshot_core as core
	QtCore, QtGui, Qt, qapp = core._init_qt()
	qshot_main.qshot_main()
	sys.exit(qapp.exec_())