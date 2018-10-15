# -*- coding: utf-8-*-
from __future__ import print_function
__all__ = ['Api', 'AppRegistry', 'Application', 'Cache', 'Commands', 'Gui',
           'app_factory', 'connect_app2018', 'connect_to_app2',
           'get_app_from_parent', 'restart_app', 'SCHEME']

import os, sys, time
import inspect
import warnings
import imp
from _qshot_bootstrap import QT_VERSION, _IS_MAYA, _IS_NUKE, _IS_RV, __detailed_version__
import _qshot_bootstrap
from support import ErrorLogger, Debug
import exceptions as exc
import preferences as prefs
from preferences import CONSTANTS as prefconst

# ------------------------------------------------------------------------------
# Core gui configs
SCHEME = 'dark'
_PLASTIQUE = True
# ------------------------------------------------------------------------------

class AppRegistry(object):
	def __init__(self, app):
		self.app = app # app ok

		# FixMe: We've been using both dict and list for keepig track of widgets
		# Not sure which us better - though list is newer. Need to figure this
		# out, but we'll support both for now.
		self.connected_list = []
		self.connected_dict = {}
		self.connected_signals = [] # only used once by QLoad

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
		self.pagewidgets = {'tagListWidget': {}}
		self.qtwidgets = {} # only used by qshot.qt.qtwidgets
		#self._apps = {}
		self.pages = {} # only used by entity_page.Wrapper
		self.subpages = {} # entity_page.Wrapper
		##self.PAGES = {}
		#self.SUBPAGES = {}
		##self.APP_WIDGETS = {}
		##self.project = None
		self.styled_widgets = {}
		self.cache = {}

		# Stupid thing that Qshot gui needs. Don't remember what it's for
		self.pages_complete = {}



class Application(object):
	#__version__ = __detailed_version__
	#__id__ = None
	_log = lambda x: x
	_classes = {
	    'api': 'Api',
	    'registry': AppRegistry,
	    'debug': 'Debug'
	}
	_preferences_default = {}
	# Dear God, what a mess:
	## page.app.__id__
	## ('qScripts', 'QshotApp_3.0-beta32-b')
	## page.app.app_id
	## ('qScripts', 'QshotApp_3.0-beta32-b')
	## page._app_id
	## ('qScripts', 'QshotApp_3.0-beta32-b')
	## qshot.__id2__
	## 3.0
	## qshot.__id__
	## ['qshot', '3.0']

	def __init__(self,
	             parent_app = None,
	             parent_widget = None,
	             project = '',
	             errorlogger = '',
	             registry = None,
	             save_settings_on_close=False,
	             overrides = None,
	             id_2018 = None,
	             save_prefs_to_db = False,
	             #application_name='',
	             #application_id='',
	             #app_id_2018 = None,):
	             ):
		super(Application, self).__init__()
		if id_2018:
			self.id_2018 = id_2018
		elif not hasattr(self.__class__, 'id_2018'):
			raise ArithmeticError('id_2018')
		assert isinstance(self.id_2018, (list, tuple)) and len(self.id_2018)==2
		self.app_id = id_2018
		self.__id__ = id_2018

		if parent_app:
			self.preferences2018 = None
		else:
			defaults = getattr(self, '_preference_defaults', {})
			self.preferences2018 = prefs.Preferences(self, defaults, save_prefs_to_db)

		if save_settings_on_close:
			self.gui.save_on_close(True)

		self._parent_app = parent_app

		loc = locals().copy()

		# Things from Note branch for restarting apps. Currently not supported
		##self._preserve_attrs = ['_parent_app', '_parent_widget', 'THINGS',
		##                        'PAGES', 'SUBPAGES', 'APP_WIDGETS', 'window',
		##                        '_styled_widgets', 'window', 'project',
		##                        '_connected_widgets']

		if parent_app:
			self._parent_app.__dict__.setdefault('_child_apps', [])
			self._parent_app._child_apps.append(self)

		self.debug = _init_class('debug', self)
		isinstance(self.debug, Debug)

		if errorlogger:
			# Attach an errorlogger right away if one is specified. Currently,
			# we only support RollBar, but this may change in the future
			self._errorlogger = self.debug._add_errorlogger(errorlogger, attach=True,
			                                                swallow_stdout=False)
		else:
			self._errorlogger = None

		if not registry:
			self.registry = _init_class('registry', self)
			isinstance(self.registry, AppRegistry)
		else:
			self.registry = registry

		if _IS_MAYA and not parent_widget:
			from qshot.qt import getWindowParent
			self._parent_widget = getWindowParent()
		else:
			self._parent_widget = parent_widget

		self.window = None

		self._dbconfig = None
		self._commands = {}
		self.context = None

		if self._gui_class:
			self.gui = self._gui_class(self)
			isinstance(self.gui, Gui)

		self.api = _init_class('api', self)
		isinstance(self.api, Api)

		self.cache = _init_class('Cache', self)
		isinstance(self.cache, Cache)

		self._install_commands()

		if save_settings_on_close: # note branch
			# notebranch
			def widgetCloseEvent(app, *x):
				app.saveSettings(window=True)
			widget.closeEvent = lambda ev: widgetCloseEvent(self, ev)

		self.overrides = overrides or {}

		if project:
			self.set_project(project)
		else:
			self.project = None
		print( self)

	def __repr__(self):
		return "<%s (%s/%s) at %s>" \
		       % (self.__class__.__name__, self.id_2018[0],
		          self.id_2018[1], hex(int(id(self))))

	def register_widget(self, name, widget, persistent=True):
		# FIXME: `not persistent` not implemented (though kind'a pointless)
		from qshot.qt.QtGui import QWidget
		self.registry.connected_list.append(widget)

		self.registry.connected_dict.setdefault(name, [])
		self.registry.connected_dict[name].append(widget)
		widget._app_registered = True

	def connect_signal(self, signal, slot=None):
		# BUG @93493 App.connect_signal not always working - wrong args passed to lambda
		self.registry.connected_signals.append(signal)
		signal.connect(lambda *x: self.execute_command(*x))

	@property
	def dbconfig(self):
		import qshot.api.config as config
		return api_config.Config2()
##		if not self._dbconfig:
##			import qshot.api.config as api_config
##			self._dbconfig = api_config.Config2()
##		return self._dbconfig

	def set_context(self, entity, project=None, task=None, version=None,
	                step='', path='', **swallow):
		#self._log.debug('set_context %s' % entity)
		#self.logEntry('set_context')
		if entity is None:
			self.context = None
		else:
			self.context = self.get_context(entity, project, task, version,
			                                step, path, **swallow)

		if self.window:
			self.window._set_context(self.context)

		return self.context

	def get_context(self, entity, project=None, task=None, version=None,
	                step='', path='', **swallow):
		"""
		Returns a context for the given entity - and task and version when passed.
		The context is *not* set as the app-wide context.
		Use ``Application.set_context()`` for that."""
		if isinstance(entity, (basestring, int, long)):
			raise TypeError('Not enough information to resolve entity')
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
		#self._log.debug('')
		self.context = None

	def context_from_path(self, path, caller='', errors='strict'):
		# maybe all this context stuff belongs in qshot.__init__
		import qshot.context
		return qshot.context.context_from_path(path, caller=caller, errors=errors)

	def entity_from_path(self, path, errors='strict', caller=''):
		import qshot.context
		return qshot.context.context_from_path(path, caller=caller, errors=errors)

	def set_project(self, project=None, set_default=False):
		#self._log.info(str(project))
		##if not project:
		##	# Some bugs when starting for the first time or with clean preferences.
		##	# Fix later.
		##	self.project = self.default_project
		##else:
		##	self.project = project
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

			self.set_context(self.project)
			self.preferences2018.set_preference_value(prefconst.PROJECT,
				                                      self.project._HASH)
			return self.project

	def __commands(self): pass

	def _install_commands(self):
		"""Implement in subclass"""
		self._commands = Commands()

	def app_command(self, operation, args):
		from qshot import C
		if operation == C.signal_showAppMessage:
			[args.pop(x, None) for x in ('caller','page','hello')]
			self.gui._show_messagebox(**args)

	def execute_command(self, operation, args=None):
		from qshot import constants as c
		if not isinstance(operation, basestring):
			raise TypeError('operation')
		# Very hacky way of extracting debug info from window/pages
		if hasattr(self, 'window') and hasattr(self.window, '_debug_info'):
			try:
				ERRLOG_window = self.window._debug_info()
			except Exception as err:
				ERRLOG_error = err

		if operation=='subTabs_lazyWidgetBuilt':
			return

		func = None
		if hasattr(self, 'gui') and hasattr(self.gui, operation):
			func = getattr(self.gui, operation)
		elif hasattr(self, operation):
			func = getattr(self, operation)

		if func is not None:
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

		elif operation==c.CMD_SHOW_LOGWINDOW:
			# Let's call methods explicitely instead of al this funky magic. It's
			# rather annoying to not be able to find the actual place where the call
			# is passed on to the correct function. Auto-detecting functions based
			# on naming and funcky and nice and all, but sometimes explicit is
			# better than implicit (or something like that)
			self.debug.show_logwindow()

		elif self._commands and operation in self._commands._commands:
			self._execute_with_catch(self._commands._execute_command, operation, **args)
		elif operation == 'reload_app':
			self._reload_app()
		elif hasattr(self.debug, operation):
			method = getattr(self.debug, operation)
			method()
		else:
			raise RuntimeError("Unknown operation: '%s'" % operation)

	def _execute_with_catch(self, func, *args, **kwargs):
		if 'qshot-dev' in __file__:
			func(*args, **kwargs)
		else:
			try:
				func(*args, **kwargs)
			except UserWarning as err:
				self.gui.show_warning(unicode(err))
			except Exception as err:
				err_name = err.__class__.__name__
				if 'IntegratorFileMissingError' in err_name\
				   or 'IntegratorFolderMissingError' in err_name:
					self.gui.show_warning(unicode(err))
				else:
					self.gui.show_error(unicode(err), err_name)
					self.raise_exception(err)

	def raise_exception(self, err):
		"""Re-raise an exception with the original message and traceback."""
		#self.__log.error(repr(err))
		raise type(err), err, sys.exc_info()[2]

	def run_database_maintenance(self, *args, **kwargs):
		import qshot
		os.startfile(qshot.ROOT + '/sql/_maintenance/maintenance_2_6_x.py')

	def _something_happened(self, operation, data):
		"""Implement in subclass"""
		pass
##		self.window.logEntry(operation, data)
##		if operation in (HOOKS.create_file, 'register_workfile', HOOKS.create_thumbnail'):
##			# may get two reloads on integrator_create_file/register_workfile
##			self.window.fileList.reloadGrid(highlight=1000)


	def exec_(self, exit_on_close=True, dark_scheme=True, plastique=True, splashscreen=None):
		raise RuntimeError('App.exec_() is deprecated. Use App,gui.exec_()')
		if _IS_MAYA:
			raise RuntimeError('Cannot call QApplication.exec_() in Maya')
		qapp = self.gui.qapplication()
		if not self.window:
			self.build_gui()
			#if not self.window:
			#	raise RuntimeError('The build_gui() method did not return a Qt widget')
			if dark_scheme:
				self.apply_dark_scheme()
			if splashscreen:
				splashscreen.hide()

			def _setup_database_error_callbacks(window):
				def exception_callback_hack(what, err):
					misc.show_database_error(window, self.appx, what, err)
				import qshot.sql
				qshot.sql.EXCEPTION_CALLBACK = exception_callback_hack
			_setup_database_error_callbacks(self.window)

			self.window.show()

		if exit_on_close:
			sys.exit(qapp.exec_())
		else:
			qapp.exec_()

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
		return self.api.select(*args, **kwargs)

##	def execute_query(self, *args, **kwargs):
##		"""Execute an Sql query.
##		Shortcut to ``self.api.set_value()`"""
##		return self.api.execute(*args, **kwargs)

	def find(self, *args, **kwargs):
		"""Find something. Shortcut to ``self.api.find()`"""
		return self.api.find(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		"""Find just one thing. Shortcut to ``self.api.find_one()`"""
		return self.api.find_one(*args, **kwargs)

	def validate(self, *args, **kwargs):
		"""Data validator. Must be implemented in child class"""
		return True

	def __saveSettings(self, window=False): # note branch
		warnings.warn('QSettings')
		return
		from qshot.qt import QtCore
		qsettings = QtCore.QSettings(*self.__id__)
		# notebranch
		if window:
			values = {'size': (self.window.width(),self.window.height()),
			          'pos': (self.window.pos().x(), self.window.pos().y()),
			          'geometry': None, 'state': None}
			if hasattr(self.window, 'saveGeometry'):
				values['geometry'] = self.window.saveGeometry()
			if hasattr(self.window, 'saveState'):
				values['state'] = self.window.saveState(1)

			qsettings.setValue('main_window', values)
		try:
			if getattr(self, 'project', None):
				qsettings.setValue('app', {'projectname': self.project['code']})
		except:
			print('Application.saveSettings failed')

	def __restoreSettings(self): # note branch
		warnings.warn('QSettings')
		from qshot.qt import QtCore
		qsettings = QtCore.QSettings(*self.__id__)
		try:
			settings = dict((k,qsettings.value(k)) for k in qsettings.allKeys())
			if 'main_window' in settings:
				if hasattr(self.window, 'restoreGeometry'):
					self.window.restoreGeometry(settings['main_window']['geometry'])
				else:
					warnings.warn('restoreSettings not implemented')
		except Exception as err:
			warnings.warn(repr(err))

	def restart(self):
		pass

	def shutdown(self):
		# Reset self.__dict__ to remove any references to Qt objects,
		# in order to avoid crashes when Python exits.
		# Todo? Close threads?
		self.gui.__dict__ = {}
		self.registry.__dict__ = {}
		self.__dict__  = {}

		#from qshot.qt import QtGui, QtCore
##		def remove_qt_refs(data):
##			if isinstance(data, list):
##				for i, x in enumerate(data):
##					if isinstance(x, (QtGui.QWidget, QtCore.QObject)):

##		for k in ('APPS', 'SUBPAGES', 'THINGS', 'app_widgets', 'global_config',
##		          'window'):
##			self.__dict__[k] = None


class Gui(object):
	def __init__(self, app):
		self.app = app # app ok
		self.registry = app.registry
		self._timing = {}
		isinstance(app, Application)

		# Hack: Trick SqlAlchemy into diplaying a dialog when session error occur
		def exception_callback_hack(what, err):
			import qshot.gui.misc as misc
			misc.show_database_error(self.app.window, self.app, what, err)
		import qshot.sql
		qshot.sql.EXCEPTION_CALLBACK = exception_callback_hack

	if _qshot_bootstrap.WINDOW_APP_GUI_REFACTOR:
		@property
		def window(self):
			return self
	else:
		@property
		def window(self):
			return self.app.window

	def save_on_close(self, enable):
		# consider using QApplication.aboutToQuit
		def widgetCloseEvent(app, event):
			app.preferences2018.save_preferences()
		if enable:
			self.window.closeEvent = lambda ev: widgetCloseEvent(self.app, ev)
		else:
			self.window.closeEvent = lambda ev: ev

	def _GUI_build(self, class_, parent=None, dark_scheme=True, **kwargs):
		"""Implement in subclass"""
		import qshot.gui.misc
		import qshot.sql

		if self.app.window:
			raise RuntimeError('Gui already built')

		if not parent and 'maya' in sys.executable:
			from qshot.qt import mayaWindow
			parent = mayaWindow()

		self.app.window = class_(parent, **kwargs)
		if dark_scheme:
			self.apply_dark_scheme()

		def _setup_database_error_callbacks(window):
			def exception_callback_hack(what, err):
				qshot.gui.misc.show_database_error(window, self.app, what, err)
			qshot.sql.EXCEPTION_CALLBACK = exception_callback_hack
		_setup_database_error_callbacks(self.window)

		return self.window

	"""
	def exec_(self, exit_on_close=True, dark_scheme=True, plastique=True, splashscreen=None):
		qapp = self.gui.qapplication()
		if not self.window:
			self.build_gui()
			#if not self.window:
			#	raise RuntimeError('The build_gui() method did not return a Qt widget')
			if dark_scheme:
				self.apply_dark_scheme()
			if splashscreen:
				splashscreen.hide()

			def _setup_database_error_callbacks(window):
				def exception_callback_hack(what, err):
					misc.show_database_error(window, self.app, what, err)
				import qshot.sql.base as b
				b.EXCEPTION_CALLBACK = exception_callback_hack
			_setup_database_error_callbacks(self.window)

			self.window.show()

		if exit_on_close:
			sys.exit(qapp.exec_())
		else:
			qapp.exec_()
	"""
	def _GUI_exec_(self, exit_on_close=True, dark_scheme=True, splashscreen=None):
		# MOre or less deprecated. Some guis/apps stil use it but not main Qshot app
		if not self.app.window:
			raise RuntimeError('gui not built')

		if splashscreen:
			splashscreen.hide()
			splashscreen.deleteLater()

##		if not self.window:
##			self._GUI_build(dark_scheme)
##			#if not self.window:
##			#	raise RuntimeError('The build_gui() method did not return a Qt widget')
##			#if dark_scheme:
##			#	self.apply_dark_scheme()
##			if splashscreen:
##				splashscreen.hide()


##		if not self.window:
##			self.build_gui()
##			#if not self.window:
##			#	raise RuntimeError('The build_gui() method did not return a Qt widget')
##			if dark_scheme:
##				self.apply_dark_scheme()
##			if splashscreen:
##				splashscreen.hide()
##
##			def _setup_database_error_callbacks(window):
##				def exception_callback_hack(what, err):
##					misc.show_database_error(window, self.appx, what, err)
##				import qshot.sql.base as b
##				b.EXCEPTION_CALLBACK = exception_callback_hack
##			_setup_database_error_callbacks(self.window)
##
##			self.window.show()

		self.window.show()

		if _IS_MAYA:
			warnings.warn('Cannot call QApplication.exec_() in Maya')
			return
		else:
			qapp = self.qapplication()
			if exit_on_close:
				sys.exit(qapp.exec_())
			else:
				qapp.exec_()




	def register_thing(self, what, widget, weakref=False):
		if isinstance(self.registry.things[what], list):
			self.registry.things[what].append(widget)
		else:
			self.registry.things[what] = widget

	#def register_app(self, what, app, widget):
	#	if what in self._apps:
	#		raise Exception('already have that app')
	#	self.apps[what] = app

##	def register_widget(self, page_type, project_id, name, widget):
##		self.THINGS.setdefault(name, {})
##		self.THINGS[name].setdefault((page_type, project_id), [])
##		self.THINGS[name][(page_type, project_id)].append(widget)


	def qapplication(self):
		from qshot.qt import QtGui, QtCore, Qt
		return QtGui.QApplication.instance() or QtGui.QApplication([])

	def __dialogs(self): pass

	def show_question(self, question, title='Question', default_yes=True):
		from qshot.qt.QtGui import QMessageBox
		reply = QMessageBox.question(self.window, title, question,
	                                    QMessageBox.Yes | QMessageBox.No,
	                                    [QMessageBox.No, QMessageBox.Yes][default_yes])
		return reply == QMessageBox.Yes


	def show_question2(self, text, title='Question',
	                   informative_text = '',
	                   detailed_text = '',
	                   default_button = None,
	                   buttons = None,
	                   move_to_cursor = True,
	                   move_to_widget = False):
		from qshot.qt import QtGui, QtCore
		default_button = default_button or QtGui.QMessageBox.Yes
		buttons = buttons or QtGui.QMessageBox.Yes | QtGui.QMessageBox.No

		msg = QtGui.QMessageBox(self.window)
		if detailed_text:
			msg.setDetailedText(detailed_text)
		if informative_text:
			msg.setInformativeText(informative_text)
		if text:
			msg.setText(text)

		msg.setStandardButtons(buttons)
		msg.setDefaultButton(default_button)
		msg.setIcon(QtGui.QMessageBox.Question)
		sizeHint = msg.sizeHint()
		msg.resize(sizeHint)
		if move_to_widget:
			msg.move(moveTo.mapToGlobal(move_to_widget.pos()))
		if move_to_cursor:
			cpos = QtGui.QCursor.pos()
			msg.move(QtCore.QPoint(cpos.x() - sizeHint.width()/2, cpos.y()))
		x = msg.exec_()
		return x

	def _show_messagebox(self, level, message, title=''):
		#self.__log.debug('%s %s' % (level, message))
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

##		msgBox = QtGui.QMessageBox(self)
##		msgBox.setText('Fuck yeah, man!')
##		msgBox.addButton(QtGui.QPushButton('Awesome'), QtGui.QMessageBox.RejectRole)
##		msgBox.addButton(QtGui.QPushButton('Nice'), QtGui.QMessageBox.NoRole)
##		msgBox.addButton(QtGui.QPushButton('Qshot Rulez'), QtGui.QMessageBox.YesRole)
##		msgBox.addButton(QtGui.QPushButton("Nice going, daddy'o"), QtGui.QMessageBox.AcceptRole)
##		#msgBox.addButton(QtGui.QPushButton('Ok'), QtGui.QMessageBox.RejectRole)
##		import pprint
##		msgBox.setDetailedText(pprint.pformat(result))
##		ret = msgBox.exec_()


	def show_info(self, message, title=''):
		self._show_messagebox('info', message, title)

	def show_warning(self, message, title=''):
		self._show_messagebox('warn', message, title)

	def show_error(self, message, title='', raise_exception=False):
		if isinstance(message, Exception):
			if not title:
				self._show_messagebox('critical', message.message,
				                      message.__class__.__name__)
			else:
				self._show_messagebox('critical', repr(message), title)
		else:
			self._show_messagebox('critical', message, title)
		if raise_exception:
			self.app.raise_exception(exception)
		else:
			self.app.report_exception()

	def show_traceback(self, exception, raise_exception=False):
		"""
		Show a big and scary dialog to the user displaying a complete traceback
		and the exception text. Then re-raise the actual exception.
		"""
		# todo: Show a slightly more friendly gui, with traceback text hidden by default.
		from qshot.qt import QtGui
		exception_message = unicode(exception)
		message = unicode('%s: %s' % (exception.__class__.__name__, exception_message))

		from qshot.lib.error_handling import stacktrace
		stack = stacktrace(exception)

		if 'stacktrace_window' not in self.registry.things:
			import qshot.programs.dragon.create_take_gui as crui
			dlg = crui.AngryBobby(self.window)#, showDialog=False)
			dlg.resize(700, 350)
			self.registry.things['stacktrace_window'] = dlg

		dlg = self.registry.things['stacktrace_window']
		dlg.update(exception.__class__.__name__, exception_message, '\n'.join(stack))
		dlg.show()

		self.app.raise_exception(exception)

	def hidePopupThing(self):
		if self.registry.things['popupThing']:
			from qshot.qt import isdeleted
			if not isdeleted(self.registry.things['popupThing']):
				self.registry.things['popupThing'].hide()
				self.registry.things['popupThing'].deleteLater()

	def showPopupThing(self, message, timeout=4000, parent=None,
	                   underMouse=False, point=None, dev=False,
	                   closable=False, undoable=False, undo_callback=None):
		# Moved from Qshot MainWindow
		##self._log.debug('')
		from qshot.qt import QtCore
		import qshot.qt.gpl.message as pop
		window = self.window
		self.hidePopupThing()

		if not message:
			# just keep popup hidden
			return None
		if dev and 'qshot-dev' not in __file__:
			return # huh?

		if timeout<100:
			warnings.warn('popup timeout is in microseconds')

		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if closable or undoable:
			message += ' <img src=":/icons/transparent.png"> '
			if undoable:
				message += '<a href="Undo">Undo</a> <img src=":/icons/transparent.png"> '
			if closable:
				message += '<a href="X"><img src=":/icons/close.png"></a>'

		if underMouse or point not in (None,False):
			parent = parent or window
			popup = pop.PopupMessageWidget(parent)
			popup.showMessage(message, timeout=timeout)
			if point is not None:
				point = parent.mapFromGlobal(point)
				popup.updatePosition(point=point)
			else:
				popup.updatePosition(underMouse=True)
			self.registry.things['popupThing'] = popup

		else:
			# Fix later: this will only work with Qshot mainWindow
			parent = parent or window.gui.top_navBar_scrollAreaWidgetContents#.centralWidget()
			popup = pop.PopupMessageWidget(parent)
			popup.showMessage(message, timeout=timeout)
			left_pos = (parent.width()/2) - (popup.width()/2)
			popup.updatePosition(QtCore.QPoint(left_pos, 10))

		self.registry.things['popupThing'] = popup

		if undoable and undo_callback:
			popup.linkActivated.connect(lambda *x: self.showPopupThing(''))
			popup.linkActivated.connect(undo_callback)
		return popup

	def __misc_gui(self): pass

	def setBusyCursor(self, restore=None):
		"""Set the cursor to BusyCursor on App's window. Optionally run a timer
		that restores to ArrowCursor after given amount of time (in milliseconds),
		in case something fails in the calling code, so that the cursor is never
		restored there"""
		from qshot.qt import Qt, QtCore
		self.window.setCursor(Qt.BusyCursor)
		if restore:
			if not isinstance(restore, int):
				raise TypeError('restore argument must be int')
			if restore < 10:
				print('Application.setBusyCursor(): Maybe you should try milliseconds')
			QtCore.QTimer.singleShot(restore,
			                         lambda: self.window.setCursor(Qt.ArrowCursor))

	def setArrowCursor(self):
		from qshot.qt import Qt
		self.window.setCursor(Qt.ArrowCursor)

	def apply_dark_scheme(self, scheme=SCHEME, plastique=True, applyPalette=True, refresh=False):
		if refresh:
			import qshot.configg.colors.dark as darkcss
			css = darkcss.default_stylesheet(reload_css=True)
			self.window.setStyleSheet(css)
			return

		import qshot
		import qshot.qt.style
		if _IS_MAYA or 'houdini' in sys.executable:
			return
		if _qshot_bootstrap.WINDOW_APP_GUI_REFACTOR:
			widget = self
		else:
			widget = (self.window.centralWidget() \
				      if hasattr(self.window, 'centralWidget') else self.window)
		timing = qshot.qt.style.applyStyle(widget, scheme, applyPalette)
		self._timing['scheme'] = timing

	def set_widget_stylesheet(self, name, widget, *args, **kwargs):
		import weakref
		import qshot.configg.gui

		if qshot.configg.gui.SCHEME == 'light':
			import qshot.configg.colors.light_stylesheet as stylesheet
		else:
			import qshot.configg.colors.dark_stylesheet as stylesheet

		# This is too much: Register the widget so that we can dynamically change the stylesheet.
		# Im sure we should use a global stylesheet for this and just reapply it
		# Deal with later - keeping this as a reminder
		styled = self.registry.styled_widgets
		styled.setdefault(name, {})
		if str(widget) not in styled[name]:
			styled[name][str(widget)] = [weakref.proxy(widget), None]

		if name in ('greyButton', 'greyButton2', 'blueButton'):
			import qshot.config2.color as colorconf
			style = colorconf.BUTTON_CSS[name]
		else:
			style = getattr(stylesheet, name, None)

		if not style:
			warnings.warn('No stylesheet named %s exists' % name)
		else:
			if callable(style):
				style = style(*args, **kwargs)
			widget.setStyleSheet(style)
		self.registry.styled_widgets[name][str(widget)][1] = style
		return style

	# debug things
	def show_shell(self):
		'''Add a spyderlib internalShell'''
		# todo: Use Maya Scripteditor inside Maya?
		# todo: support blur banana?
		import qshot
		qshot.ROOT
		if not any(['spyderlib-py26' in p for p in sys.path]):
			sys.path.append(qshot.ROOT_EXTERNAL+'/spyderlib-py26')
		#commands = commands or ['from pprint import pprint']
		#try:
		import spyderlib.widgets.internalshell as shell
	##	except:
	##		parent.dialog('Error', 'spyderlib is not installed')
	##		return

		if 'shell' not in self.registry.things:
			import qshot
			import qshot.icons2 as qicons
			#parent.dockWidget = QtGui.QDockWidget("Python Shell")

			#import qshot.qt.all as q
			from qshot.qt import QtGui, QtCore, Qt
			window = QtGui.QMainWindow(self.window)
			window.resize(600, 500)
			window.setWindowTitle("Qshot Shell")
			window.setWindowIcon(qicons.icons.command_prompt_16.QIcon)

			widget = QtGui.QWidget(window)
			lay = QtGui.QVBoxLayout()
			widget.setLayout(lay)
			window.setCentralWidget(widget)
			widget.setContentsMargins(0,0,0,0)
			lay.setContentsMargins(0,0,0,0)

			shellWidget = shell.InternalShell(window,
				                              namespace = self._shell_globals(),
				                              commands = ['refreshGlobals(True)'])
			self.window.shellWidgetPythonSPYDER = shellWidget
			lay.addWidget(shellWidget)

			butt = QtGui.QPushButton("Refresh Globals")
			butt.clicked.connect(self._shell_globals)
			lay.addWidget(butt)
			#parent.dockWidget.setWidget(parent.pythonShell)

			#dockArea = 2 # http://developer.qt.nokia.com/doc/qt-4.8/qt.html#DockWidgetArea-enum
			#parent.window.addDockWidget(Qt.DockWidgetArea(dockArea), parent.dockWidget)
			window.show()
			self.registry.things['shell'] = window

	def show_scripteditor(self):
		# Add a Shotgun Console widget
		if 'scripteditor' not in self.registry.things:
			import qshot.qt.tank.qshot_console as cons
			self.registry.things['scripteditor'] = cons.showInQshot(self.window, self.app)
		self.registry.things['scripteditor'].show()
		return self.registry.things['scripteditor']


	def __debug_stuff(self): pass

	def orphan_widgets(self, print_=True):
		widgets = []
		from qshot.qt import QtGui
		for x in QtGui.QApplication.topLevelWidgets():
			if not isinstance(x, (QtGui.QMenu, QtGui.QMainWindow)):
				if print_:
					print(str(x).ljust(60,'.')+x.objectName())
				widgets.append(x)
		if not print_:
			return widgets

	def _shell_globals(self, print_=False):
		import qshot
		glob = {
		    'qshot':  qshot,
		    'gui':    self,
		    'qs':     self.app,
		    'app':    self.app,
		    'window': self.window,
		    'refreshGlobals': self._shell_globals
		}
		if print_:
			print ('Welcome to the Qshot Shell.'
			       '\nA couple of globals - press the Refresh Globals button to update:'
			       '\napp ({app})'
			       '\ngui ({app})'
			       '\nwindow ({window})').format(**glob)
		return glob

	def build_reload_button(self):
		import qshot.lib.debug
		return qshot.lib.debug.build_reload_button(self.window)

	def build_wing_button(self, parent=None):
		import qshot.lib.debug
		return qshot.lib.debug.build_wing_button(parent or self.window)

	_vlc_widget = None
	_destroy_vlc = True
	def vlc_widget(self, parent):
		parent = self.window#.centralWidget()
		if self._destroy_vlc:
			import qshot.qt.mediaviewer.vlc.gui as vlcgui
			widget = vlcgui.PlayerWidget(parent, self)
			return widget
		elif not self._vlc_widget:
			import qshot.qt.mediaviewer.vlc.gui as vlcgui
			self.__class__._vlc_widget = vlcgui.PlayerWidget(parent, self)
		return self._vlc_widget

	def data_changed(self, **args):
		# Some Qshot specific hacking here. We gonna fix this soonishly
		# Do stuff after Api.set_column_value etc has been called.
		#Not sure how to implement this yet.
		if hasattr(self.window, 'data_changed'):
			self.window.data_changed(args)

Application._gui_class = Gui


class Api(object):
	data_source = 'api'
	def __init__(self, app):
		self.app = app # app ok
		self.registry_find = []
		self.registry_set_column_value = []
		import qshot.api as api

		self._api = api
		self._db = api.db
		self._requests = api.requests
		self._find = api.find

	def select(self, table, columns, where, group_by='', order_by='code'):
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		return self._db.select(table, columns, where,
		                            group_by, order_by, _secret_arg='3jkedjeie')

	def set_column_value(self, entity_type, ids, column, value, return_type):
		args = locals().copy(); del args['self'], args['return_type']
		self.registry_set_column_value.append([entity_type, ids, column, value])

		args['result'] = self._db.set_column_value(**args)
		self.app.gui.data_changed(what='set_column_value', **args)
		return args['result']

	def find(self, *args, **kwargs):
		self.registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		return self._find(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		self.registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		return self._api.find_one(*args, **kwargs)

	def set_task_value(self, link_type, link_id, step, **kwargs):
		from qshot.sql.model import Task
		link_column = getattr(Task, link_type.lower()+'_id')
		tasks = Task.find(link_column==link_id, Task.step==step)
		if not tasks:
			import qshot.api.task as api_task
			task = api_task.create_task({'entity_type': link_type, 'id': link_id},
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
##		sqh.execute(*args, **kwargs)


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
			self.registry.things['tags'] = api_cache.Tags
		return self.registry.things['tags']

	# notebranch
	def update_and_get_and_stuff(self, what, insert_values=None):
		if what=='tags':
			if not self.registry.things['tags'] or insert_values:
				import qshot.api.cache as api_cache
				self.registry.things['tags'] = api_cache.Tags
				if insert_values:
					api_cache.Tags.insert(**insert_values)
			return self.registry.things['tags']

	def ensure_we_have_the_cache_hohey(self, project):
		self

	def get(self, what):
		return self.tags

	@property
	def projects(self):
		if not self._projectcache:
			import qshot.api.cache
			self._projectcache = qshot.api.cache.ProjectCache()
		return self._projectcache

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

def get_app_from_parent(widget):
	i = 0
	while 1:
		for damn_mess in ('app','APP','appx','app2018','app18'):
			if hasattr(widget, damn_mess):
				APP = getattr(widget, damn_mess)
				isinstance(APP, Application)
				if not APP:
					raise RuntimeError('APP')
				return APP

		widget = widget.parent()
		if widget is None:
			return None
		i += 1
		if i==100:
			raise RuntimeError('APP')

def connect_to_app2(widget, app=None, name='', persistent=True):
	#if not app:
	#	app = get_app_from_parent(widget)
	if not app:
		raise TypeError('app is None')

	# this doesnt work properly with restarting:
	if not isinstance(app, Application) \
	   and not any([x in str(app) for x in ('PublishApp','QcutApp','QshotApp')]):
		raise TypeError('app')

	if not name:
		name = str(widget).split(' ')[0][1:]
	app.register_widget(name, widget, persistent)
	return app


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

def app_factory(id, window, appplication_class=Application):
	fuckApp = appplication_class(parent_widget=window,
	                             id=ConfigTestWindow.__id__)
	import qshot.gui.main_config as main_config
	conf = main_config.GuiConfig(None, fuckApp)
	if window:
		qshot.core.connect_to_app2(window, fuckApp, name)
		fuckApp.window = window
	return fuckApp

def _init_class(name, app, **kwargs):
	# trying out a few things - factory and such
	if name not in app._classes:
		if name.capitalize() not in  globals() and name=='registry':
			cls = app._classes[name] = AppRegistry
		else:
			cls = app._classes[name] = globals()[name.capitalize()]
	elif isinstance(app._classes[name], str):
		cls = app._classes[name] = globals()[name.capitalize()]
	else:
		cls = app._classes[name]
	return cls(app, **kwargs)
##			cls.__id__ = id
##		return object.__new__(cls)

##if __name__=='__main__':
##	context = Context(['Project', u'elias', 1001],
##	                  ['Asset', u'big_blinky', 6632], [], [],
##	                  'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')
##	context2 = eval("Context(['Project', u'elias', 1001], ['Asset', u'big_blinky', 6632], [], [], 'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')")
##	assert context.__repr__() == context2.__repr__()
