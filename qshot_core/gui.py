import application

class GuiApplication(application.Application):
	def __init__(self, *args, **kwargs):

		if MAYA and not widget:
			from qshot.qt import mayaWindow
			self._parent_widget = mayaWindow()
		else:
			self._parent_widget = widget

		self.THINGS = {'popupThing':None}
		self.PAGES = {}
		self.SUBPAGES = {}
		self.APP_WIDGETS = {}
		self.window = None
		self._styled_widgets = {}

	def __gui(): pass

	def build_gui(self, parent=None):
		"""Implement in subclass"""
		raise Exception('No gui implemented on %s' % self)


	def show(self):
		if not self.window:
			self.build_gui()
		self.window.show()

	def qapplication(self):
		from qshot.qt import QtGui, QtCore, Qt
		return QtGui.QApplication.instance() or QtGui.QApplication([])

	def apply_dark_scheme(self):
		import qshot.qt.darkscheme as darkscheme
		darkscheme.applyScheme(self.window)

	def exec_(self, exit_on_close=True, dark_scheme=True, splashscreen=None):
		qapp = self.qapplication()
		if not self.window:
			self.build_gui()
			if dark_scheme:
				self.apply_dark_scheme()
			if splashscreen:
				splashscreen.hide()
			self.window.show()

		if exit_on_close:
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

	def show_info(self, message, title=''):
		self._show_messagebox('info', message, title)

	def show_warning(self, message, title=''):
		self._show_messagebox('warn', message, title)

	def show_error(self, message, title=''):
		self._show_messagebox('critical', message, title)

	def show_traceback(self, exception):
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
	                   closable=False, undoable=False, undo_callback=None, *x, **xx):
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

		if underMouse or point is not None:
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


	def __settings(): pass

	def saveSettings(self):
		from qshot.qt import QtCore
		qsettings = QtCore.QSettings(*self.__id__)
		try:
			if self.project:
				qsettings.setValue('app', {'projectname': self.project['code']})
		except:
			print 'Application.saveSettings failed'

	def _startup_get_project(self, projectname):
		from qshot.qt import QtCore
		qsettings = QtCore.QSettings(*self.__id__)
		if not projectname:
			if qsettings.value('app'):
				projectname = qsettings.value('app')['projectname']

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
		# Remove references to Qt objects
		for k in ('PAGES', 'SUBPAGES', 'THINGS', 'app_widgets', 'global_config',
		          'window'):
			self.__dict__[k] = None

	# debug things
	def show_shell(self):
		'''Add a spyderlib internalShell'''
		# todo: Use Maya Scripteditor inside Maya?
		# todo: support blur banana?
		import qshot
		qshot.ROOT
		if not any(['spyderlib-py26' in p for p in sys.path]):
			sys.path.insert(1, qshot.ROOT_EXTERNAL+'/spyderlib-py26')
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

	def build_wing_button(self):
		import qshot.lib.debug
		return qshot.lib.debug.build_wing_button(self.window)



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
	else:
		from PySide import QtCore, QtGui
	Qt = QtCore.Qt

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	return QtCore, QtGui, Qt, qapp


def show_splashscreen(filename='qshot_2.6.6.jpg'):
	with open(_version_txt, 'r') as f:
		_text = f.read().split('\n')
		version	 = _text[0]
		detailed_version  = _text[1]

	VERSION_COLOR = (44,44,44)
	QtCore, QtGui, Qt, qapp = _init_qt()
	X = {'versionColor': (222,222,222),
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
			pen = QtGui.QPen(QtGui.QColor(*X['versionColor']))
			painter.setPen(pen)
			font = QtGui.QFont()#'Arial')
			font.setPixelSize(X['fontSize'])
			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()
			painter.drawText(x + w - 80, y + h -17,  75, 15,
			                 Qt.AlignRight | Qt.AlignBottom, version)
			y += 17

			import database_config
			if database_config.mysql_test_database:
				painter.drawText(x + w - 80, y,  75, 15,
					             Qt.AlignRight | Qt.AlignTop,
					             'test db')
			painter.end()

	splashdir = os.path.dirname(__file__) + '\\splashscreens\\'
	if os.path.exists(splashdir+filename):
		splash_pix = QtGui.QPixmap(splashdir+filename)
	else:
		splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\\"+filename)

	# Resize the image if needed
	screen = QtGui.QDesktopWidget().screenGeometry()
	if filename=='qshot_2.6.6.jpg' \
	   and QtGui.QDesktopWidget().screenGeometry().width() < 2000:
		splash_pix = splash_pix.scaled(600, 700,
		                               Qt.KeepAspectRatio, Qt.SmoothTransformation)

	SPLASH = Splash(splash_pix)
	SPLASH.show()

	if 'python' in sys.executable:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		qapp.processEvents()
		qapp.SPLASH_SCREEN_FUCK = True
	return SPLASH


