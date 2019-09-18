import sys
import warnings

from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtGui import QMessageBox

import qshot.gui
import qshot.qt
import qshot.sql


class Gui(object):
	def __init__(self, app):
		self.app = app
		self._timing = {}

		from application import Application
		isinstance(app, Application)

		# Hack: Trick SqlAlchemy into diplaying a dialog when session error occur
		def exception_callback_hack(what, err):
			import qshot.gui.misc as misc
			misc.show_database_error(self.app.window, self.app, what, err)
		import qshot.sql
		qshot.sql.EXCEPTION_CALLBACK = exception_callback_hack

	#if not _qshot_bootstrap.WINDOW_APP_GUI_REFACTOR:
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

	def register_thing(self, what, widget, weakref=False):
		if isinstance(self.app.registry.things[what], list):
			self.app.registry.things[what].append(widget)
		else:
			self.app.registry.things[what] = widget

	def __dialogs(self): pass

	def show_question(self, question, title='Question', default_yes=True):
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
		import qshot.qt.widgets.dialogs as dialogs
		dialogs.showMessageBox(self.window, level, title=title, message=message)

	def show_info(self, message, title=''):
		self._show_messagebox('info', message, title)

	def show_warning(self, message, title=''):
		self._show_messagebox('warn', message, title)

	def show_error(self, message, title='', raise_exception=False, report_exception=True):
		if isinstance(message, Exception):
			if not title:
				self._show_messagebox('critical', message.message,
				                      message.__class__.__name__)
			else:
				self._show_messagebox('critical', repr(message), title)
		else:
			self._show_messagebox('critical', message, title)

		if isinstance(message, Exception):
			if raise_exception:
				self.app.raise_exception(message)
			elif report_exception:
				self.app.report_exception()
		else:
			if raise_exception:
				raise Exception(message)
			elif report_exception:
				if message and title and len(title)>len(message):
					# damnit - stupid backw compatibility
					message = title
				self.app.report_message(message, level='warn')

	def show_traceback(self, exception, raise_exception=False):
		"""
		Show a big and scary dialog to the user displaying a complete traceback
		and the exception text. Then re-raise the actual exception.
		"""
		# todo: Show a slightly more friendly gui, with traceback text hidden by default.
		exception_message = unicode(exception)
		message = unicode('%s: %s' % (exception.__class__.__name__, exception_message))

		from qshot.lib.error_reporting import stacktrace
		stack = stacktrace(exception)

		if 'stacktrace_window' not in self.app.registry.things:
			import qshot.programs.dragon.create_take_gui as crui
			dlg = crui.AngryBobby(self.window())#, showDialog=False)
			dlg.resize(700, 350)
			self.app.registry.things['stacktrace_window'] = dlg

		dlg = self.app.registry.things['stacktrace_window']
		dlg.update(exception.__class__.__name__, exception_message, '\n'.join(stack))
		dlg.show()

		self.app.raise_exception(exception)

	def hidePopupThing(self):
		if self.app.registry.things['popupThing']:
			from qshot.qt import isdeleted
			if not isdeleted(self.app.registry.things['popupThing']):
				self.app.registry.things['popupThing'].hide()
				self.app.registry.things['popupThing'].deleteLater()

	def showPopupThing(self, message, timeout=4000, parent=None,
	                   underMouse=False, point=None, dev=False,
	                   closable=False, undoable=False, undo_callback=None):
		# Moved from Qshot MainWindow
		##self._log.debug('')
		import qshot.qt.gpl.message as pop
		window = self.app.window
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
			self.app.registry.things['popupThing'] = popup

		else:
			# Fix later: this will only work with Qshot mainWindow
			parent = parent or window.gui.top_navBar_scrollAreaWidgetContents#.centralWidget()
			popup = pop.PopupMessageWidget(parent)
			popup.showMessage(message, timeout=timeout)
			left_pos = (parent.width()/2) - (popup.width()/2)
			popup.updatePosition(QtCore.QPoint(left_pos, 10))

		self.app.registry.things['popupThing'] = popup

		if undoable and undo_callback:
			popup.linkActivated.connect(lambda *x: self.showPopupThing(''))
			popup.linkActivated.connect(undo_callback)
		return popup

	def __misc_gui(self): pass

	def setBusyCursor(self, restore=1000, widget=None):
		"""Set the cursor to BusyCursor on App's window. Optionally run a timer
		that restores to ArrowCursor after given amount of time (in milliseconds),
		in case something fails in the calling code, so that the cursor is never
		restored there"""
		if widget is None:
			widget = self.window
		widget.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		if restore:
			if not isinstance(restore, int):
				raise TypeError('restore argument must be int')
			if restore < 10:
				print('Application.setBusyCursor(): Maybe you should try milliseconds')
			QtCore.QTimer.singleShot(restore,
			                         lambda: widget.setCursor(Qt.ArrowCursor))

	def setArrowCursor(self, widget=None):
		if widget is None:
			widget = self.window
		widget.setCursor(Qt.ArrowCursor)

	def apply_dark_scheme(self, *args, **kwargs):
		"""
		Apply dark stylesheet and palette. For Qshot's main window, this is done by
		_init_qt.show_splashscreen().

		Note that you should do this  as early in the application's life cycle as
		possible - preferably *before* building the gui. Doing it after a lot of
		widgets have been created may be significantly slower.
		"""
		warnings.warn('apply_dark_scheme will be deprecated')
		import qshot
		import qshot.qt.style
		qshot.qt.style.applyQshotStyle()

	def set_widget_stylesheet(self, name, widget, *args, **kwargs):
		import weakref
		import qshot.config._stupid_gui_config

		if qshot.config._stupid_gui_config.SCHEME == 'light':
			import qshot.qt.style.stylesheet.light_stylesheet as stylesheet
		else:
			import qshot.qt.style.stylesheet.dark_stylesheet as stylesheet

		# This is too much: Register the widget so that we can dynamically change the stylesheet.
		# Im sure we should use a global stylesheet for this and just reapply it
		# Deal with later - keeping this as a reminder
		styled = self.app.registry.styled_widgets
		styled.setdefault(name, {})
		if str(widget) not in styled[name]:
			styled[name][str(widget)] = [weakref.proxy(widget), None]

		if name in ('greyButton', 'greyButton2', 'blueButton'):
			import qshot.qt.style.config.color as colorconf
			style = colorconf.BUTTON_CSS[name]
		else:
			style = getattr(stylesheet, name, None)

		if not style:
			warnings.warn('No stylesheet named %s exists' % name)
		else:
			if callable(style):
				style = style(*args, **kwargs)
			widget.setStyleSheet(style)
		self.app.registry.styled_widgets[name][str(widget)][1] = style
		return style

	# debug things
	def show_shell(self):
		'''Add a spyderlib internalShell'''
		# todo: Use Maya Scripteditor inside Maya?
		import qshot
		if not any(['spyderlib-py26' in p for p in sys.path]):
			sys.path.append(qshot.ROOT_EXTERNAL+'/spyderlib-py26')
		#commands = commands or ['from pprint import pprint']
		#try:
		import spyderlib.widgets.internalshell as shell
	##	except:
	##		parent.dialog('Error', 'spyderlib is not installed')
	##		return

		if 'shell' not in self.app.registry.things:
			import qshot
			import qshot.icons2 as qicons
			#parent.dockWidget = QtGui.QDockWidget("Python Shell")

			#import qshot.qt.all as q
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
			self.app.registry.things['shell'] = window

	def show_scripteditor(self):
		# Add a Shotgun Console widget
		if 'scripteditor' not in self.app.registry.things:
			import qshot.qt.tank.qshot_console as cons
			self.app.registry.things['scripteditor'] = cons.showInQshot(self.window, self.app)
		self.app.registry.things['scripteditor'].show()
		return self.app.registry.things['scripteditor']


	def __debug_stuff(self): pass

	def orphan_widgets(self, print_=True):
		widgets = []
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
		# Do stuff after Api.set_column_value etc has been called.
		# Not sure what to do with this yet.
		pass