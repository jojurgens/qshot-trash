"""
This is the ugoly old legacy app. Don't use it!.
The one you're looking for is in qshot.core.app
"""
# -*- coding: utf-8-*-
from qshot.qsix import basestring, long, reload
import six

__all__ = [
	'Api', 'AppRegistry', 'Application', 'Cache', 'Commands',
	'connect_app2018', 'connect_to_app2', 'connect_app', 'restart_app',
	'get_app_from_parent', 'get_app', 'get_app_strict',
	'DemoApplication'
]

import os, sys
import inspect
import warnings

import _qshot_bootstrap
import qshot
from qshot.lib import qdebug
from qshot import loggers
from . import exceptions as exc
from . import preferences as prefs
from .preferences import CONSTANTS as prefconst

if False:
	import qshot.qt.all as qt

class AppRegistry(object):
	def __init__(self, app):
		self.app = app  # APP OK 2018-10-27

		# FixMe: We've been using both dict and list for keeping track of widgets
		# Not sure which is better - though list is newer. Need to figure this
		# out, but we'll support both for now.
		self.connected_list = []
		self.connected_dict = {}
		self.connected_signals = [] # only used once by QLoad

		# FixMe: Move most of this to DialogManager
		self.things = {'popupThing':None,
		               'screenGrabDialog': [],
		               'qpublish': [],
		               'tags': None, # cache
		               # qshot main gui only
		               'BatchGuiApp':[],
		               'subscribers': {
		                   'tagWidgets': {},
		                   },
		               'import_take': None }
		self.pagewidgets = {'tagListWidget': {}} # tagEditor2 only
		##self.qtwidgets = {} # only used by qshot.qt.qtwidgets
		self.pages = {} # only used by entity_page.Wrapper
		self.subpages = {} # entity_page.Wrapper
		self.styled_widgets = {}
		self.cache = {}

class Application(object):
	_log = loggers.getLogger(__name__+'.Application')
	_classes = {
	    'api': 'Api',
	    'registry': AppRegistry,
	}
	_gui_class = None
	_cls_preferences = prefs.Preferences
	_preference_defaults = {'pref_from_core.App': 'foo'}

	def __init__(self,
	             parent_app = None,
	             parent_widget = None,
	             project = '',
	             errorlogger = '',
	             registry = None,
	             save_settings_on_close=False,
	             overrides = None,
	             id_2018 = None,
	             save_prefs_to_db = False
				 ):
		# = =--=0-0 -0 -09 09 9082389ediwei9we-09 # anchor
		super(Application, self).__init__()
		if id_2018:
			self.id_2018 = id_2018 # ('qshot-3.0', 'QshotWindow')
		elif not hasattr(self.__class__, 'id_2018'):
			raise ArithmeticError('id_2018')
		assert isinstance(self.id_2018, (list, tuple)) and len(self.id_2018)==2
		self.app_id = id_2018
		self.__id__ = id_2018
		self._log.info('Init %s' % self)

		if errorlogger:
			# Attach an errorlogger right away if one is specified. Currently,
			# we only support RollBar, but this may change in the future
			self._errorlogger = _add_errorlogger(errorlogger, attach=True)
		else:
			self._errorlogger = None

		if parent_app:
			self.preferences2018 = None
		else:
			defaults = getattr(self, '_preference_defaults', {})
			self.preferences2018 = self._cls_preferences(
			    self, defaults, save_prefs_to_db) # type: prefs.Preferences

		if save_settings_on_close:
			self.gui.save_on_close(True)

		self._parent_app = parent_app

		# Things from Note branch for restarting apps. Currently not supported
		##self._preserve_attrs = ['_parent_app', '_parent_widget', 'THINGS',
		##                        'PAGES', 'SUBPAGES', 'APP_WIDGETS', 'window',
		##                        '_styled_widgets', 'window', 'project',
		##                        '_connected_widgets']

		if parent_app:
			self._parent_app.__dict__.setdefault('_child_apps', [])
			self._parent_app._child_apps.append(self)

		if not registry:
			self.registry = _init_class('registry', self)
			isinstance(self.registry, AppRegistry)
		else:
			self.registry = registry

		if _qshot_bootstrap._IS_MAYA and not parent_widget:
			from qshot.qt import getWindowParent
			self._parent_widget = getWindowParent()
		else:
			self._parent_widget = parent_widget

		# = =--=0-0 -0 -09 09 9082389ediwei9we-09 # anchor
		self.window = None # type: qt.QMainWindow # type: ignore

		self._dbconfig = None
		self._commands = {}
		self.context = None

		if not self._gui_class:
			from .gui import Gui
			self._gui_class = Gui
		self.gui = self._gui_class(self)

		self.api = _init_class('api', self)
		isinstance(self.api, Api)

		self.cache = _init_class('Cache', self)
		isinstance(self.cache, Cache)

		self._install_commands()

		if save_settings_on_close: # note branch
			def widgetCloseEvent(app, *x):
				app.saveSettings(window=True)
			parent_widget.closeEvent = lambda ev: widgetCloseEvent(self, ev)

		self.appOverrides = overrides or {}

		if project:
			self.set_project(project)
		else:
			self.project = None

	def __repr__(self):
		return "<%s (%s/%s) at %s>" \
		       % (self.__class__.__name__, self.id_2018[0],
		          self.id_2018[1], hex(int(id(self))))

	def register_widget(self, name, widget, persistent=True):
		# FIXME: `not persistent` not implemented (though kind'a pointless)
		if widget in self.registry.connected_list:
			return
		self.registry.connected_list.append(widget)

		self.registry.connected_dict.setdefault(name, [])
		self.registry.connected_dict[name].append(widget)
		widget._app_registered = True

	def connect_signal(self, signal, slot=None):
		# BUG @93493 App.connect_signal not always working - wrong args passed to lambda
		self.registry.connected_signals.append(signal)
		signal.connect(lambda *x: self.execute_command(*x))

	def set_context(self, entity=None, project=None, task=None, version=None,
	                step='', path='', **swallow):
		self._log.debug('set_context %s' % entity)
		from qshot.context import Context
		if isinstance(entity, Context):
			self.context = entity
		elif entity is None:
			self.context = None
		else:
			self.context = self.get_context(entity, project, task, version,
			                                step, path, **swallow)
		return self.context

	def get_context(self, entity, project=None, task=None, version=None,
	                step='', path='', **swallow):
		"""
		Returns a context for the given entity - and task and version when passed.
		The context is *not* set as the app-wide context.
		Use ``Application.set_context()`` for that."""
		if isinstance(entity, (basestring, int, long)):
			raise TypeError('Not enough information to resolve entity')
		elif isinstance(entity, (list, tuple, set)):
			raise TypeError('Need a single entity as argument')
		if not project:
			if entity.get('entity_type', entity.get('type', None))=='Project':
				project = entity # stupid, but helps us avoid some bugs
			elif entity.get('project', None):
				project = entity['project']
			else:
				raise exc.ArgumentError('project')

		if not path and 'filepath' in swallow:
			warnings.warn('set_context() passed filepath instead of path')
			path = swallow['filepath']
		from qshot.context import Context
		context = Context(entity, project, task, version, step, path)
		return context

	def clear_context(self):
		self._log.debug('')
		self.context = None

	def context_from_path(self, path, caller='', errors='strict', set_context=False):
		self._log.debug(path)
		# maybe all this context stuff belongs in qshot.__init__
		import qshot.context
		ctx = qshot.context.context_from_path(path, caller=caller, errors=errors)
		if set_context:
			self.set_context(ctx)
		return ctx

	def entity_from_path(self, path, errors='strict', caller='', set_context=False):
		self._log.debug(path)
		import qshot.context
		ctx = qshot.context.context_from_path(path, caller=caller, errors=errors)
		if set_context:
			self.set_context(ctx)
		return ctx

	def set_project(self, project=None, set_default=False):
		if set_default:
			if project:
				raise exc.ArgumentError("Arguments 'project' and 'set_default' are mutually exclusive")
			from qshot.config import default_projects
			prj = default_projects['default']
			project = self.cache.projects.get(prj['id'])

		if not project:
			#raise Exception('No project')
			project = os.getenv('PROJECTNAME', '')
		if not project:
			if hasattr(self.preferences2018, prefconst.PROJECT):
				self.project = self.preferences2018[prefconst.PROJECT]
				self.set_context(self.project)
				return self.project
			else:
				from qshot.config import default_projects
				prj = default_projects['default']
				project = self.cache.projects.get(prj['id'])
		else:
			from qshot.api import Entity, cache
			if isinstance(project, (Entity, cache.CachedEntity)):
				self.project = project
			elif isinstance(project, (dict, basestring, int, long)):
				##import qshot.api.cache as api_cache
				##projectcache = api_cache.ProjectCache()
				##if not isinstance(project, (basestring, int, long)):
				##	project = self.project.get('id', self.project.get('code'))
				##if not project:
				##	# WHAAAAAAAAT - bug on Randi's machine. Fix later, just hack it now
				##	project = 'kutoppen'
				self.project = qshot.api.cache.ProjectCache.get(project)

			self.set_context(project=self.project, secret_argument=666)
			self.preferences2018.set_preference_value(prefconst.PROJECT,
				                                      qshot._entity_hash(self.project))
			return self.project

	def __commands(self): pass

	def _install_commands(self):
		"""Implement in subclass"""
		self._commands = Commands()

	def app_command(self, operation, args):
		from qshot import C
		if operation == C.signal_showAppMessage:
			[args.pop(x, None) for x in ('caller','page','hello')]
			if 'message' in args:
				args['text'] = args.pop('message')
			self.window.showMessageBox(**args)

	def execute_command(self, operation, args=None):
		self._log.debug(operation)
		from qshot import constants as c
		try:
			import qload.constants as qload_const
		except:
			qload_const = None
		if not isinstance(operation, basestring):
			raise TypeError('operation')
		# Very hacky way of extracting debug info from window/pages
		if hasattr(self, 'window') and hasattr(self.window, '_debug_info'):
			try:
				ERRLOG_window = self.window._debug_info()
			except Exception as err:
				ERRLOG_error = err

		if operation=='subTabs_lazyWidgetBuilt':
			# Qload uses this - not sure if we need it
			return
		# = =--=0-0 -0 -09 09 9082389ediwei9we-09 # anchor

		func = None
		if hasattr(self, 'gui') and hasattr(self.gui, operation):
			func = getattr(self.gui, operation)
		elif hasattr(self, operation):
			func = getattr(self, operation)

		if func is not None:
			# args is always passed as a single dict here, but it varies
			# a lot whether the function we'll be calling takes a single
			# args dict OR keyword arguments. So figure out how to call
			# the function
			if args:
				if args=='NONE #893838':
					# notebranch
					# Hack, because App.execute_command can't take None as arg
					# This whole thing needs to be refactored
					args = None
				if qshot._PY3:
					spec = inspect.signature(func)
					function_args = spec.parameters
				else:
					spec = inspect.getargspec(func)
					function_args = spec.args
				if len(function_args) > 2:
					func(**args)
				elif len(function_args) == 2:
					func(args)  # FIXME 7663 crappy signal_command
				else:
					func(args)
			else:
				func()

		elif operation==c.CMD_SHOW_LOGWINDOW:
			self.gui.setBusyCursor(restore=2000)

			from qshot import loggers
			loggers.addSocketHandler()
			loggers.getLogger('qshot').setLevel(loggers.DEBUG)

			from qshot.lib.qdebug import widgets
			widgets.show_logwindow()

		elif self._commands and operation in self._commands._commands:
			self._execute_with_catch(self._commands._execute_command, operation, **args)
		elif operation == 'reload_app':
			self._reload_app()
		elif hasattr(self, operation):
			method = getattr(self, operation)
			method()
		elif qload_const and operation.replace('integrator_','') in dir(qload_const):
			self._execute_qload_command(operation, args)
		else:
			raise RuntimeError("Unknown operation: '%s'" % operation)

	def _execute_with_catch(self, func, *args, **kwargs):
		if 'qshot-dev' in __file__: # ok
			func(*args, **kwargs)
		else:
			try:
				func(*args, **kwargs)
			except UserWarning as err:
				self.show_warning(str(err))
			except Exception as err:
				err_name = err.__class__.__name__
				if 'IntegratorFileMissingError' in err_name\
				   or 'IntegratorFolderMissingError' in err_name:
					self.show_warning(str(err))
				else:
					self.show_error(str(err), err_name)
					self.raise_exception(err)

	def _execute_qload_command(self, operation, args):
		args = args or {}
		if not hasattr(self, 'qload'):
			import qload.application as qload_app
			self.qload = qload_app.QloadApp()
			self.qload._install_commands(qt_parent=self.window)

		if 'context' not in args and 'filepath' in args:
			try:
				import qshot.context as ctx
				args['context'] = ctx.context_from_path(args['filepath'])
			except Exception as err:
				# We want to be able to act on any file, so ignore context fails
				args['context'] = None
		self.qload.execute_command(operation, args)

	def _something_happened(self, operation, data):
		"""Implement in subclass"""
		pass

	def __messages_and_errors(self): pass

	def _showMessageBox(self, level, title, message, strict=True, **kwargs):
		if self.window and hasattr(self.window, 'showMessageBox'):
			try:
				# just in case
				self.window.showMessageBox(level=level, title=title, text=message)
			except:
				qshot.RAISE_HELL('takes arg message')
				self.window.showMessageBox(level=level, title=title, message=message)
		elif self._parent_app:
			try:
				# oh i dont know
				self._parent_app.window.showMessageBox(level=level, title=title, text=message)
			except:
				qshot.RAISE_HELL('takes arg message')
				self._parent_app.window.showMessageBox(level=level, title=title, message=message)
		elif strict:
			raise Exception(message)
		else:
			return False

	def show_warning(self, message, title=''):
		if not self._showMessageBox('warn', title, message, False):
			warnings.warn(message)

	def show_info(self, message, title=''):
		if not self._showMessageBox('info', title, message, False):
			print(message)

	def show_error(self, message, title='', raise_exception=False, report_exception=True):
		if self.window and hasattr(self.window, 'showError'):
			self.window.showError(message, title, raise_exception, report_exception)
		elif self._parent_app:
			self._parent_app.window.showError(message, title, raise_exception, report_exception)
		else:
			raise Exception(message) # not implemented properly

	def report_exception(self, exc_info=None, extra_data=None,
		                 request=None, payload_data=None, level=None,
	                     print_=False, ignore_if_attached=False):
		"""Helper method for calling ``App.debug.errorlogger.report_rollbar_exception``"""
		if _qshot_bootstrap._IS_NUKE:
			qdebug._no_rollbar_fallback(exc_info)
		else:
			args = locals().copy();  del args['self']
			if not self._errorlogger:
				# Add the error logger, but do NOT attach it, since that wasn't done at startup
				self._errorlogger = _add_errorlogger(attach=False)
			return self._errorlogger.report_exception(**args)

	def report_message(self, message, level='debug', extra_data=None,
	                   request=None, payload_data=None, test=False):
		"""Helper method for calling ``App.debug.errorlogger.report_rollbar_message``"""
		if _qshot_bootstrap._IS_NUKE:
			qdebug._no_rollbar_fallback(message)
		else:
			args = locals().copy()
			del(args['self'])
			if not self._errorlogger:
				# Add the error logger, but do NOT attach it, since that wasn't done at startup
				self._errorlogger = _add_errorlogger('rollbar', attach=False)
			if args.pop('test'):
				raise ArithmeticError('deprecated argument: test')
			return self._errorlogger.report_message(**args)

	def raise_exception(self, err):
		"""Re-raise an exception with the original message and traceback."""
		six.reraise(*sys.exc_info())

	def __data(self): pass
	# Not quite sure if these belong here, or should be on QshotApp class
	# QLoadApp needs ``set_value``

##	def set_value(self, entity_type, ids, key, value, return_type):
##		"""Set value on given column on one or many rows.
##		Shortcut to ``self.api.set_value()`"""
##		return self.api.set_value(entity_type, ids, key, value, return_type)

	def select(self, *args, **kwargs): # deprecate?
		"""Execute an Sql query - table, columns, where, group_by, order_by.
		Shortcut to ``self.api.select()`"""
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self.api.select(*args, **kwargs)

##	def execute_query(self, *args, **kwargs):
##		"""Execute an Sql query.
##		Shortcut to ``self.api.set_value()`"""
##		return self.api.execute_query(*args, **kwargs)

	def find(self, *args, **kwargs):
		"""Find something. Shortcut to ``self.api.find()`"""
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self.api._fnd(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		"""Find just one thing. Shortcut to ``self.api.find_one()`"""
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self.api.find_one(*args, **kwargs)

	def validate(self, *args, **kwargs):
		"""Data validator. Must be implemented in child class"""
		return True

	def restart(self):
		pass

	def shutdown(self, _savePreferencesOnShitdonw2020=False):
		# Todo? Close threads?
		if _savePreferencesOnShitdonw2020 and self.preferences2018:
			qshot.RAISE_HELL('_savePreferencesOnShitdonw2020')
			self.preferences2018.save_preferences()
		try:
			import qshot.sql.session as session
			session.SESSION.close()
			if session.EVENTLOG_SESSION:
				session.EVENTLOG_SESSION.close()
		except Exception as err:
			print('Failed to disconnect SQL sessions during shutdown: %s' % repr(err))

class DemoApplication(Application):
	"""
	Most uses of Application are in various example code, so we will use this
	in order to make finding real usages of Application easier"""
	pass

class Api(object):
	_log = loggers.getLogger(__name__+'.Api')
	data_source = 'api'
	def __init__(self, app):
		self.app = app # app ok
		self.registry_find = []
		self.registry_set_column_value = []
		self._db = None

	@property
	def db(self):
		if not self._db:
			from qshot import api
			self._db = api.db

	def select(self, table, columns, where, group_by='', order_by='code'):
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self._db.select(table, columns, where,
		                            group_by, order_by, _secret_arg='3jkedjeie')

	def set_column_value(self, entity_type, ids, column, value, return_type):
		import qshot
		qshot.RAISE_HELL('App.set_column_value')
		self._log.debug('app set %s.%s value' % (entity_type, column))
		args = locals().copy(); del args['self'], args['return_type']
		if not self._db:
			from qshot import api
			self._db = api.db
		self.registry_set_column_value.append([entity_type, ids, column, value])

		args['result'] = self._db.set_column_value(**args)
		self.app.gui.data_changed(what='set_column_value', **args)
		return args['result']

	def find(self, *args, **kwargs):
		import qshot; qshot.RAISE_HELL('app.api.find')
		self.registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		return self._find(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		import qshot; qshot.RAISE_HELL('app.api.find_one')
		self.registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		return self._api.find_one(*args, **kwargs)

	def set_task_value(self, link_type, link_id, step, **kwargs):
		self._log.debug('Set value on task')
		from qshot.sql.model import Task
		link_column = getattr(Task, link_type.lower()+'_id')
		tasks = Task.find(link_column==link_id, Task.step==step)
		if not tasks:
			from qshot import api
			task = api._create_task({'entity_type': link_type, 'id': link_id},
									step = step, **kwargs)
			return [task]
		else:
			for t in tasks:
				for k,v in kwargs.items():
					print('set_task_value', t,k,v)
					setattr(t, k, v)
			tasks[0].commit()
			return tasks

##	def execute_query(self, *args, **kwargs):
##		import qshot.sql.helpers as sqh
##		kwargs['_secret_arg'] = '3jkedjeie'
##		sqh._sq_exe(*args, **kwargs)


class Commands(object):
	_commands = {}


class Cache(object):
	"""Different versions of this implemented all over the place"""
	def __init__(self, app):
		self.app = app # app ok
		isinstance(app, Application)
		self.registry = app.registry
		self._projectcache = None

	@property
	def tags(self):
		if not self.registry.things['tags']:
			import qshot.api.cache as api_cache
			self.registry.things['tags'] = api_cache.TagCacheOld
		return self.registry.things['tags']

	# 2020-07-05 @tags-refactor/cleanup
	### notebranch
	##def update_and_get_and_stuff(self, what, insert_values=None):
	##	if what=='tags':
	##		if not self.registry.things['tags'] or insert_values:
	##			import qshot.api.cache as api_cache
	##			self.registry.things['tags'] = api_cache.TagCacheOld
	##			if insert_values:
	##				api_cache.TagCacheOld.insert_tags(**insert_values)
	##		return self.registry.things['tags']

	def ensure_we_have_the_cache_hohey(self, project):
		self

	def get(self, what):
		return self.tags

	@property
	def projects(self):
		if not self._projectcache:
			import qshot.api.cache
			self._projectcache = qshot.api.cache.ProjectCache
		return self._projectcache


def _add_errorlogger(which='rollbar', attach=False):
	if _qshot_bootstrap._IS_NUKE:
		raise Exception('RollBar cannot be used with Nuke')
	errorlogger = qdebug.Reporter('qshot')
	if attach:
		errorlogger.attach_rollbar()
	return errorlogger

def get_app_from_parent(widget, require_app=True):
	i = 0
	while 1:
		for damn_mess in ('app','APP','appx','app2018','app18'):
			if getattr(widget, damn_mess, None):
				APP = getattr(widget, damn_mess)
				isinstance(APP, Application)
				if APP is not None and not APP:
					raise RuntimeError('APP')
				if APP:
					return APP

		widget = widget.parent()
		if widget is None:
			return None
		i += 1
		if i==100:
			if not require_app:
				return None
			raise RuntimeError('Could not get app from parent')
get_app = get_app_from_parent # type: Application | None

def get_app_strict(widget):
	# type: (...) -> Application
	while True:
		for damn_mess in ('app','APP','appx','app2018','app18'):
			if getattr(widget, damn_mess, None):
				APP = getattr(widget, damn_mess)
				if APP:
					return APP
		return get_app_strict(widget.parent())

def connect_to_app2(widget, app=None, name='', persistent=True):
	#if not app:
	#	app = get_app_from_parent(widget)
	if not app:
		raise TypeError('app is None')

	# Checking for exact type of app is a bit of a drag, because just using
	# `isinstance` stops us from using `qdebug.refresh()` as much as we want to.
	# We could test for the base class and so on, but for now, we'll simply
	# check that the app isn't of an obviously wrong type, which may happen
	# if people get their argument order mixed up.
	if (
		any([isinstance(app, x) for x in (str, int, float, list, tuple, dict)])
		or 'qt' in str(app)
	):
		raise TypeError('app')

	# Checking for exact type of app is a bit of a drag, because just using
	# `isinstance` stops us from using `qdebug.refresh()` as much as we want to.
	# We could test for the base class and so on, but for now, we'll simply
	# check that the app isn't of an obviously wrong type, which may happen
	# if people get their argument order mixed up.
	if (
		any([isinstance(app, x) for x in (str, int, float, list, tuple, dict)])
		or 'qt' in str(app)
	):
		raise TypeError('app')

	if not name:
		name = str(widget).split(' ')[0][1:]
	app.register_widget(name, widget, persistent)
	return app
connect_to_app2020 = connect_to_app2

def connect_app2018(thing, app=None, name='', signals=None,
                    get_from_parent=True, persistent=True):
	if not app:
		if get_from_parent:
			app = get_app_from_parent(thing)
		else:
			import qshot
			qshot.RAISE_HELL('app is None')
			return

	### this doesnt work properly with restarting:
	##if not isinstance(app, Application) \
	##   and not any([x in str(app) for x in ('PublishApp','QcutApp','QshotApp')]):
	##	raise TypeError('app')

	if not name and hasattr(thing, 'objectName'):
		if callable(thing.objectName):
			name = thing.objectName()
		else:
			name = thing.objectName
	if not name:
		name = thing.__class__.__name__
	if not name:
		raise AttributeError('Could not determine name')

	if hasattr(app, '_connect_child'):
		# QLoad 5 / app 2022 compatibility
		app._connect_child(thing)
	else:
		app.register_widget(name or thing.objectName(), thing)


	if signals:
		##for name, signal in signals:
		##	if name == 'sign2018_send_note_mail':
		##		try:
		##			signal.connect(App_send_note_mail)
		##		except:
		##			warnings.warn("You ain't got mail") # disappeared in a refactor
		##		return
		raise NotImplementedError('app signals')
	return app # type: Application


def connect_app(thing, app=None, name='', require_app=True):
	app = app or get_app_from_parent(thing, require_app=require_app)
	# Should we enforce objectName on everything? Stupid maybe...
	if not name:
		if hasattr(thing, 'objectName'):
			if callable(thing.objectName):
				name = thing.objectName()
			else:
				name = thing.objectName
		else:
			name = thing.__class__.__name__
	if not name:
		raise AttributeError('Could not determine name of widget')

	app.register_widget(name, thing)
	return app # type: Application

def restart_app(current):
	import qshot.entities.note.note_application as note_application
	reload(note_application)
	appi = note_application.NoteGuiApp()
	for k in appi.registry.preserve_attributes:
		setattr(appi, k, getattr(current, k))
	current.window.NoteApp = appi
	current.form.NoteApp = appi

	if appi._parent_widget:
		appi._parent_widget.appi = appi

	for widget in appi.registry.connected_widgets_list:
		if hasattr(widget, 'note_signal'):
			widget.note_signal.disconnect()
			widget.note_signal.connect(lambda x: appi.execute_command(x))
	current.__dict__ = {}
	return appi # type: Application

def _init_class(name, app, **kwargs):
	# trying out a few things - factory and such
	if name not in app._classes:
		if name.capitalize() not in globals() and name=='registry':
			cls = app._classes[name] = AppRegistry
		else:
			cls = app._classes[name] = globals()[name.capitalize()]
	elif isinstance(app._classes[name], str):
		if name=='debug':
			cls = globals()['DebugHelpers']
		else:
			cls = app._classes[name] = globals()[name.capitalize()]
	else:
		cls = app._classes[name]
	return cls(app, **kwargs)
