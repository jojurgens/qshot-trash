# This module is located outside the main qQshot filder, so that we can import it fast as fuck
raise DeprecationWarning('Qshot 2.x only - use qshot.core')
import os, sys, time
import UserDict
import inspect
import UserDict
import warnings

"""
C:\qvisten_pipeline\programfiles\rv\src\python\sgtk\bundle_cache\manual\tk-multi-importcut\v1.0.33\python\tk_multi_importcut\edl_cut.py
C:\qvisten_pipeline\programfiles\rv\src\python\sgtk\bundle_cache\manual\tk-core\v1.0.33\python\tank\context.py
"""

# ------------------------------------------------------------------------------
# Set the default Qt version. This will be switched automatically to PySide
# inside Maya/Nuke when Qt is imported. To force using PySide with standalone
# Python, change this here
_executable = sys.executable.lower()
QT_VERSION = 'PyQt5' if 'qt5' in _executable else 'PyQt4'

if _executable.endswith('rv.exe'): # os.name!
	import qshot_rv.rv_gui # ...rv\plugins\Python\qshot_rv\rv_qshot.py
	QT_VERSION = qshot_rv.rv_gui.QT_VERSION
elif any([x in _executable for x in ('maya2017', 'maya2018', 'nuke11')]):
	QT_VERSION = 'PySide2'
elif any([x in _executable for x in ('MAYA SCHMAYA', 'hiero', 'nuke')]):
	QT_VERSION = 'PySide'

_PYQT    = QT_VERSION.startswith('PyQt')
_PYQT4   = QT_VERSION=='PyQt4'
_PYQT5   = QT_VERSION=='PyQt5'
_PYSIDE  = QT_VERSION.startswith('PySide')
_PYSIDE1 = QT_VERSION=='PySide'
_PYSIDE2 = QT_VERSION=='PySide2'
_QT5 = _PYQT5 or _PYSIDE2

MAYA = 'maya' in _executable
del(_executable)

# ------------------------------------------------------------------------------
# Core gui configs
SCHEME = 'dark'
# ------------------------------------------------------------------------------

_version_txt = os.path.dirname(__file__) + '/version.txt'
if not os.path.exists(_version_txt):
	_version_txt = os.path.dirname(os.path.dirname(__file__)) + '/version.txt' # cxfreeze

def _get_version_info():
	try:
		_FILE = open(_version_txt, 'r')
		_text = _FILE.read().split('\n')
		_FILE.close()
		__version__	 = _text[0].strip()
		__detailed_version__  = _text[1].strip()
		__doc_version__  = _text[2].split(':')[-1].strip()
		__release_date__  = _text[3].split(':')[-1].strip()
	except:
		__version__ = '3.0-beta13'
		__detailed_version__  = '3.0-FUCK'
		__doc_version__ = '3.0'
		__release_date__ = '?'
	return (__version__, __detailed_version__,
	        __doc_version__, __release_date__)
(__version__, __detailed_version__,
 __doc_version__, __release_date__) = _get_version_info()

__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'
__packagename__ = 'Qshot'
__previous_version__ = '3.0'
__version_string__ = '%s' % __version__



class Engine(object):
	__version__ = __detailed_version__

	def __init__(self, errorlogger=''):
		self._applications = []
		self._database_config = None
		if errorlogger=='rollbar':
			self.add_errorlogger2(attach=True, swallow_stdout=False)
		else:
			self.errorlogger = None

		# If running from a pyw file, disable stdout, as this can sometimes cause
		# 'Bad File Descriptor' errors
		if 'pythonw' in sys.executable:
			self._swallow_stdout()


	@property
	def database_config(self):
		if not self._database_config:
			import database_config
			self._database_config = database_config.get_config()
		return self._database_config

	def execute_command(self, operation, args, app):
		if hasattr(self, operation):
			getattr(self, operation)(args, app)
		elif operation == 'megaLoad':
			pass # swallowed
		else:
			raise RuntimeError("Unknown operation: '%s'" % operation)

	def show_logwindow(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.show_logwindow()
		#except UserWarning:

	def wing_debug(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.wing()

	def reload_scripts(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.reload_scripts()

	def add_errorlogger(self, logger, attach, swallow_stdout, **kwargs):
		self.add_errorlogger2(attach, swallow_stdout, **kwargs)

	def add_errorlogger2(self, attach, swallow_stdout, **kwargs):
		self.errorlogger = ErrorLogger(**kwargs)
		if attach:
			self.errorlogger.attach_rollbar(swallow_stdout=swallow_stdout)


	def _swallow_stdout(self):
		"""
		Disable stdout (printing). This is the default when running with pythonw,
		as printing can sometimes cause 'Bad File Descriptor' errors."""
		class SwallowStdOut:
			def write(self, string):
				string #breakpoint
			def close(self):
				pass
			def flush(self):
				pass
		self._original_sys_stdout = sys.stdout
		sys.stdout = SwallowStdOut()




# notebranch -----------------------------------------------------------------------
class AppRegistry(object):
	def __init__(self, app):
		self.app = app # app ok


def restart_app(current):
	import qshot.entities.note.note_application as note_application
	reload(note_application) # ok
	app = note_application.NoteGuiApp()
	for k in app._preserve_attrs:
		setattr(app, k, getattr(current, k))
	current.window.NoteApp = app
	current.form.NoteApp = app

	if app._parent_widget:
		app._parent_widget.APP = app

	for widget in app._connected_widgets:
		if hasattr(widget, 'note_signal'):
			widget.note_signal.disconnect()
			widget.note_signal.connect(lambda x: app.execute_command(x))
	current.__dict__ = {}

	return app


def connect_to_app(widget, app, mega=None):
	if not app:
		import qshot
		qshot.core.get_app_from_parent(widget)
	app._connected_widgets.append(widget)
	if mega:
		assert app is mega
	return app
# /notebranch -----------------------------------------------------------------------


class Application(object):
	__version__ = __detailed_version__
	__id__ = None #qshot.__id__[0], qshot.__id__[1]+'-PublishedWindow3'
	#_log = loggers.register_logger(_LOGNAME+'.Application')


	def __init__(self, app=None,
	             parent_widget=None,
	             projectname='',
				 engine=None, errorlogger='',
	             save_settings_on_close=False,
	             application_id = None,
	             app_id_2018 = None):
		loc = locals().copy()
		import qshot._compat.app_compat as app_compat
		app_compat.App__init__(**loc)

		self._preserve_attrs = ['_parent_app', '_parent_widget', 'THINGS',
		                        'PAGES', 'SUBPAGES', 'APP_WIDGETS', 'window',
		                        '_styled_widgets', 'window', 'project',
		                        '_connected_widgets']
		if app:
			self._parent_app = app
			self._parent_app.__dict__.setdefault('_child_apps', [])
			self._parent_app._child_apps.append(self)
			self.engine = engine or app.engine
		else:
			self._parent_app = None
			self.engine = Engine(errorlogger=errorlogger)
		self.engine._applications.append(self)
		self._default_project = projectname

		# Stupid dict that Qshot gui needs. Dont remember
		self.PAGES_COMPLETE = {}

		if MAYA and not parent_widget:
			from qshot.qt import getWindowParent
			self._parent_widget = getWindowParent()
		else:
			self._parent_widget = parent_widget

		self.THINGS = {'popupThing':None}
		self.PAGES = {}
		self.SUBPAGES = {}
		self.APP_WIDGETS = {}
		self.project = None
		self.window = None
		self._styled_widgets = {}
		self._connected_widgets = []
		self._dbconfig = None
		self._commands = {}
		self.api = ApiConnector(self)
		# Let's see what happens if we delay this
		self.api = ApiConnector(self)
		self.project = self._startup_get_project(projectname or 'kutoppen') # 2.7 merge
		self.context = None
		self.cache = Cache(self)
		self._install_commands()



	@property
	def dbconfig(self):
		import qshot.api.config2 as api_config2
		return api_config2.Config2()
##		if not self._dbconfig:
##			import qshot.api.config2 as api_config2
##			self._dbconfig = api_config2.Config2()
##		return self._dbconfig


	def _save_preferences(self):
		self.preferences2018.save()

	def set_context(self, entity, project=None, task=None, version=None,
	                step='', path='', **swallow):
		self._log.debug('set_context %s' % entity)
		#self.logEntry('set_context')
		if entity is None:
			self.context = None
		else:
			self.context = self.get_context(entity, project, task, version,
			                                step, path, **swallow)

		if self.window:
			self.window.context = self.context
			self.window._onContextChanged()

		return self.context

	def get_context(self, entity, project=None, task=None, version=None,
	                step='', path='', **swallow):
		"""
		Returns a context for the given entity - and task and version when passed.
		The context is *not* set as the app-wide context. Use ``Application.set_context()`` for that."""
		if not project:
			project = entity['project']
		if not path and 'filepath' in swallow:
			warnings.warn('set_context() passed filepath instead of path')
			path = swallow['filepath']
		from qshot.context import Context
		context = Context(entity, project, task, version, step, path)
		return context

	def clear_context(self):
		self._log.debug('')
		self.context = None

	def context_from_path(self, path, caller='', errors='strict'):
		# maybe all this context stuff belongs in qshot.__init__
		import qshot.context
		return qshot.context.context_from_path(path, caller=caller, errors=errors)

	def entity_from_path(self, path, errors='strict', caller=''):
		# maybe all this context stuff belongs in qshot.__init__
		import qshot.context
		return qshot.context.context_from_path(path, caller=caller, errors=errors)

	def set_project(self, project):
		self._log.info(str(project))
		if isinstance(project, basestring):
			raise TypeError('project')
		self.project = project
		self.set_context(project, project)
		self.saveSettings()

	def __commands(self): pass

	def _install_commands(self):
		"""Implement in subclass"""
		self._commands = Commands()

	def execute_command(self, operation, args=None):
		# Very hacky way of extracting debug info from window/pages
		if hasattr(self, 'window') and hasattr(self.window, '_debug_info'):
			try:
				ERRLOG_window = self.window._debug_info()
			except Exception as err:
				ERRLOG_error = err

		if operation=='subTabs_lazyWidgetBuilt':
			print '3939329 subTabs_lazyWidgetBuilt'
			return

		if hasattr(self, operation):
			func = getattr(self, operation)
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

		elif self._commands and operation in self._commands._commands:
			self._execute_with_catch(self._commands._execute_command, operation, **args)

		elif operation == 'restart_app':
			# notebranch
			restart_app(self)
		else:
			self._execute_with_catch(self.engine.execute_command, operation, args, self)

	def _execute_with_catch(self, func, *args, **kwargs):
		if 'qshot-dev' in __file__:
			func(*args, **kwargs)
		else:
			try:
				func(*args, **kwargs)
			except UserWarning as err:
				self.show_warning(unicode(err))
			except Exception as err:
				err_name = err.__class__.__name__
				if 'IntegratorFileMissingError' in err_name\
				   or 'IntegratorFolderMissingError' in err_name:
					self.show_warning(unicode(err))
				else:
					self.show_error(unicode(err), err_name)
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

	def __gui(): pass

	def build_gui(self, parent=None):
		"""Implement in subclass"""
		raise Exception('No gui implemented on %s' % self)


	def show(self):
		if not self.window:
			self.build_gui()
			self.apply_dark_scheme()
		self.window.show()
		# maybe do like this:
		##if self.window.isMinimized():
		##	self.window.showNormal()
		##self.window.raise_()

	def qapplication(self):
		from qshot.qt import QtGui, QtCore, Qt
		return QtGui.QApplication.instance() or QtGui.QApplication([])

	def apply_dark_scheme(self, plastique=True):
		if MAYA:
			return
		import qshot.configg.gui
		tm = time.time()
		if SCHEME == 'light':
			import qshot.configg.colors.light
			plastique = False
			#stylesheet = qshot.configg.colors.light.default_stylesheet()
			#self.window.setStyleSheet(stylesheet)
			import qshot.qt.darkscheme as darkscheme
			darkscheme.applyScheme(self.window.centralWidget(), style=None)
		else:
			import qshot
			#if not qshot.core.SCHEME=='light':
			if 'rv' not in sys.executable:
				import qshot.qt.darkscheme as darkscheme
				widget = self.window
				if hasattr(self.window, 'centralWidget'):
					widget = self.window.centralWidget()
				darkscheme.applyScheme(widget, style=None)

				import qshot.configg.colors.dark as darkcss
				css = darkcss.default_stylesheet()
				self.window.setStyleSheet(css)
		if plastique:
			if _PYQT5:
				self.qapplication().setStyle('Fusion')
			else:
				self.qapplication().setStyle('Plastique')
		if time.time()-tm > 0.2:
			print 'SLOW: Apply scheme: %s sec, plastique=%s' % (round(time.time()-tm, 3), plastique)

	def set_widget_stylesheet(self, name, widget, *args, **kwargs):
		import weakref
		if SCHEME == 'light':
			import qshot.configg.colors.light_stylesheet as stylesheet
		else:
			import qshot.configg.colors.dark_stylesheet as stylesheet
		self._styled_widgets.setdefault(name, {})
		if str(widget) not in self._styled_widgets[name]:
			self._styled_widgets[name][str(widget)] = [weakref.proxy(widget), None]

		style = getattr(stylesheet, name, None)
		if not style:
			warnings.warn('No stylesheet named %s exists' % name)
		else:
			if callable(style):
				style = style(*args, **kwargs)
			widget.setStyleSheet(style)
		self._styled_widgets[name][str(widget)][1] = style
		return style

	def exec_(self, exit_on_close=True, dark_scheme=True, plastique=True, splashscreen=None):
		qapp = self.qapplication()
		if not self.window:
			self.build_gui()
			#if not self.window:
			#	raise RuntimeError('The build_gui() method did not return a Qt widget')
			if dark_scheme:
				self.apply_dark_scheme()
			if splashscreen:
				splashscreen.hide()
			self.window.show()
		if MAYA:
			warnings.warn('Cannot call QApplication.exec_() in Maya')
		elif exit_on_close:
			sys.exit(qapp.exec_())
		else:
			qapp.exec_()

	def orphan_widgets(self, print_=True):
		widgets = []
		from qshot.qt import QtGui
		for x in QtGui.QApplication.topLevelWidgets():
			if not isinstance(x, (QtGui.QMenu, QtGui.QMainWindow)):
				if print_:
					print str(x).ljust(60,'.')+x.objectName()
				widgets.append(x)
		if not print_:
			return widgets

	def __user_interaction(): pass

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

	def show_error(self, message, title=''):
		if isinstance(message, Exception):
			if not title:
				self._show_messagebox('critical', message.message,
				                      message.__class__.__name__)
			else:
				self._show_messagebox('critical', repr(message), title)
		else:
			self._show_messagebox('critical', message, title)

	def show_traceback(self, exception):
		"""
		Show a big and scary dialog to the user displaying a complete traceback
		and the exception text. Then re-raise the actual exception.
		"""
		# todo: Show a slightly more friendly gui, w traceback text hidden by default.
		from qshot.qt import QtGui
		message = u'%s: %s' % (exception.__class__.__name__,
	                          unicode(exception))

		from qshot.lib.error_handling import stacktrace
		stack = stacktrace(exception)

		if 'stacktrace_window' not in self.THINGS:
			import qshot.programs.dragon.create_take_gui as crui
			dlg = crui.AngryBobby(self.window)#, showDialog=False)
			dlg.resize(700, 350)
			self.THINGS['stacktrace_window'] = dlg

		dlg = self.THINGS['stacktrace_window']
		dlg.update(exception.__class__.__name__,
		           unicode(exception), '\n'.join(stack))
		dlg.show()

		self.raise_exception(exception)


	def hidePopupThing(self):
		if self.THINGS['popupThing']:
			from qshot.qt import isdeleted
			if not isdeleted(self.THINGS['popupThing']):
				self.THINGS['popupThing'].hide()
				self.THINGS['popupThing'].deleteLater()


	def showPopupThing(self, message, timeout=4000, parent=None,
	                   underMouse=False, point=None, dev=False,
	                   closable=False, undoable=False, undo_callback=None):
		# Moved from Qshot MainWindow
		#self._log.debug('')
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
			self.THINGS['popupThing'] = popup

		else:
			# Fix later: this will only work with Qshot mainWindow
			parent = parent or window.gui.top_navBar_scrollAreaWidgetContents#.centralWidget()
			popup = pop.PopupMessageWidget(parent)
			popup.showMessage(message, timeout=timeout)
			left_pos = (parent.width()/2) - (popup.width()/2)
			popup.updatePosition(QtCore.QPoint(left_pos, 10))

		self.THINGS['popupThing'] = popup

		if undoable and undo_callback:
			popup.linkActivated.connect(lambda *x: self.showPopupThing(''))
			popup.linkActivated.connect(undo_callback)
		return popup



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
				print 'Application.setBusyCursor(): Maybe you should try milliseconds'
			QtCore.QTimer.singleShot(restore,
			                         lambda: self.window.setCursor(Qt.ArrowCursor))

	def setArrowCursor(self):
		from qshot.qt import Qt
		self.window.setCursor(Qt.ArrowCursor)


	def __rollbar(self): pass

	def report_exception(self, exc_info=None, extra_data=None,
		                 request=None, payload_data=None, level=None,
	                     print_=False, ignore_if_attached=False):
		"""Helper method for calling ``Engine.errorlogger.report_rollbar_exception``"""
		args = locals().copy()
		del(args['self'])
		if not self.engine.errorlogger:
			self.engine.add_errorlogger('rollbar', attach=True)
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
			self.engine.add_errorlogger('rollbar', attach=False)
		if args.pop('test'):
			args.update({'extra_data': {'extra_data':123},
			            'payload_data': {'payload_data':123}})
		self.engine.errorlogger.report_rollbar_message(**args)



	def __data(): pass
	# Not quite sure if these belong here, or should be on QshotApp class
	# QLoadApp needs ``set_value``

	def set_value(self, entity_type, ids, key, value):
		"""Set value on given column on one or many rows"""
		return self.api.set_value(entity_type, ids, key, value)

	def select(self, *args, **kwargs): # deprecate?
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		return self.api.select(*args, **kwargs)

	def execute_query(self, *args, **kwargs):
		"""Execute an Sql query"""
		return self.api.execute(*args, **kwargs)

	def find(self, *args, **kwargs):
		return self.api.find(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		return self.api.find_one(*args, **kwargs)

	def validate(self, *args, **kwargs):
		"""Data validator. Must be implemented in child class"""
		return True



	def __data(): pass
	# Not quite sure if these belong here, or should be on QshotApp class
	# QLoadApp needs ``set_value``

	# notebranch -----------------------------------------------------------------------
	def set_value(self, entity_type, ids, key, value):
		"""Set value on given column on one or many rows"""
		return self.api.set_value(entity_type, ids, key, value)

	def select(self, *args, **kwargs): # deprecate?
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		return self.api.select(*args, **kwargs)

	def execute_query(self, *args, **kwargs):
		"""Execute an Sql query"""
		return self.api.execute(*args, **kwargs)

	def find(self, *args, **kwargs):
		return self.api.find(*args, **kwargs)

	def find_one(self, *args, **kwargs):
		return self.api.find_one(*args, **kwargs)

	def validate(self, *args, **kwargs):
		"""Data validator. Must be implemented in child class"""
		return True

	def __settings(): pass

	def save_preferences(self):
		import qshot._compat.app_compat as app_compat
		app_compat.App_save_preferences(self)

	def saveSettings(self, window=False):
		if hasattr(self, '__id__'):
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
				print 'Application.saveSettings failed'

	def restoreSettings(self):
		if getattr(self, '__id__', None):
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
	# /notebranch ----------------------------------------------------------------------


	@property
	def default_project(self): # move to qshot.app
		if isinstance(self._default_project, basestring):
			projectname = self._default_project
			self._default_project = None
		else:
			projectname = None

		if not self._default_project:
		#def _startup_get_project(self, projectname):
		from qshot.qt import QtCore
		qsettings = QtCore.QSettings(*self.__id__)
		if not projectname:
			if qsettings.value('app'):
				# notebranch
				try:
					projectname = qsettings.value('app')['projectname']
				except TypeError: # PySide QVariant
					projectname = ''

			if isinstance(projectname, basestring):
				self._default_project = {'code': projectname}
			elif projectname:
				self._default_project = projectname
			else:
				from qshot._config import default_projects
				return default_projects['elias']
		return self._default_project

	def _startup_get_project(self, projectname):
##		from qshot.qt import QtCore
##		qsettings = QtCore.QSettings(*self.__id__)
##		if not projectname:
##			if qsettings.value('app'):
##				# notebranch
##				try:
##					projectname = qsettings.value('app')['projectname']
##				except TypeError: # PySide QVariant
##					projectname = ''

		self.project = None
		if isinstance(projectname, basestring):
			self.project = {'code': projectname}
		elif projectname:
			self.project = projectname
		else:
			self.project = {'code': 'knutsen'}
			##	self.project = None
		return self.project

	def restart(self):
		pass


	def shutdown(self):
		# Reset self.__dict__ to remove any references to Qt objects,
		# in order to avoid crashes when Python exits.
		# Todo? Close threads?
		self.__dict__  = {}
		#from qshot.qt import QtGui, QtCore
##		def remove_qt_refs(data):
##			if isinstance(data, list):
##				for i, x in enumerate(data):
##					if isinstance(x, (QtGui.QWidget, QtCore.QObject)):

##		for k in ('APPS', 'SUBPAGES', 'THINGS', 'app_widgets', 'global_config',
##		          'window'):
##			self.__dict__[k] = None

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

		if 'shell' not in self.THINGS:
			import qshot.icons2 as qicons
			# init shellX
			#glob = globals().copy()
			#import pprint
			import qshot
			#glob['qs'] = parent

			self._shell_globals()
			#glob['refreshGlobals'] = refresh_globals_function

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
			self.THINGS['shell'] = window

	def _shell_globals(self):
		self


	def build_reload_button(self):
		import qshot.lib.debug
		return qshot.lib.debug.build_reload_button(self.window)

	def build_wing_button(self, parent=None):
		import qshot.lib.debug
		return qshot.lib.debug.build_wing_button(parent or self.window)

	_vlc_widget = None
	_destroy_vlc = True
	def vlc_widget(self, parent, showFilmstrip=False):
		parent = self.window#.centralWidget()
		if self._destroy_vlc:
			import qshot.qt.mediaviewer.vlc as vlc
			if showFilmstrip:
				widget = vlc.PlayerWithFilmstrip(parent, self)
			else:
				widget = vlc.PlayerWidget(parent, self)
			return widget
		elif not self._vlc_widget:
			import qshot.qt.mediaviewer.vlc.gui as vlcgui
			self.__class__._vlc_widget = vlcgui.PlayerWidget(parent, self)
		return self._vlc_widget

class ApiConnector(object):
	data_source = 'api'
	def __init__(self, app):
		self.app = app # app ok
		self._registry_find = []
		self._registry_set_value = []

	def select(self, table, columns, where, group_by='', order_by='code'):
		"""Execute an Sql query - table, columns, where, group_by, order_by"""
		import qshot.api as api
		return api.requests.select(table, columns, where,
		                           group_by, order_by, _secret_arg='3jkedjeie')

	def set_value(self, entity_type, ids, key, value):
		"""Set value on given column on one or many rows"""
		self._registry_set_value.append([entity_type, ids, key, value])
		import qshot.api as api
		return api.requests.set_column_value(entity_type, ids, key, value,
		                              _secret_arg='3jkedjeie')

	def find(self, *args, **kwargs):
		self._registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		import qshot.api as api
		return api.find(*args, **kwargs)
	def find_one(self, *args, **kwargs):
		self._registry_find.append([args, kwargs])
		kwargs['_secret_arg'] = '3jkedjeie'
		import qshot.api as api
		return api.find_one(*args, **kwargs)

##	def execute_query(self, *args, **kwargs):
##		import qshot.sql.helpers as sqh
##		kwargs['_secret_arg'] = '3jkedjeie'
##		sqh.execute(*args, **kwargs)


class Commands(object):
	_commands = {}

# this is from 3.0 beta:

##	tm = time.time()
##	import qshot.projectpaths.resolve_path2 as resolve
##	from qshot.api import find, find_one
##
##	if not resolve.is_asset(path):
##		#_handle_error(errors, 'this aint no asset, man')
##		return None
##
##	asset = resolve.asset(path)
##	project = resolve.project(path)
##
##	entity = find_one('Asset', projectname=project, code=asset)
####	step = resolve.asset_step(path, project, errors='warn')
####	if step:
####		tasks  = find('Task', asset_id=entity.id, step=step)
####	else:
####		tasks = None
##
##	print 'RESOLVED',caller, round(time.time()-tm, 3), step, entity, tasks
##	return entity

#-------------------------------------------------------------------------------------------

class __Context(object): # moved elsewhere in 3.0 beta
	def __init__(self, entity, project=None, task=None, version=None, step='', filepath=''):
		from qshot import Path

		if entity and isinstance(entity, list):
			entity = {'entity_type': entity[0], 'code': entity[1], 'id': entity[2]}
		if project and isinstance(project, list):
			project = {'entity_type': project[0], 'code': project[1], 'id': project[2]}
		if task and isinstance(task, list):
			task = {'entity_type': task[0], 'code': task[1], 'id': task[2]}
		if version and isinstance(version, list):
			version = {'entity_type': version[0], 'code': version[1], 'id': version[2]}
##		if not step and task:
##			step = task['step']

		self.entity_type = entity['entity_type']
		self.entity = entity

		if project:
			self.project = project
		else:
			self.project = entity['project']

		if 'path_root' in self.project:
			self.project_root = Path(self.project['path_root']).fslash
		else:
			# hm, should we raise, lookup db, use cache?
			self.project_root = None

		self.task = task
		if step:
			try:
				self.step = step['code']
			except:
				self.step = step or ''
		elif task:
			self.step = task['step']
		else:
			self.step = None

		self.version = version
		self.filepath = filepath or ''

		#-----------------------------------------------------------------------
		self._ID = {
		    'project': ['Project', self.project['code'], int(self.project['id'])],
		    'entity':  [self.entity_type, self.entity['code'],
		                int(self.entity['id']) if self.entity['id'] else None]}
		if self.task:
			self._ID['task'] = ['Task', self.task['code'], int(self.task['id'])],
			self._ID['step'] = self.task['step']
		else:
			self._ID.update({'task':[], 'step':''})
		if self.version:
			self._ID['version'] = ['Version', self.version['code'], int(self.version['id'])],
		else:
			self._ID['version'] = []

		#print self.__repr__()

	def __getitem__(self, key):
		return self.__dict__[key]

	def __repr__(self):
		text = "Context(%s, %s, %s, %s, '%s', '%s')" \
		    % (self._ID['entity'], self._ID['project'],
		       self._ID['task'], self._ID['version'],
		       self.step, self.filepath)
		return text

##		for k in 'entity': ['Asset', u'brasi', 6639],
## 'project': ['Project', u'elias', 1001],
## 'step': '',
## 'task': [],
## 'version': []}
##			text += self._ID['project
##
##		text = ("Context({project}, {entity}, {task}, "
##		        "{version}, step='{step}'").format(**self._ID)
##		data = {
##		    'project': ['Project', self.project['code'], self.project['id']),
##		    'entity':  [self.entity_type, self.entity['code'], self.entity['id'])}
##		if self.task:
##			data['task'] = ['Task', self.task['code'], self.task['id'])
##			data['step'] = self.task['step']
##		else:
##			data.update({'task':[], 'step':''})
##		if self.version:
##			data['version'] = ['Version', self.version['code'], self.version['id'])
##		else:
##			data['version'] = []


##		text = "Context(<Project {0}/{1}>".format(self.project['code'],
##		                                            self.project['id'])
##		if self.entity:
##			text += ", <{0} {1}/{2}>".format(self.entity_type,
##			                                 self.entity['code'],
##			                                 self.entity['id'])
##		if self.task:
##			text += ", <Task {0}/{1} ({2}/{3})>".format(self.task['code'],
##			                                            self.task['id'],
##			                                            self.task['step'],
##			                  	                          self.task['status'])
##		text += ')'
		return text

	def info(self, html=False):
		data = {
		    'project': ['Project', self.project['code'], self.project['id']],
		    'entity':  [self.entity_type, self.entity['code'], self.entity['id']]}
		if self.task:
			data['task'] = ['Task', self.task['code'], self.task['id']]
			data['step'] = self.task['step']
		else:
			data.update({'task':[], 'step':''})
		if self.version:
			data['version'] = ['Version', self.version['code'], self.version['id']]
		else:
			data['version'] = []

		#if html:
		text = u"<b>Project</b>: {0}/{1}".format(self.project['code'],
		                                         self.project['id'])
		if self.entity:
			text += u"<br><b>Entity</b>: {0} {1}/{2}".format(self.entity_type,
		                                                self.entity['code'],
		                                                self.entity['id'])
		if self.task:
			text += u"<br><b>Task</b>: {0}/{1} ({2}/{3})".format(self.task['code'],
		                                                        self.task['id'],
		                                                        self.task['step'],
		                                                        self.task['status'])
		text += u"<br><b>Step</b>: %s" % self.step
		if not html:
			text = text.replace('<br>', ' - ')
			for x in ('<b>','</b>'):
				text = text.replace(x, '')
		return text

	def get_default_paths(self, what='master', steps=None):
		#self._log.debug('')
		if self.entity_type=='Asset':
			import qshot.projectpaths.assetpath as asspth
			paths = asspth.get_all(self.project, self.entity,
			                       flatten=True, qshot_gui_hack=True)
			if what=='master':
				paths = [f for f in paths if f['master']]
			elif what=='public':
				paths = [f for f in paths if f['category'].lower()=='public']

			if steps:
				if isinstance(steps, basestring):
					steps = [steps]
				paths = [f for f in paths if f['step'] in steps]
		else:
			raise NotImplementedError(self.entity_type)
		return paths

def context_from_path(path, caller='', errors='strict'):
	# maybe all this context stuff belongs in qshot.__init__
	import qshot.context
	return qshot.context.context_from_path(path, caller=caller, errors=errors)

def entity_from_path(path, errors='strict', caller=''):
	# maybe all this context stuff belongs in qshot.__init__
	import qshot.context
	return qshot.context(path, caller=caller, errors=errors)


class Cache(object):
	def __init__(self, app):
		self.app = app # app ok
		self._things = {
		    'tags': None
		}

	@property
	def tags(self):
		if not self._things['tags']:
			import qshot.api.cache as api_cache
			self._things['tags'] = api_cache.Tags
		return self._things['tags']

	# notebranch
	def update_and_get_and_stuff(self, what, insert_values=None):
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

def _init_qt():
	tm = time.time()
	if QT_VERSION=='PyQt4':
		try:
			import sip
			sip.setapi(u'QDate', 2)
			sip.setapi(u'QDateTime', 2)
			sip.setapi(u'QString', 2)
			sip.setapi(u'QTextStream', 2)
			sip.setapi(u'QTime', 2)
			sip.setapi(u'QUrl', 2)
			sip.setapi(u'QVariant', 2)
		except:
			# Let's just asume this has already been done; it will fail soon enough otherwise
			pass
		from PyQt4 import QtCore, QtGui
		QtWidgets = QtGui
	elif QT_VERSION=='PyQt5':
		from PyQt5 import QtCore, QtGui, QtWidgets
	elif QT_VERSION=='PySide2':
		from PySide2 import QtCore, QtWidgets, QtGui
	else:
		from PySide import QtCore, QtGui
		QtWidgets = QtGui

	qapp = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
	return QtCore, QtGui, QtWidgets, QtCore.Qt, qapp


_SPLASHCREEN_FILENAME = 'qshot_notes.png'
def show_splashscreen(filename='qshot_2.6.9.jpg'):
	with open(_version_txt, 'r') as f:
		_text = f.read().split('\n')
		version	 = _text[0]
		detailed_version  = _text[1]

	VERSION_COLOR = (44,44,44)
	QtCore, QtGui, QtWidgets, Qt, qapp = _init_qt()
	X = {'versionColor': (66,66,66),
	     'drawLogo': False,
	     'titleOffsetX': 20,
	     'titleOffsetY': 20,
	     'messageAlign': QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft,
	     'messageColor': (180,180,180),
	     'fontSize':     11
	    }


	class Splash(QtGui.QSplashScreen):
		VISIBLE = True
		def __init__(self, parent, filename=filename):
			assert parent is not None
			super(Splash, self).__init__(parent)
			self.time_passed = None

		def showMessage(self, message, really_show=False):
			if really_show:
				super(Splash, self).showMessage(message, X['messageAlign'],
				                                QtGui.QColor(*X['messageColor']))

		def paintEvent(self, event):
			super(Splash, self).paintEvent(event)
			painter = QtGui.QPainter(self)
			painter.setRenderHint(painter.Antialiasing)
			pen = QtGui.QPen(QtGui.QColor(222,222,222))
			painter.setPen(pen)
			font = QtGui.QFont()#'Arial')
			font.setPixelSize(X['fontSize'])
			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()






			TEXT_TOP = False
			# paint qshot version
			if TEXT_TOP:
				painter.drawText(x + w - 80, y + 5,  75, 15,
					             Qt.AlignRight | Qt.AlignTop,
					             qshot.__detailed_version__)
				y += 17
			else:
				painter.drawText(x + w - 80, y + h -15,  75, 15,
					             Qt.AlignRight | Qt.AlignBottom, __detailed_version__)
				y -= 30

			import database_config
			if database_config.mysql_test_database:
				if TEXT_TOP:
					painter.drawText(x + w - 80, y,  75, 15,
						             Qt.AlignRight | Qt.AlignTop,
						             'test db')
					y += 17
				else:
					painter.drawText(x + w - 80, y+h,  75, 15,
						             Qt.AlignRight | Qt.AlignBottom,
						             'test db')
					y -= 17

			path = __file__.replace('\\','/')
			dev = ''
			if 'qshot/qshot/' in path:
				pass
			else:
				from qshot import Path
				if not os.path.dirname(__file__).endswith('qshot'):
					dev = os.path.dirname(__file__).split('-')[-1].split('_')[-1]
				if TEXT_TOP:
					painter.drawText(x + w - 80, y,  75, 15,
						             Qt.AlignRight | Qt.AlignTop,
						             dev)
				else:
					painter.drawText(x + w - 80, y+h,  75, 15,
						             Qt.AlignRight | Qt.AlignBottom,
						             dev)




			painter.end()


	splashdir = os.path.dirname(__file__) + '\\splashscreens\\'
	if os.path.exists(splashdir+filename):
		splash_pix = QtGui.QPixmap(splashdir+filename)
	else:
		splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\\"+filename)

	# Resize the image if needed
	screen = QtGui.QDesktopWidget().screenGeometry()
	if filename=='qshot_2.7.jpg' \
	   and QtGui.QDesktopWidget().screenGeometry().width() < 2000:
		splash_pix = splash_pix.scaled(700, 600,
		                               Qt.KeepAspectRatio, Qt.SmoothTransformation)
	#if filename=='qshot_2.6.9.jpg' \
	#   and QtGui.QDesktopWidget().screenGeometry().width() < 22000:
	#	splash_pix = splash_pix.scaled(700, 668,
	#	                               Qt.KeepAspectRatio, Qt.SmoothTransformation)

	SPLASH = Splash(splash_pix)
	SPLASH.show()

	if 'python' in sys.executable:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		qapp.processEvents()
		qapp.SPLASH_SCREEN_FUCK = True
	return SPLASH

def _show_splashscreen(filename):
	QtCore, QtGui, QtWidgets, Qt, qapp = _init_qt()
	SPLASH = None
	if '\\' in filename	or '/' not in filename:
		splash_pix_path = filename
	else:
		splash_pix_path = r'%s\splashscreens\%s' % (os.path.dirname(__file__), filename)
	#print os.path.exists(splash_pix_path), splash_pix_path

	splash_pix = QtGui.QPixmap(splash_pix_path)
	SPLASH = QtWidgets.QSplashScreen(splash_pix)
	SPLASH.show()

	QtWidgets.QApplication.processEvents()
	return SPLASH

_BACKGROUND_IMPORTS = False
def background_import():
	from qshot.qt import QtGui,Qt,QtCore
	class BackgroundImportThread(QtCore.QThread):
		def run(self):
			self.tm_total = time.time()
			self.tm = time.time()
			import qshot
			self._print_time(qshot)
			import qshot.api
			self._print_time(qshot.api)
			import qshot.application
			self._print_time(qshot.application)
			import qshot.gui.main
			self._print_time(qshot.gui.main)
			import qshot.apps.published.published_window as pub
			self._print_time(pub)
			import qshot.apps.snapshot as snapshot
			self._print_time(snapshot)

			qshot.api.execute('SHOW PROCESSLIST')
			print ('Qshot background import - API CONNECT: {0:<5} {1:<5}'
			       .format(str(round(time.time()-self.tm,3)).rjust(5),
			               '(%s)'%round(time.time()-self.tm_total,3)))

			print ('Qshot background import - TOTAL TIME: {1:<5}'
			       .format(str(round(time.time()-self.tm,3)).rjust(5),
			               '(%s)'%round(time.time()-self.tm_total,3)))

		def _print_time(self, x):
			print 'Qshot background import: {0:<5} {1:<5} {2}'.format(str(round(time.time()-self.tm,3)).rjust(5),
			                                         '(%s)'%round(time.time()-self.tm_total,3),
			                                         x)
			#time.sleep(5)
			self.tm = time.time()

	global _BACKGROUND_IMPORTS
	if not _BACKGROUND_IMPORTS:
		thread = BackgroundImportThread()
		thread.start()
		_BACKGROUND_IMPORTS = True
		return thread


class ErrorLogger(object):
	_rollbar = None
	_original_sys_stdout = None
	_original_sys_stderr = None

	def __init__(self):
		pass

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
			print('Rollbar already inited')
		import qshot
		try:
			import rollbar
			rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', qshot.__version__.split('-')[0])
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
			print 'ROLLBAR EXCEPTION'
			print exc_info
			print '-'*100

		if not extra_data:
			import qshot
			extra_data = qshot.get_environment()
			for k in ('mysqldb_path','pyqt_path','pysideqt_version', 'syspath',
			          'qshot_version_string','qt_version','uptime', 'rollbar',
			          'sqlalchemy_path', 'sqlalchemy_version'):
				extra_data.pop(k,'')
			#extra_data['qshot_version'] = extra_data.pop('qshot_version')
			extra_data['started'] = extra_data['started'].strftime('%Y-%m-%d %H.%M.%S')
		#import qshot.lib.debug
		#qshot.lib.debug.wing()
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


if __name__=='__main__':
	from qshot.qt import QtGui,Qt,QtCore
	app = QtGui.QApplication([])
	#widget = QtGui.QWidget()
	#widget.show()
	print 123
	thread = background_import()
	thread2 = background_import()
	print 234
	app.exec_()

##if __name__=='__main__':
##	context = Context(['Project', u'elias', 1001],
##	                  ['Asset', u'big_blinky', 6632], [], [],
##	                  'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')
##	context2 = eval("Context(['Project', u'elias', 1001], ['Asset', u'big_blinky', 6632], [], [], 'look', 'N:/elias/asset/char/big_blinky/look/dev/big_blinky_look.ma')")
##	assert context.__repr__() == context2.__repr__()
