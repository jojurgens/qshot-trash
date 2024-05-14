from __future__ import print_function, absolute_import
import os, sys
import six
import traceback
import logging

try:
	from .qsix import reload, basestring
	from . import config
	from .helpers import simple_traceback
except:
	import sys
	sys.path.append('/Users/jojurgens/Documents/GitHub/qshot')
	from qshot.qsix import reload, basestring
	from qshot.lib.qdebug import config
	from qshot.lib.qdebug.helpers import simple_traceback

__all__ = ['Reporter', 'report_exception', 'report_message', 'import_rollbar']


_PRINT_ERRORS = True
_LOG = logging.getLogger(__name__)

# Store the last part of traceback in REPORTED, so that we can avoid
# hammering RollBar with the same error thoudands of times within the
# same session
REPORTED = {}

ENABLE = True

_IS_NUKE = 'nuke' in sys.executable.lower()
if _IS_NUKE:
	ENABLE = False
elif 'qshot' in __file__:
	# Let qshot decide when running the qdebug versionb that's embedded in QShot
	try:
		from _qshot_bootstrap import ERRORLOGGER
		ENABLE = ERRORLOGGER
	except:
		ENABLE = sys.platform != 'darwin'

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

	def __repr__(self):
		return '<%s `%s/%s` at %s>' % (
			self.__class__.__name__,
			self.project,
			self.environment,
			hex(id(self)),
		)

	@property
	def rollbar(self):
		if not self._rollbar_module:
			# Import rollbar from the qdebug/vendor folder. This is a slightly
			# customized version of the default RollBar package. We're using a
			# fairly old version of RollBar actually - probably doesn't matter
			reload_rollbar = Reporter._inited > 0
			rollbar = import_rollbar(reload_rollbar)
			rollbar.init(self.access_token, self.environment)
			self._rollbar_module = rollbar
			Reporter._inited += 1
		return self._rollbar_module

	def attach_rollbar(self, raise_exceptions=False):
		if not ENABLE:
			print('Rollbar disabled, abort attaching')
		sys.excepthook = lambda *x: self.report_exception(
			x, print_=True, raise_exception=raise_exceptions
		)

	def report_exception(self,
                         exc_info = None, # type: None | tuple # sys.exc_info()
                         extra_data = None, # type: dict | None
                         request = None, # type: dict | None
                         payload_data = None, # type: dict | None
                         level = '',
                         print_ = _PRINT_ERRORS,
                         ignore_if_attached = False,
                         raise_exception = False,
						 logger = None,
                         force = False):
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
		if not ENABLE and not force:
			_no_rollbar_fallback(exc_info)
			return
		if ignore_if_attached and self._original_sys_stderr is not None:
			return
		if exc_info is None:
			exc_info = sys.exc_info()

		#if print_:
		#	from .error_handling import print_error
		#	#from .format_traceback import format_traceback
		#	#print('\n'.join(format_traceback(exc_info[1], show_locals=True)))
		#	print_error('Reporter.report_rollbar_exception', exc_info)
		dick_tracy = traceback.format_exception(*exc_info)
		if print_:
			print(
				'{0}\nCaught exception:\n{1}'.format(
					'.'*100, '\n'.join(dick_tracy[2:])
			))
		#W_LOG.error(
		#W	'Caught exception: %s\n# %s' % (dick_tracy[-1], '\n# '.join(dick_tracy[2:-1]))
		#W)
		_LOG.error(
			'Caught exception: %s # %s' % (
				dick_tracy[-1], ' # '.join(simple_traceback()))
		)

		# Store the last part of traceback in _REPORTED, so that we can avoid
		# hammering RollBar with the same error thousands of times within the
		# same session. This can be a problem at times, particularly with QT delegates
		tb = [x for x in traceback.extract_stack()
			  if 'wing' not in x[0].lower()
			  and x[2] not in ('report_message', 'catch_errors_wrapper')]
		key = (
			'{file} - {line}: {error}'
			.format(file=tb[-1][0], line=tb[-1][1],
					error=repr(exc_info[1]))
		)
		REPORTED.setdefault(key, 0)
		if REPORTED[key] > config.ROLLBAR_MAX_REPORTS and not force:
			if print_:
				print(
					'Too many occurrences (%i) of this error in current session.'
					' It will not be reported to the errorlogging system' % REPORTED[key]
				)
				print('.'*100)
			return

		if print_:
			print('.'*100)
		REPORTED[key] += 1

		payload_data = self._get_extra_data(payload_data) # or should it be extra_data?

		instance = self.rollbar
		result = instance.report_exc_info(
			exc_info, request, extra_data, payload_data, level
		)

		if raise_exception:
			six.reraise(*exc_info)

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
                       request=None, payload_data=None, force=False):
		"""
		Reports an arbitrary string message to Rollbar.

		https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420
		::

		    logger = Reporter('Test')
		    logger.report_message('Hey there, Boogie Bear', level='info')
		"""

		if os.getenv('RUNNING_UNITTEST'):
			return
		if not ENABLE and not force:
			_no_rollbar_fallback(message)

		payload_data = self._get_extra_data(payload_data) # or should it be extra_data?
		return self.rollbar.report_message(message, level, request, extra_data, payload_data)

	def _get_extra_data(self, extra_data):
		try:
			import qshot
			extra_data = extra_data or {}
			extra_data.update({
				'_QSHOT': qshot.__version__,
				'_SESSION': qshot._SESSION_NAME,
				'_USER': qshot.USERNAME,
				'_PYTHON': sys.version.split(' ')[0]
			})
			if 'maya' in sys.executable.lower():
				import pymel.all as p
				qscripts_version, studio_version = 'NA', 'NA'
				try:
					from qscripts import __version__ as qscripts_version
					from studio import __version__ as studio_version
				except ImportError:
					qscripts_version = studio_version = 'NA'
				extra_data.update({
					'maya_scene': p.sceneName(),
					'qscripts_version': qscripts_version,
					'studio_version': studio_version,
				})
		except:
			pass
		return extra_data

def report_message(message, # type: str
				   level = 'info',
				   project = '',
				   extra_data = None, # type: dict | None
				   request = None, # type: dict | None
				   payload_data = None, # type: dict | None
				   force = False,
				   project_for_REALZ = ''
			   ):
	"""
	Reports an arbitrary string message to Rollbar.

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420
	"""
	if not ENABLE and not force:
		_no_rollbar_fallback(message)
	else:
		args = locals().copy()
		# We've been deleting the project argument here. I think this is
		# probably in order to have Qshot messages go to `qshot` project even if project
		# is `qscripts`, `qnuke` or something. But it clashes with QCLock, QApi, QSync reporters.
		# Deal with it later
		return Reporter(project=project).report_message(
			message, level, extra_data, request, payload_data, force
		)

def report_exception(
	exc_info = None,        # type: tuple[type, BaseException, TracebackType] | None
	project = '',
	extra_data = None,      # type: dict | None
	request = None,         # type: dict | None
	payload_data = None,    # type: dict | None
	level = None,           # type: str | None
	print_ = _PRINT_ERRORS, # type: bool
	force = False,
	logger = None           # type: logging.Logger | None
	):
	"""
	Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L392
	"""
	exc_info = exc_info or sys.exc_info()
	args = {k: v for k, v in locals().copy().items() if k!='project'}
	if logger:
		import traceback
		message = u'%s ...\n%s' % (
			repr(repr(exc_info[1])),
			'\n'.join(traceback.format_exception(*sys.exc_info()))
		)
		logger._log(logging.WARN, message, None)
		print_ = False

	if not ENABLE and not force:
		if print_:
			_no_rollbar_fallback(exc_info or sys.exc_info())
	else:
		return Reporter(project).report_exception(**args)


def import_rollbar(reload_module=False):
	try:
		try:
			import six
			import requests
		except ImportError:
			if os.name=='nt':
				sys.path.append(r'\\storage.qvisten.no\pipeline\pipeline\qscripts\vendor\python')
			import six, requests

		if 'qshot' not in __file__:
			# Import RollBar from vendor dir. QDebug only. It is imported from
			# qshot/external/rollbar when running inside QShot. The external folder is
			# added to sys.path by _qshot_bootstrap:
			rootdir = os.path.dirname(os.path.dirname(__file__))
			rollbar_dir = os.path.normpath(rootdir + '/vendor')
			if rollbar_dir not in sys.path:
				sys.path.append(rollbar_dir)

		import rollbar
		if reload_module:
			reload(rollbar)
		return rollbar
	except Exception as err:
		print('Importing Rollbar failed: %s' % repr(err))
		global ENABLE
		ENABLE = False
		return FakeRollbar()

_printed_rollbar_disabled_message = None
def _no_rollbar_fallback(thing=None):
	"""
	Alternative to calls to Reporter.report_exception() and
	Reporter.report_message() when RollBar isn't available."""
	global _printed_rollbar_disabled_message
	if not _printed_rollbar_disabled_message:
		print("ERROR REPORTING DISABLED")
		_printed_rollbar_disabled_message = True
	if isinstance(thing, basestring):
		print('RollBar message: %s' % thing)
	else:
		from .error_handling import print_error
		print_error('Reporter.report_rollbar_exception', thing)
	#else:
	#	#import six
	#	#six.reraise(*sys.exc_info())

class FakeRollbar(object):
	"""
	A class that can be used in place of the real RollBar reporter if it has
	failed to be imported for some reason. Having the error logger cause errors
	is kind'a wrong, so we use this as a last resort.

	ToDo. Report errors!
	"""
	_faker = True
	def __init__(self, *args, **kwargs):
		pass

	def fake_function(self, *args, **kwargs):
		if 'houdini' in sys.executable:
			print('Rollbar disabled in Houdini')
		pass

	def __getattr__(self, key):
		return self.fake_function


if __name__=='__main__':
	ENABLE = True
	Reporter().report_message('mac sucks')