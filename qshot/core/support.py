from __future__ import print_function
from __future__ import absolute_import
import qsix

__all__ = ['catch_errors', 'swallow', 'RAISE_HELL', 'deprecation_warning',
           'report_exception', 'report_message', 'get_page_module', 'compatibility',
           'extract_thumbnail']
import os, sys
import warnings
import traceback
import _qshot_bootstrap
from qshot.lib import qdebug
import qshot
from qshot import Path
from qshot import loggers
import qshot.constants as c

_PRINT_ERRORS      = True
_DIE_ON_ALL        = qshot.USERNAME  in ('jo', 'jo.jurgens')
_DIE_DONT_SWALLOW  = qshot.USERNAME  in ('jo', 'jo.jurgens')
_DIE_ON_RAISE_HELL = qshot.USERNAME  in ('jo', 'jo.jurgens') and not os.getenv('RUNNING_UNITTEST')

class Environment(object):
	_original_env = os.environ.data.copy()
	_original_syspath = sys.path[:]

	@classmethod
	def get(cls, env_name, projectname, very_stupid_maya_qshot_hack=False, **kwargs):
		import time
		tm = time.time()

		# Look for studio arguments in sys.argvs
		studio_path, kwargs = cls._parse_sys_argv(kwargs)

		if projectname=='knutsen2':
			sys.path.insert(0, r'S:\pipeline\qscripts\studio\studio-2.4')
			import studio
			if '2.4' not in str(studio):
				raise ImportError('A different version of the submit scripts has already been used.'
				                  '\nPlease restart QShot, then go straight to Knutsen and submit the cache jobs')
		elif studio_path:
			sys.path.insert(0, studio_path)
			try:
				import studio
			except ImportError:
				raise ImportError('Failed to import the version of studio defined in command line args')
			sys.path.pop(0)
		else:
			try:
				import studio
			except ImportError:
				sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')
				import studio

		env = studio.Environment(env_name, projectname, **kwargs)
		env.set_envs(set_sys_path=True, check_exists=True, echo=False,
		             very_stupid_maya_qshot_hack=very_stupid_maya_qshot_hack)
		print('Did studio in {:.2f} sec'.format(time.time()-tm))
		return env

	@classmethod
	def _parse_sys_argv(cls, kwargs):
		# # SYS.ARGV DISABLED! @93483027u
		# Need to figure out way of dealing with unknown args. Using parser.parse_known_args()
		# fails when flag starts with -h. Using dirty sys.argv parsing hack for now
		# (qshot.lib.helpers.extract_sys_argv() doesn't work)

		studio_args = {}
		studio_path = sys.argv[sys.argv.index('-studio')+1] if '-studio' in sys.argv else ''

		if '-studio_args' in sys.argv:
			studio_args_str = sys.argv[sys.argv.index('-studio_args')+1]
			if studio_args_str:
				from itertools import izip
				def pairwise(iterable):
					a = iter(iterable)
					return izip(a, a)
				for flag, value in pairwise(studio_args_str.split(' ')):
					#print('%s = %s' % (flag.replace('-', ''), value))
					studio_args[flag.replace('-', '')] = value

			for k, v in qsix.viewitems(studio_args):
				if k not in kwargs:
					kwargs[k] = v
		return studio_path, kwargs

	@classmethod
	def restore(cls):
		os.environ.data.clear()
		os.environ.data.update(cls._original_env)
		sys.path = cls._original_syspath

class Environment2(object):
	"""The first version of the Environment class is used by the QCache submitter.
	Here we have a slightly simpler version"""
	_original_env = os.environ.data.copy()
	_original_syspath = sys.path[:]

	def __init__(self, action, projectname, **kwargs):
		self.action = action
		self.projectname = projectname
		self._args = kwargs
		self.env = None

	def __enter__(self):
		self.setup()

	def __exit__(self, *x):
		self.restore()

	def setup(self):
		try:
			import studio
		except ImportError:
			# buaaarggghh
			sys.path.append(r'S:\pipeline\qscripts\studio\studio-master')
			import studio

		self.env = studio.Environment(self.action, self.projectname, **self._args)
		self.env.set_envs(set_sys_path=True, check_exists=True, echo=False,
		             very_stupid_maya_qshot_hack=False)
		return self.env

	@classmethod
	def restore(cls):
		os.environ.data.clear()
		os.environ.data.update(cls._original_env)
		sys.path = cls._original_syspath


def extract_thumbnail(*args, **kwargs): # backwards compatibility
	from qshot.thumbnail import extract_thumbnail
	return extract_thumbnail(*args, **kwargs)

class DebugHelpers(object):
	"""Bunch of helper methods to add RollBar reporting and some useful buttons to a widget"""
	def __init__(self, *args, **kwargs):
		import qshot.lib.debug
		self._module = qshot.lib.debug # such a lazxy import

	def show_logwindow(self, *x):
		import qshot.lib.debug
		from qshot import constants as c
		c.CMD_SHOW_LOGWINDOW # ide helper
		qshot.lib.debug.show_logwindow()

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

	def add_errorlogger(self, which='rollbar', attach=False):
		if _qshot_bootstrap._IS_NUKE:
			raise Exception('RollBar cannot be used with Nuke')
		errorlogger = qdebug.Reporter('qshot')
		if attach:
			errorlogger.attach_rollbar()
		return errorlogger

def wing():
	import qshot.lib.debug
	qshot.lib.debug.wing()

def refresh():
	import qshot.lib.debug
	qshot.lib.debug.reload_scripts()


def report_message(message, level='info', extra_data=None,
                   request=None, payload_data=None):
	"""
	Reports an arbitrary string message to Rollbar.

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420
	"""
	if _qshot_bootstrap._IS_NUKE:
		qdebug._no_rollbar_fallback(message)
	else:
		args = locals().copy()
		qdebug.Reporter('qshot').report_message(**args)

def report_exception(exc_info=None, extra_data=None,
                     request=None, payload_data=None, level=None):
	"""
	Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L392
	"""
	if _qshot_bootstrap._IS_NUKE:
		from qshot.lib.qdebug.reporter import _no_rollbar_fallback
		_no_rollbar_fallback(message)
	else:
		args = locals().copy()
		qdebug.Reporter('qshot').report_exception(**args)


def _print_error(prefix, exc_info=None):
	if exc_info is None:
		exc_info = sys.exc_info()
	trace_text = qdebug.simple_traceback(exc_info[2])
	print('{sep}\nError caught by `{prefix}`:\nTraceback: {trace}\n{err}\n{sep}'
	      .format(sep = ('# ' + '-'*100),
	              err = exc_info[1],
	              prefix = prefix,
	              trace = ('# %s' % '\n# '.join(trace_text))))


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
				qdebug.print_error('catch_errors')
			# FixMe: RollBar reporting
			# Careful - we may get thousands of errors - deal with this later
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
				print(u'Swallowed error % ' % repr(err))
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
			from .exceptions import DebugError as exception_class
		raise exception_class(message)
	else:
		##global _raise_hell_logger
		##if _raise_hell_logger is None:
		##	_raise_hell_logger = loggers.getLogger('qshot.RAISE_HELL')
		##_raise_hell_logger._log(loggers.error, 'Debug error: '+message, None)
		# FixMe: RollBar reporting
		# Careful - we may get thousands of errors - deal with this later

		if echo:
			print('Debug error: '+message)

def deprecation_warning(message, force=False, echo=False):
	if _DIE_ON_RAISE_HELL or force:
		raise DeprecationWarning(message)
	else:
		print('DEPRECATION WARNING: %s' % message)

_MODULES = {}
def get_page_module(page_type, projectname, what, default=None): #, modules=None):
	import qshot
	import os, imp
	# PageGrid and EntityPage_Gui+_This seems to be classes. Confusing Renaming argument to entity_grid and deprecating this
##	if modules:

##	if modules and what in modules:
##		return modules[what]

	page_type, what = page_type.lower(), what.lower()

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
	if Path(project_override_dir, module_name+'.py').exists():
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

	# @import_error_wtf
	# Module name must use '/' instead of '.' - otherwise we get some strange
	# errors when importing the same modules with standard Python `import`
	module_name = shitdir.split('qshot')[-1]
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

STORAGE = 'S:/pipeline/qshot_storage2'

def storage(what=''):
	what = what or ''
	if qshot.database_config.test_db:
		storage = 'c:/qvisten_pipeline/qshot_storage'
	elif 'elias' in what:
		storage = STORAGE+'/animando'
	elif any in ([x in what for x in ('kongsberg_dc', 'kongsberg_ics', 'kongsberg_kda',
	                                  'kongsberg_protector', 'kongsberg_uae')]):
		storage = 'R:/kongsberg/qshot_storage'
	else:
		storage = STORAGE

	if what in ('placeholders', 'project_banners', 'filetypes'):
		return Path(STORAGE + '/misc/' + what)
	return Path(storage)


def PRINT(text, error_text='', flush=False, what='', dev=False):
	if dev and not qshot.DEV2022:
		return
	if what:
		what # breakpoint 2018-04-03

	##if debug.PRINTING.get(what) is False:
	##	return
	if isinstance(error_text, bool):
		print('qshot.PRINT error_text is bool')
		flush = error_text
		error_text = ''
	if 'pythonw' in sys.executable:
		# We may get `IOError: [Errno 9] Bad file descriptor` when running with
		# pythonw - particularly if we call sys.stdout.flush(). At least this seems
		# to happen every now and then when starting a pyw file with os.startfile
		return
	try:
		print(text)
	except UnicodeEncodeError:
		# TODO: do something better here
		try:
			print(text.__repr__())
		except:
			if error_text:
				print(error_text)
			else:
				fuckthis = []
				for x in text:
					fuckthis.append(str(x))
				try:
					print(''.join(fuckthis))
				except:
					print('unicode error')
	if flush:
		try:
			_sys.stdout.flush()
		except Exception as err:
			print('Print error: ' + err.message)

def _entity_hash(entities, update_entity=True, include_projectname=True,
                 include_name=True, minimal=False, extra_columns=None):
	if not entities:
		return entities

	return_one = False
	if not isinstance(entities, (list,tuple)):
		entities = [entities]
		return_one = True

	hashes = []
	for entity in entities:
		entity_type = entity['entity_type']
		data = entity if isinstance(entity, dict) else entity.__dict__
		if '_HASH' in data and not extra_columns:
			hashes.append(entity['_HASH'])
		else:
			if hasattr(entity, '__tablename__'):
				etype = getattr(entity, '__tablename__')
				#name = getattr(entity, 'name')
			else:
				etype = entity[c.ENTITY_TYPE]
				#name = entity.get('name')

			ent_id = entity['id']
			hush = {
			    c.HASH_TYPE: etype,
			    'code': entity['code'],
			    'id': None if ent_id is None else int(ent_id)
			}
			if 'name' in data and include_name and entity_type!='Slate':
				hush['name'] = data['name']

			if include_projectname and 'projectname' in data:
				hush['projectname'] = data['projectname']

			if entity_type=='User':
				hush['shortname'] = data['shortname']
				hush['fm'] = data.get('fm')

			if entity_type=='Project':
				hush['fm'] = data.get('fm')

			if update_entity and '_HASH' not in data and not extra_columns:
				entity['_HASH'] = hush

			if extra_columns:
				for k in extra_columns:
					hush[k] = entity[k]
			hashes.append(hush)

	if minimal:
		for i, woof in enumerate(hashes):
			hashes[i] = {'type': woof['entity_type'], 'id': woof['id']}

	if return_one:
		return hashes[0]
	return hashes

_NO_VALUE = -666.12345 # sometimes we want to use None, '' or 0; so test against this

class _NULL(object):
	def __bool__(self):
		return False
	__nonzero__ = __bool__ # py3 - do we need the old one?
	def __repr__(self):
		return '<NULL>'
	def __getstate__(self):
		return None
	def __setstate__(self):
		return NULL
NULL = _NULL()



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
		qshot.RAISE_HELL('Not a dict')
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