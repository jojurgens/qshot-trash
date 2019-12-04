__all__ = ['ErrorLogger', 'catch_errors', 'swallow', 'RAISE_HELL',
           'get_rollbar', 'get_page_module', 'compatibility',
           'extract_thumbnail']

import os, sys
import warnings
import traceback
import qshot
import qshot.lib.error_reporting
import qshot.loggers2

_PRINT_ERRORS = True
_DIE_ON_ALL        = qshot.USERNAME == 'jo'
_DIE_DONT_SWALLOW  = qshot.USERNAME == 'jo'
_DIE_ON_RAISE_HELL = qshot.USERNAME == 'jo'

class Environment(object):
	_original_env = os.environ.data.copy()
	_original_syspath = sys.path[:]

	@classmethod
	def get(cls, env_name, projectname, very_stupid_maya_qshot_hack=False, **kwargs):
		import time
		tm = time.time()
		try:
			import studio
		except ImportError:
			import sys
			sys.path.append(r'S:\pipeline\qscripts\studio\studio-dev')
			import studio

		env = studio.Environment(env_name, projectname, **kwargs)
		env.set_envs(set_sys_path=True, check_exists=True, echo=False,
		             very_stupid_maya_qshot_hack=very_stupid_maya_qshot_hack)
		print('Did studio in {:.2f} sec'.format(time.time()-tm))
		return env

	@classmethod
	def restore(cls):
		os.environ.data.clear()
		os.environ.data.update(cls._original_env)
		sys.path = cls._original_syspath

if __name__=='__main__':
	studio_env('sabeltann')

def extract_thumbnail(*args, **kwargs): # backwards compatibility
	from qshot.thumbnail import extract_thumbnail
	return extract_thumbnail(*args, **kwargs)

class ErrorLogger(object):
	"""
	**Rollbar** is an online error tracking tool that Qvisten currently has a
	subscription to. We can use this to log errors and messages from any
	program. Support for other error trackers may be added in the future.

	All errors that occur in Qshot (when not running inside Maya, Nuke or
	similar) are logged automatically. For other systems, we need to decide
	which functions to track errors on.

	"""
	# TODO: Dont use classmethods on ErrorLogger class - should always be an
	# instance so we can set environment
	_rollbar = None
	_original_sys_stdout = None
	_original_sys_stderr = None
	environment = ''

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
		import qshot
		if cls._rollbar:
			warnings.warn('Rollbar already inited')
			return

		if qshot.ROOT_EXTERNAL not in sys.path:
			sys.path.append(qshot.ROOT_EXTERNAL) # sys.path append allowed here

		import rollbar
		if cls.environment:
			version = cls.environment
		else:
			version = qshot.__version__
			if not version[-1].isdigit():
				version = version[:-1]
		rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', version)
		cls._rollbar = rollbar

	def attach_rollbar(self, swallow_stdout=False):
		if self._rollbar is False:
			raise RuntimeError("Rollbar wasn't inited correctly")
		if self.__class__._original_sys_stdout:
			raise RuntimeError('Rollbar already attached')

		if swallow_stdout:
			# FIXME: No point to this happening here, should probably remove
			import qshot.lib.debug as debug
			debug.swallow_stdout()

		sys.excepthook = lambda *x: self.report_exception(x, print_=True)


	def report_exception(self, exc_info=None, extra_data=None,
	                     request=None, payload_data=None, level=None,
	                     print_=_PRINT_ERRORS, ignore_if_attached=False):
		"""
		Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

		https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L392

		exc_info: optional, should be the result of calling sys.exc_info(). If omitted, sys.exc_info() will be called here.
		request: optional, a WebOb or Werkzeug-based request object.
		extra_data: optional, will be included in the 'custom' section of the payload
		payload_data: optional, dict that will override values in the final payload
					  (e.g. 'level' or 'fingerprint')
		kw: provided for legacy purposes; unused.

        Args:
            exc_info (str): Optional, should be the result of calling sys.exc_info().
        	    If omitted, sys.exc_info() will be called here.
            request (object): Optional, a WebOb or Werkzeug-based request object.
            extra_data (dict): Optional, will be included in the 'custom' section of the payload
            payload_data (dict): Optional, dict that will override values in the final payload
                (e.g. 'level' or 'fingerprint')
        ::

		    logger = ErrorLogger('Test')
		    try:
		        do_something()
		    except:
		        logger.report_exception()

		Or, using original Rollbar module: ::

		    rollbar.init(access_token='YOUR_PROJECT_ACCESS_TOKEN')
		    try:
		        do_something()
		    except:
		        rollbar.report_exc_info(sys.exc_info(), request, {'foo': 'bar'}, {'level': 'warning'})
	    """
		if ignore_if_attached and self._original_sys_stderr is not None:
			return
		if print_:
			_print_error('ErrorLogger.report_rollbar_exception', exc_info)

		extra_data = self._get_extra_data(extra_data)

		instance = self.rollbar
		result = instance.report_exc_info(exc_info, extra_data=extra_data)
		return result
	report_rollbar_exception = report_exception


	def report_message(self, message, level='info', extra_data=None,
	                   request=None, payload_data=None):
		"""
		Reports an arbitrary string message to Rollbar.

		https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420

        Args:
           message (str): the string body of the message
           level (str): level to report at. One of: 'critical', 'error', 'warning', 'info', 'debug'
           request: Optional, the request object for the context of the message
           extra_data: Optional, dictionary of params to include with the message. 'body' is reserved.
           payload_data: Optional, param names to pass in the 'data' level of the payload; overrides defaults.
        ::

           logger = ErrorLogger('Test')
           logger.report_message('Hey there, Boogie Bear', level='info')
		"""
		extra_data = self._get_extra_data(extra_data)

		from qshot.lib.debug import simple_traceback
		extra_data['x-traceback'] = '\n'.join(simple_traceback())
        #
		#payload_data = extra_data.copy()
		#extra_data = dict(('ed:'+k,v) for k,v in extra_data.items())
		#payload_data = dict(('pl:'+k,v) for k,v in payload_data.items())

		instance = self.rollbar
		result = instance.report_message(message, level, request, extra_data, payload_data)
		return result
	report_rollbar_message = report_message

	def _get_extra_data(self, extra_data):
		extra_data = extra_data or {}

		if 'maya' in sys.executable.lower():
			import pymel.all as p
			try:
				from qscripts import __version__
			except ImportError:
				__version__ = 'NA'
			data = {'maya_scene': p.sceneName(),
					'qscripts_version': __version__}

		import qshot
		env = qshot.get_environment()
		extra_data = dict((k,env[k]) for k in ('qshot_version', 'username',
	                                           'python_version'))
		extra_data['uptime'] = env['uptime_pretty']
		##extra_data['qshot_version'] = extra_data.pop('qshot_version')
		extra_data['started'] = env['started'].strftime('%Y-%m-%d %H.%M.%S')
		return extra_data


class DebugHelpers(object):
	"""Bunch of helper methods to add RollBar reporting and some useful buttons to a widget"""
	def __init__(self, *args, **kwargs):
		import qshot.lib.debug
		self._module = qshot.lib.debug # such a lazxy import

	def show_logwindow(self, *x):
		import qshot.loggers2
		from qshot import constants as c
		c.CMD_SHOW_LOGWINDOW # ide helper
		qshot.loggers2.showWindow()

	def wing_debug(self, *x): # deprecate?
		self._module.wing()

	def build_reload_button(self, parent, layout): # deprecate?
		return self._module.build_reload_button(parent, layout)

	def build_wing_button(self, parent, layout): # deprecate?
		return self._module.build_wing_button(parent, layout)

	def build_logwindow_button(self, parent, layout): # deprecate?
		return self._module.build_logwindow_button(parent, layout)

	def reload_scripts(self, *x): # deprecate?
		self._module.reload_scripts()

	def add_errorlogger(self, which='rollbar', attach=False,
	                    swallow_stdout=False, **kwargs):
		errorlogger = ErrorLogger(**kwargs)
		if attach:
			errorlogger.attach_rollbar(swallow_stdout=swallow_stdout)
		elif swallow_stdout:
			import qshot
			raise qshot.exc.ArgumentError("'swallow_stdout' can't be True when 'attach' is False")
		return errorlogger

def catch_errors(func):
	""" ::

	   import qshot

	   @qshot.catch_errors
	   def miserable_failure():
	      raise ArithmeticError('oh no')
	   miserable_failure()
	"""
	def catch_errors_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			if _DIE_ON_ALL:
				raise type(e), e, sys.exc_info()[2]
			elif _PRINT_ERRORS:
				_print_error('catch_errors')
			return
		return res
	return catch_errors_wrapper

def swallow(func):
	def swallow_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			if _DIE_DONT_SWALLOW:
				raise type(e), e, sys.exc_info()[2]
			elif _PRINT_ERRORS:
				_print_error('catch_errors')
			return
		return res
	return swallow_wrapper

_raise_hell_logger = None
def RAISE_HELL(message, force=False, exception_class=None, echo=False):
	"""
	Raise an exception when running in dev mode (from qshot-dev folder).
	Otherwise, just keep on truckin'. This is mainly to catch none-critical
	errors, for example Qshot 2 trash that should be be removed."""
	if _DIE_ON_RAISE_HELL or force:
		if exception_class is None:
			from exceptions import DebugError as exception_class
		raise exception_class(message)
	else:
		##global _raise_hell_logger
		##if _raise_hell_logger is None:
		##	_raise_hell_logger = qshot.loggers2.getLogger('qshot.RAISE_HELL')
		##_raise_hell_logger._log(qshot.loggers2.error, 'Debug error: '+message, None)
        ##
		##errlogger = ErrorLogger()
		##errlogger.report_message('Warning: '+message, level='warning')

		if echo:
			print('Debug error: '+message)

def get_rollbar():
	# this uses a DIFFERENT RollBar wrapper class. How stupid
	#from support import ErrorLogger
	return ErrorLogger.rollbar

_MODULES = {}
def get_page_module(page_type, projectname, what, default=None, modules=None):
	import qshot
	# C:\Python27\Lib\site-packages\numpy\_import_tools.py
	import os
	if modules and what in modules:
		return modules[what]
	import imp
	page_type = page_type.lower()
	if page_type=='mytasks':
		page_type = 'task'
	elif page_type=='playitem':
		# Some tricky hacking here - the PlayList and CutList pages display
		# Play/CutLists in sidebar, but the grid contents are Play/CutItems.
		# All very silly, I\m afraid
		page_type = 'playlist'
	elif page_type=='cutitem':
		page_type = 'cutlist'
	#elif page_type in ('editorial', 'playitem'):
	#	page_type = 'playlist' # PlayList/PlayItem hack #93810

	# Look in qshot/projects/gui for an override module.
	# This is only on a page by page basis at this point; for example, we can
	# have a file named asset_entitytab in order to override the EntityTabs on
	# the asset page; but we can't override the EntityTabs for every page in the
	# current project
	project_override_dir = (qshot.ROOT + '/projects/%s/gui' % projectname)
	module_name = '%s_%s' % (page_type, what)
	if qshot.Path(project_override_dir, module_name+'.py').exists():
		key = '%s-%s' % (projectname, module_name)
		if key in _MODULES:
			return _MODULES[key]
		module = imp.load_module(module_name,
		                         *imp.find_module(module_name, [project_override_dir]))
		_MODULES['%s-%s' % (projectname, module_name)] = module
		return module
	module = None
	shitdir = qshot.ROOT + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (shitdir, page_type, what)

	# Eh.. tried changing repr to . separator instead of /
	##module_name = ROOT_PACKAGE.split('qshot')[-1].replace('/','.').replace('\\','.')
	##module_name = 'qshot%s.%s_%s' % (module_name, page_type, what)

	module_name = shitdir.split('qshot')[-1]#.replace('/','-').replace('\\','-')
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in _MODULES:
		module = _MODULES[module_name]
	elif os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [shitdir]))
		_MODULES[module_name] = module
	if not module:
		return default
	return module

def _print_error(prefix, exc_info=None):
	if exc_info is None:
		exc_info = sys.exc_info()

	trace_text = qshot.lib.error_reporting.simple_traceback(exc_info[2])
	print('{sep}\nError caught by `{prefix}`:\nTraceback: {trace}\n{err}\n{sep}'
	      .format(sep = ('# ' + '-'*100),
	              err = exc_info[1],
	              prefix = prefix,
	              trace = ('# %s' % '\n# '.join(trace_text))))


class _Compatibility(object):
	def copy_data(self, entity):
		"""Extracts a copy of the __dict__ on an Entity instance, or just copies it
		if given entity is a dict already"""
		try:
			return entity.__dict__.copy()
		except:
			return entity.copy()

	def entity_dict(self, entity):
		if isinstance(entity, dict):
			return entity
		return entity.copy_data()

compatibility = _Compatibility()


if __name__=='__main__':
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.qt.qtwidgets as qtw
	import qshot.icons2 as qicons
	qapp = QtGui.QApplication([])

	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)

	helpers = DebugHelpers()
	helpers.build_wing_button(mainWidget, layout)
	helpers.build_reload_button(mainWidget, layout)
	helpers.build_logwindow_button(mainWidget, layout)
	helpers.add_errorlogger(attach=True)


	qtw.PushButton(mainWidget, flat=True, fixedSize=(30, 16),
	               icon = qicons.actions.undo_grey_16.getQIcon(),
	               clicked = lambda: parent.note_signal.emit('restart_app', {}),
	               APPX = dbw.appx)
	lay.addWidget(dbw.button_restart)


	mainWidget.show()
	qapp.exec_()