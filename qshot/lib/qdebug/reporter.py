from __future__ import print_function, absolute_import
__all__ = ['Reporter', 'report_exception', 'report_message', 'import_rollbar']

import os, sys
import warnings
from . import config
from . import helpers

_PRINT_ERRORS = True
try:
	import _qshot_bootstrap
	_IS_NUKE = _qshot_bootstrap._IS_NUKE
except ImportError:
	_IS_NUKE = 'nuke' in sys.executable.lower()


class Reporter(object):
	"""
	**Rollbar** is an online error tracking tool that can be used to log errors
	and messages from any program.

	All errors that occur in Qshot (when not running inside Maya, Nuke or
	similar) are logged automatically. For other systems, we need to decide
	which functions to track errors on.

	Support for other error trackers may be added in the future.
	"""
	_rollbar = None
	_original_sys_stdout = None
	_original_sys_stderr = None
	_current_project = ''
	_inited = 0

	def __init__(self, project='', environment=''):
		self.project = project or config.get_project()
		if self.project != Reporter._current_project:
			Reporter._current_project = self.project
			self._rollbar_module = None
		self.environment = environment or config.get_environment(self.project)
		self.access_token = config.ROLLBAR_TOKENS[self.project]
		self._rollbar_module = None

	@property
	def rollbar(self):
		if not self._rollbar_module:
			# Import rollbar from the qdebug/vendor folder.
			# This is a slightly customized version of the default RollBar package
			reload_rollbar = Reporter._inited > 0
			#if reload_rollbar:
			#	self.
			rollbar = import_rollbar(reload_rollbar)

			#project = config.get_project()
			#environment = config.get_environment()
			#access_token = config.ROLLBAR_TOKENS[project]
			rollbar.init(self.access_token, self.environment)
			self._rollbar_module = rollbar
			Reporter._inited += 1
		return self._rollbar_module

	def attach_rollbar(self):
		##if self._rollbar_module is False:
		##	raise RuntimeError("Rollbar wasn't inited correctly")
		##if sys.excepthook is not self.report_exception:
		##	raise RuntimeError('Rollbar already attached')
		sys.excepthook = lambda *x: self.report_exception(x, print_=True)

	def report_exception(self, exc_info=None, extra_data=None,
                         request=None, payload_data=None, level=None,
                         print_=_PRINT_ERRORS, ignore_if_attached=False,
						 raise_exception = False):
		"""
        Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

        https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L392

        Args:
            exc_info (str): Optional, should be the result of calling sys.exc_info().
                If omitted, sys.exc_info() will be called here.
            request (object): Optional, a WebOb or Werkzeug-based request object.
            extra_data (dict): Optional, will be included in the 'custom' section of the payload
            payload_data (dict): Optional, dict that will override values in the final payload
                (e.g. 'level' or 'fingerprint')

        ::

            logger = Reporter('Test')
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
		if os.getenv('RUNNING_UNITTEST'):
			return
		if _IS_NUKE:
			raise RuntimeError('Rollbar not supported in Foundry Puke')
		if ignore_if_attached and self._original_sys_stderr is not None:
			return
		if print_:
			_print_error('Reporter.report_rollbar_exception', exc_info)

		payload_data = self._get_extra_data(payload_data) # or should it be extra_data?
		##extra_data = dict(('ed:'+k,v) for k,v in payload_data.items())
		##payload_data = dict(('pl:'+k,v) for k,v in payload_data.items())

		instance = self.rollbar
		result = instance.report_exc_info(exc_info, request, extra_data,
										  payload_data, level)
		return result

	def get_payload(self, *args, **kwargs):
		"""
		Get the data that will be sent to Rollbar, without actually submitting the message.
		"""
		instance = self.rollbar
		payload_function = self.rollbar.send_payload

		self.rollbar.send_payload = lambda *x: x

		data = instance.report_exc_info(*args, **kwargs)
		self.rollbar.send_payload = payload_function
		return data

	def report_message(self, message, level='info', extra_data=None,
                       request=None, payload_data=None):
		"""
		Reports an arbitrary string message to Rollbar.

		https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420
		::

		    logger = Reporter('Test')
		    logger.report_message('Hey there, Boogie Bear', level='info')
		"""
		if os.getenv('RUNNING_UNITTEST'):
			return
		if _IS_NUKE:
			raise RuntimeError('Rollbar not supported in Foundry Puke')

		payload_data = self._get_extra_data(payload_data) # or should it be extra_data?

		# This just looks messy in RollBar web page
		##from . mport simple_traceback
		##extra_data = extra_data or {}
		##extra_data['x-traceback'] = '\n'.join(simple_traceback())

		instance = self.rollbar
		result = self.rollbar.report_message(message, level, request, extra_data, payload_data)
		return result

	def _get_extra_data(self, extra_data):
		extra_data = extra_data or {}
		if 'maya' in sys.executable.lower():
			import pymel.all as p
			qscripts_version, studio_version = 'NA', 'NA'
			try:
				from qscripts import __version__ as qscripts_version
				from studio import __version__ as studio_version
			except ImportError:
				__version__ = 'NA'
			extra_data.update({
			    'maya_scene': p.sceneName(),
			    'qscripts_version': __version__
			})
		##import qshot
		##env = qshot.get_environment()
		##extra_data = dict((k,env[k]) for k in ('qshot_version', 'username',
		##                                       'python_version'))
		##extra_data['uptime'] = env['uptime_pretty']
		####extra_data['qshot_version'] = extra_data.pop('qshot_version')
		##extra_data['started'] = env['started'].strftime('%Y-%m-%d %H.%M.%S')
		return extra_data

def report_message(message, level='info', project='', extra_data=None,
                   request=None, payload_data=None):
	"""
	Reports an arbitrary string message to Rollbar.

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420
	"""
	if _IS_NUKE:
		_no_rollbar_fallback(exc_info)
	else:
		args = locals().copy(); del args['project']
		return Reporter(project).report_message(**args)

def report_exception(exc_info=None, project='', extra_data=None,
                     request=None, payload_data=None, level=None,
					 print_=_PRINT_ERRORS):
	"""
	Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L392
	"""
	if _IS_NUKE:
		_no_rollbar_fallback(exc_info)
	else:
		args = locals().copy(); del args['project']
		return Reporter(project).report_exception(**args)

def _print_error(prefix, exc_info=None, function_with_wrongness=None):
	if exc_info is None:
		exc_info = sys.exc_info()

	# FixMe: filter out "qdebug/error_handling", qdebug/reporter.py from simple_traceback
	trace_text = helpers.simple_traceback()
	sep = ('# ' + '-'*100)
	text = [u'{sep}\nError caught by `{prefix}`:'.format(**locals()),
			('  %s' % '\n  '.join(trace_text))]
	if function_with_wrongness:
		text.append(u'Exception raised by `%s`:'
					% repr(function_with_wrongness).split(' at ')[0]+'>')
	text.append(repr(exc_info[1]))
	text.append(sep)
	print((u'\n'.join(text)))


def import_rollbar(reload_module=False):
	try:
		import six, requests
	except ImportError:
		sys.path.append(r'S:\pipeline\qscripts\vendor3\rollbar')
		import six, requests

	rootdir = os.path.dirname(os.path.dirname(__file__))
	rollbar_dir = os.path.normpath(rootdir + '/vendor')
	if rollbar_dir not in sys.path:
		sys.path.append(rollbar_dir)
	import rollbar
	if reload_module:
		reload(rollbar)
	return rollbar

def _no_rollbar_fallback(thing=None):
	"""
	Alternative to calls to Reporter.report_exception() and
	Reporter.report_message() when RollBar isn't available."""
	if isinstance(thing, basestring):
		print('RollBar message: %s' % thing)
	else:
		exc_info = sys.exc_info()
		raise exc_info[0], exc_info[1], exc_info[2]
