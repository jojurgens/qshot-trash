# -*- coding: utf-8-*-
from __future__ import print_function
from __future__ import absolute_import

__all__ = ['Api2', 'AppRegistry', 'Application', 'Cache', 'Commands', 'Gui',
           'connect_app2018', 'connect_to_app2', 'connect_app',
           'get_app_from_parent', 'get_app', 'restart_app']

import os, sys
import inspect
import warnings
import imp

import _qshot_bootstrap
import qshot
from qshot import loggers
from .support import DebugHelpers
from . import exceptions as exc
from . import preferences as prefs
from .preferences import CONSTANTS as prefconst
from .gui import Gui
"""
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
"""
class Application2(object):
	_log = loggers.getLogger(__name__+'.Application')
	"""_classes = {
	    'api': 'Api2',
	    'registry': AppRegistry,
	    'debug': 'Debug',
	}"""
	_classes = {}
	_cls_preferences = prefs.Preferences
	_preference_defaults = {'pref_from_core.App': 'foo'}

	_name = ''
	_version = 1.0

	def __init__(self,
	             name = '',
	             version = None,
	             window = None,
	             #parent_app = None,
	             #parent_widget = None,
	             project = '',
	             errorlogger = '',
	             #registry = None,
	             #save_settings_on_close=False,
	             #overrides = None,
	             #id_2018 = None,
	             #save_settings_to_db = False
	             ):
		self.id = (name or self._name, version or self._version)
		"""
		if id_2018:
			self.id_2018 = id_2018
		elif not hasattr(self.__class__, 'id_2018'):
			raise ArithmeticError('id_2018')
		assert isinstance(self.id_2018, (list, tuple)) and len(self.id_2018)==2
		self.app_id = id_2018
		self.__id__ = id_2018
		self._log.info('Init %s' % self)
		# ---------------------------------------------------------------------
		self.debug = _init_class('debug', self)
		isinstance(self.debug, DebugHelpers)

		if errorlogger:
			# Attach an errorlogger right away if one is specified. Currently,
			# we only support RollBar, but this may change in the future
			self._errorlogger = self.debug.add_errorlogger(errorlogger, attach=True)
		else:
			self._errorlogger = None
		"""
		# ---------------------------------------------------------------------
		"""
		if parent_app:
			self.preferences2018 = None
		else:
			defaults = getattr(self, '_preference_defaults', {})
			self.preferences2018 = self._cls_preferences(self, defaults,
			                                             save_prefs_to_db)
			#isinstance(self.preferences2018, prefs.Preferences)
		"""
		self.settings = MegaNiceSettings()
		"""
		if save_settings_on_close:
			self.window._saveOnClose(True)
		"""
##		self._parent_app = parent_app

		# Things from Note branch for restarting apps. Currently not supported
		##self._preserve_attrs = ['_parent_app', '_parent_widget', 'THINGS',
		##                        'PAGES', 'SUBPAGES', 'APP_WIDGETS', 'window',
		##                        '_styled_widgets', 'window', 'project',
		##                        '_connected_widgets']
		"""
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
		"""
		self.window = window

		self._dbconfig = None
		self._commands = {}
		self.context = None

##		if self._gui_class:
##			self.gui = self._gui_class(self)
##			isinstance(self.gui, Gui)

		api_class = self._classes.get('api', Api2)
		self.api = api_class(self)
		isinstance(self.api, Api2)

		self.cache = Cache(self)
		isinstance(self.cache, Cache)

		"""
		self._install_commands()

		if save_settings_on_close: # note branch
			def widgetCloseEvent(app, *x):
				app.saveSettings(window=True)
			parent_widget.closeEvent = lambda ev: widgetCloseEvent(self, ev)

##		self.appOverrides = overrides or {}
		"""
		if project:
			self.set_project(project)
		else:
			self.project = None

##	def __repr__(self):
##		return "<%s (%s/%s) at %s>" \
##		       % (self.__class__.__name__, self.id_2018[0],
##		          self.id_2018[1], hex(int(id(self))))

	def register_widget(self, name, widget, persistent=True):
		# FIXME: `not persistent` not implemented (though kind'a pointless)
		self.registry.connected_list.append(widget)

		self.registry.connected_dict.setdefault(name, [])
		self.registry.connected_dict[name].append(widget)
		widget._app_registered = True

	def connect_signal(self, signal, slot=None):
		# BUG @93493 App.connect_signal not always working - wrong args passed to lambda
		self.registry.connected_signals.append(signal)
		signal.connect(lambda *x: self.execute_command(*x))

	def set_context(self, entity, project=None, task=None, version=None,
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
				self.project = self.cache.projects.get(project)

			self.set_context(self.project, secret_argument=666)
			self.preferences2018.set_preference_value(prefconst.PROJECT,
				                                      self.project._HASH)
			return self.project
	"""
	def __commands(self): pass

	def _install_commands(self):
		""Implement in subclass""
		self._commands = Commands()

	def app_command(self, operation, args):
		from qshot import C
		if operation == C.signal_showAppMessage:
			[args.pop(x, None) for x in ('caller','page','hello')]
			self.window._show_messagebox(**args)
	"""
	def execute_command(self, operation, args=None):
		self._log.debug(operation)
		from qshot import constants as c
		"""try:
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


		func = None
		if operation=='show_question':
			func = self.window.showQuestion
		if operation=='show_question2':
			func = self.window.showQuestion2
		if operation=='_show_messagebox':
			func = self.window._showMessagebox
		#if operation=='show_info':
		#	func = self.window.showInfo
		#if operation=='showWarning':
		#	func = self.window.showWarning
		#if operation=='showError':
		#	func = self.window.showError
		if operation=='show_traceback':
			func = self.window.showTraceback
		if operation=='hidePopupThing':
			func = self.window.hidePopup
		if operation=='showPopupThing':
			func = self.window.showPopup
		if operation=='setBusyCursor':
			func = self.window.setBusyCursor
		if operation=='setArrowCursor':
			func = self.window.setArrowCursor
		if operation=='applyDarkScheme':
			func = self.window.applyDarkScheme
		if operation=='show_spydershell':
			func = self.window.showShell
		if operation=='show_scripteditor':
			func = self.window.showScriptEditor
		if operation=='show_ipython':
			func = self.window.showIPython
		if operation=='vlc_widget':
			func = self.window.vlcWidget

		"""

		if hasattr(self, 'window') and hasattr(self.window, operation):
			func = getattr(self.gui, operation)
		elif hasattr(self, operation):
			func = getattr(self, operation)

		if func is not None:
			raise AttributeError(operation)

		if args:
			if args=='NONE #893838':
				# notebranch
				# Hack, because App.execute_command can't take None as arg
				# This whole thing needs to be refactored
				args = None
			spec = inspect.getargspec(func)
			if len(spec.args) > 2:
				func(**args)
			elif len(spec.args) == 2:
				func(args)  # FIXME 7663 crappy signal_command
			else:
				func(args)
		else:
			func()
		"""
		elif operation==c.CMD_SHOW_LOGWINDOW:
			self.gui.setBusyCursor(restore=2000)
			import qshot.lib.debug
			qshot.lib.debug.show_logwindow()

		elif self._commands and operation in self._commands._commands:
			self._execute_with_catch(self._commands._execute_command, operation, **args)
		elif operation == 'reload_app':
			self._reload_app()
		elif hasattr(self.debug, operation):
			method = getattr(self.debug, operation)
			method()
		elif qload_const and operation.replace('integrator_','') in dir(qload_const.HOOKS):
			self._execute_qload_command(operation, args)
		else:
			raise RuntimeError("Unknown operation: '%s'" % operation)
		"""

	def _execute_with_catch(self, func, *args, **kwargs):
		if 'qshot-dev' in __file__: # ok
			func(*args, **kwargs)
		else:
			try:
				func(*args, **kwargs)
			except UserWarning as err:
				self.gui.show_warning(str(err))
			except Exception as err:
				err_name = err.__class__.__name__
				if 'IntegratorFileMissingError' in err_name\
				   or 'IntegratorFolderMissingError' in err_name:
					self.gui.show_warning(str(err))
				else:
					self.window.showError(str(err), err_name)
					self.raise_exception(err)
	"""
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
	"""
	def _something_happened(self, operation, data):
		"""Implement in subclass"""
		pass
	"""
	def __messages_and_errors(self): pass
	"""
	def show_warning(self, message, title=''):
		if self.window:
			self.window.showWarning(message=message, title=title)
		else:
			warnings.warn(message)

	def show_info(self, message, title=''):
		if self.window:
			self.window.showInfo(message=message, title=title)
		else:
			print(message)

	def show_error(self, message, title='',
	               raise_exception=False, report_exception=True):
		if self.gui:
			self.window.showError(message, title, raise_exception, report_exception)
		else:
			raise Exception(message) # not implemented properly

	def report_exception(self, exc_info=None, extra_data=None,
		                 request=None, payload_data=None, level=None,
	                     print_=False, ignore_if_attached=False):
		"""Helper method for calling ``App.debug.errorlogger.report_rollbar_exception``"""
		if _qshot_bootstrap._IS_NUKE:
			from qshot.lib import qdebug
			qdebug._no_rollbar_fallback(exc_info)
		else:
			args = locals().copy();  del args['self']
			if not self._errorlogger:
				# Add the error logger, but do NOT attach it, since that wasn't done at startup
				self._errorlogger = self.debug.add_errorlogger(attach=False)
			return self._errorlogger.report_exception(**args)

	def report_message(self, message, level='debug', extra_data=None,
	                   request=None, payload_data=None, test=False):
		"""Helper method for calling ``App.debug.errorlogger.report_rollbar_message``"""
		if _qshot_bootstrap._IS_NUKE:
			from qshot.lib import qdebug
			qdebug._no_rollbar_fallback(message)
		else:
			args = locals().copy()
			del(args['self'])
			if not self._errorlogger:
				# Add the error logger, but do NOT attach it, since that wasn't done at startup
				self._errorlogger = self.debug.add_errorlogger('rollbar', attach=False)
			if args.pop('test'):
				raise ArithmeticError('deprecated argument: test')
			return self._errorlogger.report_message(**args)

	def raise_exception(self, err):
		"""Re-raise an exception with the original message and traceback."""
		#self.__log.error(repr(err))
		raise type(err), err, sys.exc_info()[2]
	"""
	def __data(self): pass
	# Not quite sure if these belong here, or should be on QshotApp class
	# QLoadApp needs ``set_value``

##	def set_value(self, entity_type, ids, key, value, return_type):
##		'''Set value on given column on one or many rows.
##		Shortcut to ``self.api.set_value()`'''
##		return self.api.set_value(entity_type, ids, key, value, return_type)

	def select(self, *args, **kwargs): # deprecate?
		'''Execute an Sql query - table, columns, where, group_by, order_by.
		Shortcut to ``self.api.select()`'''
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self.api.select(*args, **kwargs)

##	def execute_query(self, *args, **kwargs):
##		'''Execute an Sql query.
##		Shortcut to ``self.api.set_value()`'''
##		return self.api.execute_query(*args, **kwargs)

	def find(self, *args, **kwargs):
		'''Find something. Shortcut to ``self.api.find()`'''
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self.api._fnd(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		'''Find just one thing. Shortcut to ``self.api.find_one()`'''
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self.api.find_one(*args, **kwargs)

	def validate(self, *args, **kwargs):
		'''Data validator. Must be implemented in child class'''
		import qshot; qshot.RAISE_HELL('app.api.find')
		return True

	def restart(self):
		import qshot; qshot.RAISE_HELL('app.api.find')

	def shutdown(self, _savePreferencesOnShitdonw2020=False):
		# Reset self.__dict__ to remove any references to Qt objects,
		# in order to avoid crashes when Python exits.
		# Todo? Close threads?
		if _savePreferencesOnShitdonw2020 and self.preferences2018:
			self.preferences2018.save_preferences()
		self.gui.__dict__ = {}
		self.registry.__dict__ = {}
		self.__dict__  = {}
		try:
			import qshot.sql.session as session
			session.SESSION.close()
			if session.EVENTLOG_SESSION:
				session.EVENTLOG_SESSION.close()
		except Exception as err:
			if 'Lost connection to MySQL server during query' not in str(err):
				raise type(err), err, sys.exc_info()[2]

	def apply_dark_scheme(select):
		from qshot.qt.style import applyStyle
		applyStyle()
"""
"""
Application._gui_class = Gui
"""

class Api2(object):
	_log = loggers.getLogger(__name__+'.Api2')
	data_source = 'api'
	def __init__(self, app):
		self.app = app # app ok
		self.registry_find = []
		##self.registry_set_column_value = []
		##import qshot.api as api
        ##
		##self._api = api
		self._db = None
		##self._requests = api.requests
		from qshot.api.find import _fnd
		self._find = _fnd

	@property
	def db(self):
		if not self._db:
			from qshot import api
			self._db = api.db

	def select(self, table, columns, where, group_by='', order_by='code'):
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		qshot.RAISE_HELL('App.select')
		import qshot; qshot.RAISE_HELL('app.api.find')
		return self._db.select(table, columns, where,
		                            group_by, order_by, _secret_arg='3jkedjeie')

	def set_column_value(self, entity_type, ids, column, value, return_type):
		#self._log.debug('app set %s.%s value' % (entity_type, column))
		args = locals().copy(); del args['self'], args['return_type']
		from qshot.api import db
		result = db.set_column_value(**args)
		#self.app.gui.data_changed(what='set_column_value', **args)
		return result

	def find(self, *args, **kwargs):
		#qshot.RAISE_HELL('app.api.find')
		self.registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		return self._find(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		qshot.RAISE_HELL('app.api.find_one')
		self.registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		return self._api.find_one(*args, **kwargs)
"""
	def set_task_value(self, link_type, link_id, step, **kwargs):
		qshot.RAISE_HELL('set_task_value')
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


class Commands(object):
	_commands = {}

"""
class Cache(object):
	"""Different versions of this implemented all over the place"""
	def __init__(self, app):
		self.app = app # app ok
		#self.registry = app.registry
		self._projectcache = None
	"""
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
	"""
	def get(self, what):
		return self.tags

	@property
	def projects(self):
		if not self._projectcache:
			import qshot.api.cache
			self._projectcache = qshot.api.cache.ProjectCache()
		return self._projectcache
"""
def __helpers(): pass

##		import gc
##		from types import FunctionType
##		refcount = sys.getrefcount(self.appx)
##
##		gc.collect() #make sure all garbage cleared before collecting referrers.
##		referrers = gc.get_referrers(self.appx)
##
##		objects = []
##		for obj in gc.get_objects():
##			if hasattr(obj, '__dict__'):
##				if obj.__class__ == FunctionType:
##					continue
##				objects.append(obj)
##				#if isinstance(obj, ClassType):
##				#	objects.append(obj)
##		print 'Found %i references to app %s' % (refcount, self.appx)
##		print 'Found %i class instances' % len(objects)
##		ob1000 = objects[:1000]
"""
def get_app_from_parent(widget, require_app=True):
	i = 0
	while 1:
		for damn_mess in ('app','APP','appx','app2018','app18'):
			if hasattr(widget, damn_mess):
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
get_app = get_app_from_parent


def connect_to_app2(widget, app=None, name='', persistent=True):
	#if not app:
	#	app = get_app_from_parent(widget)
	if not app:
		raise TypeError('app is None')

	# this doesnt work properly with restarting:
	if not isinstance(app, Application) \
	   and not any([x in str(app) for x in ('PublishApp', 'QcutApp', 'QshotApp', 'QloadApp')]):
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
	return app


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
		raise AttributeError('Could not determine name')

	app.register_widget(name or thing.objectName(), thing)
	return app

def restart_app(current):
	import qshot.entities.note.note_application as note_application
	imp.reload(note_application)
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
	return appi

##def _init_class(name, app, **kwargs):
##	# trying out a few things - factory and such
##	if name not in app._classes:
##		if name.capitalize() not in globals() and name=='registry':
##			cls = app._classes[name] = AppRegistry
##		else:
##			cls = app._classes[name] = globals()[name.capitalize()]
##	elif isinstance(app._classes[name], str):
##		if name=='debug':
##			cls = globals()['DebugHelpers']
##		else:
##			cls = app._classes[name] = globals()[name.capitalize()]
##	else:
##		cls = app._classes[name]
##	return cls(app, **kwargs)


class MegaNiceSettings(object):
	pass