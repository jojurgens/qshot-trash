from __future__ import print_function
import os, time, sys
from functools import partial
import qshot
import _qshot_bootstrap
import qshot.core
import qshot.loggers2 as loggers
from qshot import api, constants as c
from qshot.qt import QtGui, QtCore, Qt, NoCrashThread
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
from qshot.lib.qpath import Path
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.actions.dialogs as acdialogs
import qshot.actions.run_script as acrun

_LOGNAME = loggers.getLogName(__file__)
LOG = loggers.getLogger(_LOGNAME)


class ConfigMenu(QtGui.QMenu):
	signal_restore_defaults = QtCore.pyqtSignal()
	signal_save_settings = QtCore.pyqtSignal()
	show_about_qshot = QtCore.pyqtSignal()
	signal_command = QtCore.Signal(str, object)

	_log = loggers.getLogger(_LOGNAME+'.ConfigMenu')

	def __init__(self, parent, APPX):
		self._log.debug('')
		QtGui.QMenu.__init__(self, parent)
		self._DICT = self.__dict__
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ConfigMenu')
		self._app_id = self.appx.id_2018

		self.report_window = None
		self.setTearOffEnabled(True)
		self.add_items()

	def get_settings(self):
		self._log.debug('')
		if not self._app_id:
			return
		qsettings = QtCore.QSettings(*self._app_id)

		settings = {
			'projectname': qsettings.value('projectname'),
			'page': qsettings.value('page'),
		}
		return settings
	settings = get_settings

	def add_items(self):
		self._log.debug('')
		settings = self.get_settings()

		# TaskStatus
		qth.makeAction(self, 'Schedule/Status',
		               partial(acdialogs.showScheduleWindow, self.mainWindow()),
				       qicons.view.calendar)

		history = QtGui.QMenu(self)
		history.setTitle('History')
		history.setTearOffEnabled(True)

		PROJECTS = ('kardemommeby', 'kutoppen2', 'traktorbanen')
		for prj in PROJECTS: # dbconfig
			qth.makeAction(history, '%s Task History' % prj.capitalize(),
				           partial(acrun.show_history, 'task', prj),
			               icon=qicons.icons.history.QIcon)
		for prj in PROJECTS: # dbconfig
			qth.makeAction(history, '%s Editorial History' % prj.capitalize(),
				           partial(acrun.show_history, 'editorial', prj),
			               icon=qicons.icons.history.QIcon)
		history.addSeparator()

		for prj in PROJECTS: # dbconfig
			if qshot.beta.show_eventlog:
				qth.makeAction(history, '%s EventLog' % prj.capitalize(),
					           partial(acrun.show_history, 'eventlog', prj),
					           icon=qicons.icons.history.QIcon)

		schedule = QtGui.QMenu(self)
		schedule.setTitle('Scheduling')
		schedule.setTearOffEnabled(True)

		for prj in PROJECTS:
			qth.makeAction(schedule, 'Tripletex Sync (%s)' % prj.capitalize(),
						   partial(acrun.tripletex_sync, prj),
						   icon=qicons.logos.tripletex_16)
		schedule.addSeparator()
		qth.makeAction(schedule, 'Tripletex Jupyter',
		               partial(acrun.jupyter),
		               icon=qicons.logos.tripletex_16)
		schedule.addSeparator()
		for prj in PROJECTS:
			qth.makeAction(schedule, 'Export to OmniPlan (%s)' % prj,
			               partial(acrun.omniplan_dump, 'Asset', prj),
			               icon=qicons.filetypes.excel.QIcon)
		schedule.addSeparator()
		qth.makeAction(schedule, 'Export Kardemomme Asset/Shots',
					   acrun.kardemomme_asset_shots,
					   icon=qicons.filetypes.excel.QIcon)
		schedule.addSeparator()
		qth.makeAction(schedule, 'Batch create tasks...',
					   partial(acrun.bulk_create_tasks),
					   icon=qicons.icons.command_prompt_16.QIcon)

		self.addMenu(schedule)
		self.addMenu(history)
		self.addSeparator()

		##fontMenu = FontSizeMenu(self)
		##fontMenu.signal_setFontSize.connect(
		##    lambda x: self.signal_command.emit('setFontSize', x))
		##self.addMenu(fontMenu)

		qth.makeAction(self,
			           'Restore Defaults',
			           lambda *x: self._emit_restore_defaults())

		qth.makeAction(self,
				    'Save Settings',
				    lambda *x: self._emit_save_settings(),
				    qicons.actions.save,
		            #shortcut = 'Ctrl+Alt+S'
		            )

		self.addSeparator()

		if CONFIG.SHOW_DUPE_BUTTON:
			qth.makeAction(self,
				    'Start new Qshot',
				    lambda *x: self.appx.restart(exit=False),
		            qicons.actions.duplicate_window_darkbg,
		            #shortcut = 'Ctrl+Alt+N'
			        )

		qth.makeAction(self,
				    'Restart Qshot',
				    lambda *x: self.appx.restart(exit=True),
				    qicons.actions.undo_grey_16)
		self.addSeparator()

		qth.makeAction(self, 'About QShot',
	                lambda *x: self.show_about_qshot.emit(),
	                qicons.film.clapper_blue)
		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9731')

	def _emit_restore_defaults(self):
		self._log.debug('')
		self.signal_restore_defaults.emit()
		QtGui.QMessageBox.information(self.appx.window,
		                              'Restored defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)

	def _emit_save_settings(self):
		self._log.debug('')
		self.signal_save_settings.emit()

	def resize_window(self, width, height):
		self.parent().resize(width, height)

	def mainWindow(self):
		return self.appx.window

	def exportData(self, what, entity_type, projectname):
		self.setCursor(Qt.BusyCursor)
		import qshot.apps.export_data.dump_tasks as dump
		dumper = dump.QshotDumpTasks(entity_type, projectname)

		if what=='msproject':
			writer = dumper.csv(msproject=True)
		else:
			writer = dumper.excel()

		f = writer.save(append_date=True)
		f.selectfile()
		self.setCursor(Qt.ArrowCursor)


class DebugMenu(QtGui.QMenu):
	signal_debugMenuCommand = QtCore.Signal(str, dict)

	def __init__(self, parent, APPX):
		super(DebugMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.appx = qshot.core.connect_to_app2(self, APPX, 'DebugMenu')
		self.setTitle('Debug')
		self.setTearOffEnabled(True)

		self.parent = parent
		self._shell = None
		mainWindow = self.appx.window
		menu = self

		qth.makeAction(menu, 'Script Editor...',
		               lambda: self.showShell('scripteditor'),
		               qicons.icons.command_prompt,
		               shortcut = 'Ctrl+Alt+E'
		               )
		qth.makeAction(menu, 'IPython...',
		               lambda: self.showShell('ipython'),
		               qicons.Icon(r"C:\Python27\Lib\site-packages\qtconsole\resources\icon\JupyterConsole.svg").QIcon,
		               shortcut = 'Ctrl+Alt+Y')

		if not qshot.qt._PYSIDE:
			qth.makeAction(menu, 'Shell...',
			               lambda: self.showShell('spydershell'),
				           qicons.icons.command_prompt_16,
			               shortcut = 'Ctrl+Alt+Y')

		qth.makeAction(menu, 'Enable Logging/Show LogWindow',
		            lambda: self._runCommand('Enable Logging',
		                                     self.appx.execute_command,
		                                     c.CMD_SHOW_LOGWINDOW),
	                qicons.icons.log,
		            shortcut = 'Ctrl+L')
		menu.addSeparator()
		qth.makeAction(menu, 'Wing Debug',
		               lambda: self._runCommand('Wing Debug', self.appx.debug.wing_debug),
					   qicons.apps.wing_ide,
		            shortcut = 'Ctrl+Alt+W')

		qth.makeAction(menu, 'Reload Code',
		               lambda: self._runCommand('Reload Scripts', self.appx.debug.reload_scripts),
		               qicons.actions.refresh,
		               shortcut = 'Alt+R')
		menu.addSeparator()

		qth.makeAction(menu, 'Page Test',
		               lambda: self._runCommand('Run Tests', runTest, 'main', mainWindow),
		               ima.icon2('run', color=QtGui.QColor(200, 200, 200)),
		               shortcut = 'Ctrl+Alt+P')

		testingMenu = QtGui.QMenu(menu)
		testingMenu.setTitle('Gui Testing')
		testingMenu.setTearOffEnabled(True)
		menu.addMenu(testingMenu)

		qth.makeAction(testingMenu, 'Edit Test',  lambda: runTest('edit', mainWindow))
		qth.makeAction(testingMenu, 'Click Test', lambda: runTest('click', mainWindow))
		testingMenu.addSeparator()
		qth.makeAction(testingMenu, 'Add Gui Tooltips',
		               lambda *x: self.addWidgetToolTips(),
		               qicons.icons.info_12,
		               tooltip = ("Add tooltips to every widget showing their"
		                          " objectName and parent hierarchy."))
		#qth.makeAction(testingMenu, 'Find Widget by Address',
		#               lambda *x: menu.findByAddress(),
		#               qicons.icons.info_12)

		errorMenu = QtGui.QMenu(menu)
		errorMenu.setTitle('Error Handling')
		errorMenu.setTearOffEnabled(True)
		menu.addMenu(errorMenu)
		qth.makeAction(errorMenu, 'Create Database Error',
		               lambda *x: self.createDatabaseError(),
		               qicons.icons.bug)

		qth.makeAction(errorMenu, 'Destroy Session',
		               lambda *x: self.destroySession(),
		               qicons.icons.bug,
		               tooltip = ("Purposely do something that will invalidate the session."
		                          " This is to test Qshot's automatic reconnect functionality."))

		qth.makeAction(errorMenu, 'Raise Exception',
		               lambda *x: self.raiseException(),
		               qicons.icons.bug)

		qth.makeAction(errorMenu, 'Raise Hell',
		               lambda *x: self.raiseHell(),
		               qicons.icons.bug)

		qth.makeAction(errorMenu, 'InstaKill DB Connection',
			           lambda: acrun.kill_database_connections(instakill=True),
			           qicons.actions.kill)

		self.messageMenu(menu)

		qth.makeAction(menu, 'Database Connections...',
	                lambda x: show_database_connections(self),
	                qicons.icons.database)

		qth.makeAction(menu, 'Kill Database Connections...',
		               acrun.kill_database_connections,
		               qicons.actions.kill)

		menu.addSeparator()


		menu.addSeparator()
		self.windowSizeMenu(menu, parent)
		menu.addSeparator()


		experimentsMenu = QtGui.QMenu(menu)
		experimentsMenu.setTitle('Experiments')
		experimentsMenu.setTearOffEnabled(True)
		menu.addMenu(experimentsMenu)

		qth.makeAction(experimentsMenu, 'Edit Colors...',
		               lambda *x: self.showColorEditor(),
		               qicons.icons.colorwheel)
		menu.addSeparator()

	def _runCommand(self, popupText, func, *args):
		if popupText:
			self.signal_debugMenuCommand.emit('showPopupThing',
			                                  {'message': popupText,
			                                   'timeout': 1000})
		self.appx.gui.setBusyCursor(restore=1000)
		func(*args)

	def showScriptEditor(self):
		#self._scriptEditorShown = True
		self.appx.execute_command('show_scripteditor')

	def showShell(self, what):
		if what=='ipython' and self._shell not in (None, 'ipython'):
			self.appx.show_warning('Cannot show IPython after ScriptEditor or Shell has been loaded',
			                       'Incompatibilitilitylity Warning',)
			return
		elif what!='ipython' and self._shell=='ipython':
			self.appx.show_warning('Cannot show %s after IPython has been loaded' % what,
			                       'Incompatibilitilitylity Warning',)
			return
		self._shell = what
		self.appx.execute_command('show_'+what)

	def messageMenu(self, menu):
		subMenu = QtGui.QMenu(menu)
		subMenu.setTitle('Messages')
		subMenu.setTearOffEnabled(True)
		menu.addMenu(subMenu)

		def logLevels():
			import logging

			levels = [(k, v) for k, v in sorted(logging._levelNames.items())
			          if isinstance(k, int) and k>0]
			self._log.info(', '.join([x[1] for x in levels]))
			for level, name in levels:
				func = getattr(LOG, name.lower())
				func('%s (%i)' % (name, level))
				# Make sure LogView window manages to catch everything
				time.sleep(0.1)

		qth.makeAction(subMenu, 'Log LogLevels', logLevels)

		qth.makeAction(subMenu, 'Show Message',
	                   lambda *x: self.appx.show_info('hello'))
		qth.makeAction(subMenu, 'Show Warning',
	                   lambda *x: self.appx.show_warning('Look behind you!', 'Warny'))

		def showError(*x):
			try:
				make_wrongness()
			except Exception as err:
				self.appx.show_error('wrongness')
				self.appx.show_error(err)
				self.appx.show_error(err, title='We gonna DIIIIEEE',
				                     raise_exception=True)
		qth.makeAction(subMenu, 'Show Error', showError)
		subMenu.addSeparator()

		qth.makeAction(subMenu, 'Rollbar: Report Exception',
		               lambda *x: self.reportException(),
		               qicons._ROOT/'logos/rollbar.ico')

		qth.makeAction(subMenu, 'RollBar: Send Message',
		               lambda *x: self.appx.report_message('hello'),
		               qicons._ROOT/'logos/rollbar.ico')

		qth.makeAction(subMenu, 'Show StackTrace',
		               lambda *x: self.showStackTrace())

	def windowSizeMenu(self, menu, parent):
		subMenu = QtGui.QMenu(menu)
		subMenu.setTitle('Window Size')
		subMenu.setTearOffEnabled(True)

		def toggleFullscreen():
			w = self.mainWindow()
			if w.isFullScreen():
				w.showNormal()
			else:
				w.showFullScreen()
		qth.makeAction(subMenu, 'Toggle FullScreen', toggleFullscreen)
		menu.addMenu(subMenu)

		qth.makeAction(subMenu, 'Resize 1280x720',
	                   lambda x: parent.resize_window(1280,720))
		qth.makeAction(subMenu, 'Resize 1280x994',
	                   lambda x: parent.resize_window(1280,994))
		qth.makeAction(subMenu, 'Resize 1366x738',
	                   lambda x: parent.resize_window(1366,738))
		qth.makeAction(subMenu, 'Resize 1680x1000',
	                   lambda x: parent.resize_window(1680,1000))
		qth.makeAction(subMenu, 'Resize 1920x1160',
	                   lambda x: parent.resize_window(1920, 1160))
		qth.makeAction(subMenu, 'Resize 2560x1160',
	                   lambda x: parent.resize_window(2560, 1160))

		def angelsQuickFix():
			import qshot.entities.shot.form_old.shitform_scratch
			menu.x = qshot.entities.shot.form_old.shitform_scratch.AngelsQuickFix(self.mainWindow())
		qth.makeAction(subMenu, "Angel's WidthFix", lambda x: angelsQuickFix())

	def showColorEditor(self):
		import qshot.qt.style.config.editors as ed
		self._colorEditor = ed.ColorEditor(self.parent)
		self._colorEditor.show()

	def createDatabaseError(self):
		from qshot.sql.model import Shot
		shot = Shot(code=[1,2,3])
		shot.add_to_session()
		shot.commit(auto_reconnect=False)

	def destroySession(self):
		from qshot.sql.session import _make_things_fail, SESSION
		SESSION.SHOW_DIALOG_HACK = self.appx.gui.show_info
		try:
			_make_things_fail()
		except Exception as err:
			self.appx.gui.show_traceback(err)

	def raiseException(self):
		raise OverflowError('Oh my GODD!')

	def raiseHell(self):
		qshot.RAISE_HELL('Hellraiser!')

	def reportException(self):
		try:
			self.raiseException()
		except:
			self.appx.report_exception()

	def showStackTrace(self):
		try:
			self.raiseException()
		except Exception as err:
			import qshot.lib.debug
			qshot.lib.debug.show_stacktrace(self, err)

	def addWidgetToolTips(self):
		qth.addWidgetToolTips(self.parent.parent())

##	def findByAddress(self):
##		w = qth.findByAddress(self.parent().parent())
##		if w:
##			print w, w.objectName()

	def showPaletteEditor(self, *x):
		import qshot.qt.style.config.gui as guiconfig3
		self.colorConfigGui = guiconfig3.showColorConfigGui(self.parent)

	def showDictEditor(self):
		if not any(['spyderlib-py26' in p for p in sys.path]):
			sys.path.append(qshot.VENDOR_DIR+'/spyderlib-py26')
		import spyderlib.widgets.dicteditor as dicteditor

		settings = self.mainWindow().config_global.savedQsettings
		from copy import deepcopy
		settingss = {'views':{},'widgets':{}}
		for k,v in settings.items():
			if k.startswith('views'):
				try:
					settingss['views'][k] = deepcopy(v)
				except:
					settingss['views'][k] = str(v)
			elif k.startswith('widgets/'):
				continue
##				try:
##					settingss['widgets'][k] = deepcopy(v)
##				except:
##					settingss['widgets'][k] = str(v)
			else:
				try:
					settingss[k] = deepcopy(v)
				except:
					settingss[k] = str(v)
		self._dicteditor_dialog = dicteditor.DictEditor()
		self._dicteditor_dialog.setup(settingss)
		self._dicteditor_dialog.show()

def show_database_connections(parent):
	# FOUND THIS IN A STASH #834937
	# self.appi = qshot.core.get_app_from_parent(parent)
	# self.appi.engine.errorlogger.report_rollbar_message('go fuck yourself, mama bear')
	if qshot.database_config.sqlite:
		return
	LOG.debug('show_database_connections')
	import qshot.qt.window as qtwin
	processlist = api.execute_query('SHOW PROCESSLIST')
	hosts = {}
	for process in processlist:
		hostname = process['Host'].split('.')[0].split(':')[0]
		hosts.setdefault(hostname, 0)
		hosts[hostname] += 1

	text = '%i database connections\n' % (len(processlist))
	hosts = sorted(['%s: %i'%(k,v) for k,v in hosts.items()])
	text += '\n'.join(hosts)
	#parent.app.gui.show_info(text, 'Database Connections')


	win = qtwin.MessageDialog(parent,
	                          title = 'Database Connections',
	                          message = '%i Database Connections' % len(processlist),
	                          height = 200,
	                          text = text,
	                          showOk = True,
	                          showCancel = False,
	                          offerRestart = False,
							  showDetails = True)
	win.show()
# Removed show_database_queries - last in 03594c112ae91f2e61602fce8e5cb9edb634f414

def test_database_connection(parent):
	from qshot import api
	if qshot.database_config.sqlite:
		return True
	try:
		processes = api.execute_query('SHOW PROCESSLIST', scoped_session=True)
		LOG.debug(str(processes))
		return True
	except Exception as err:
		show_database_error(parent, 'connection', err)
		return False

def show_database_error(parent, what, err, message='', raise_exception=True):
	LOG.debug('')
	if isinstance(err, (list, tuple)):
		err = err[0]
	try:
		from qshot.lib.error_reporting import stacktrace
		trace = stacktrace(err)
		print('\n'.join(trace))
	except:
		trace = []
	import qshot.qt.window as qtwin

	if what=='commit':
		message = message or ('Qshot lost connection to the database. If you were in the middle '
		                      'of writing something, this has probably not been saved.\n\n'
		                      'Qshot will now try to reconnect to the database. '
		                      'If the problem continues, please restart.')
	elif what=='connection':
		message = ('Could not connect to the database. This may be caused by a '
		           'network error, or because the database is being restarted. \n\n'
		           'Please wait a little, then try again. \n\n'
		           'If the problem continues for more than 5 minutes,;'
		           '\nplease email jo@qvisten.no AND support@hovedkvarteret.no\n\n')

	if isinstance(message, Exception):
		message = repr(message)

	win = qtwin.MessageDialog(parent,
	                          title = 'Database Error',
	                          message = message,
	                          height = 200,
	                          text = 'Original error message:\n' + '\n'.join(trace),
	                          showOk = True,
	                          showCancel = False,
	                          offerRestart = False)
	win.show()


def showTextDialog(parent, title, text, width=600, height=300, monospace=True):
	LOG.debug('')
	class AboutDialog(QtGui.QDialog):
		def __init__(self, parent):
			super(AboutDialog, self).__init__(parent)
			self.setWindowTitle(title)
			self.setWindowIcon(qicons.stupid.rails_unicorn.getQIcon())
			self.verticalLayout_2 = QtGui.QVBoxLayout(self)

			self.plainTextEdit1 = QtGui.QPlainTextEdit(self)
			self.plainTextEdit1.setFrameShape(QtGui.QFrame.NoFrame)
			self.plainTextEdit1.setReadOnly(True)
			self.verticalLayout_2.addWidget(self.plainTextEdit1)

			self.horizontalLayout = QtGui.QHBoxLayout()
			spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
			self.horizontalLayout.addItem(spacerItem)
			self.okButton = QtGui.QPushButton(self)

			self.horizontalLayout.addWidget(self.okButton)
			self.verticalLayout_2.addLayout(self.horizontalLayout)
			self.okButton.setText('Ok')
			self.okButton.clicked.connect(self.close)

		def resizeEvent(self, event):
			super(AboutDialog, self).resizeEvent(event)
			print(self.width(), self.height())

	message = qshot.get_environment()['text']
	##release_log = Path(qshot.PACKAGE_ROOT+'/CHANGELOG.txt').read()
	###message += '\n\n' + ('-'*100) + '\nRELEASE LOG:\n' + release_log
	dialog = AboutDialog(parent)
	dialog.plainTextEdit1.setPlainText(text)
	dialog.plainTextEdit1.setStyleSheet('font: 9pt')
	if monospace:
		dialog.plainTextEdit1.setFont(QtGui.QFont('courier'))
	dialog.resize(width, height)
	return dialog

def show_about_qshot(parent):
	LOG.debug('')

	class AboutDialog(QtGui.QDialog):
		def __init__(self, parent):
			super(AboutDialog, self).__init__(parent)
			self.setWindowTitle("Message")
			self.setWindowIcon(qicons.stupid.rails_unicorn.getQIcon())
			self.verticalLayout_2 = QtGui.QVBoxLayout(self)
			self.horizontalLayout_2 = QtGui.QHBoxLayout()

			# Show splascreen in About dialog. Silly
			##self.spalshLabel = QtGui.QLabel(self)
			##import _init_qt
			##self.spalshLabel.setPixmap(_init_qt.splashScreenPixmap())
			##self.verticalLayout_2.addWidget(self.spalshLabel)

			self.tabWidget = QtGui.QTabWidget(self)
			self.tab1 = QtGui.QWidget()
			self.horizontalLayout_3 = QtGui.QHBoxLayout(self.tab1)

			self.plainTextEdit1 = QtGui.QPlainTextEdit(self.tab1)
			self.plainTextEdit1.setFrameShape(QtGui.QFrame.NoFrame)
			self.plainTextEdit1.setReadOnly(True)

			self.horizontalLayout_3.addWidget(self.plainTextEdit1)
			self.tabWidget.addTab(self.tab1, 'Environment')

			self.tab2 = QtGui.QWidget()
			self.horizontalLayout_4 = QtGui.QHBoxLayout(self.tab2)
			self.plainTextEdit2 = QtGui.QPlainTextEdit(self.tab2)
			self.plainTextEdit2.setFrameShape(QtGui.QFrame.NoFrame)

			self.horizontalLayout_4.addWidget(self.plainTextEdit2)
			self.tabWidget.addTab(self.tab2, 'Release Log')
			self.horizontalLayout_2.addWidget(self.tabWidget)
			self.verticalLayout_2.addLayout(self.horizontalLayout_2)
			self.horizontalLayout = QtGui.QHBoxLayout()

			spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
			self.horizontalLayout.addItem(spacerItem)
			self.okButton = QtGui.QPushButton(self)

			self.horizontalLayout.addWidget(self.okButton)
			self.verticalLayout_2.addLayout(self.horizontalLayout)
			self.okButton.setText('ok')
			self.okButton.clicked.connect(self.close)

		def resizeEvent(self, event):
			super(AboutDialog, self).resizeEvent(event)
			print(self.width(), self.height())

	message = qshot.get_environment()['text']
	release_log = Path(qshot.PACKAGE_ROOT+'/CHANGELOG.md').read()
	#message += '\n\n' + ('-'*100) + '\nRELEASE LOG:\n' + release_log
	dialog = AboutDialog(parent)
	dialog.plainTextEdit1.setPlainText(message)
	dialog.plainTextEdit1.setStyleSheet('font: 10pt')
	dialog.plainTextEdit2.setPlainText(release_log)
	dialog.plainTextEdit2.setStyleSheet('font: 10pt')
	dialog.resize(800, 700)
	dialog.plainTextEdit1.setStyleSheet('font: 10pt')
	dialog.show()


class Message(QtGui.QDialog):
	def __init__(self, parent, title='Message', message=""):
		#assert parent is not None
		super(Message, self).__init__(parent)
		unicorn = qicons.stupid.rails_unicorn
		from qshot.ui.the_unicorn_says_ui import Ui_Form
		self.gui = Ui_Form()
		self.gui.setupUi(self)

		self.gui.unicorn.setPixmap(unicorn.getQPixmap())
		self.setWindowIcon(unicorn.getQIcon())

		self.setWindowTitle(title)
		self.gui.plainTextEdit.setPlainText(message)
		self.gui.okButton.clicked.connect(self.close)
		self.show()

	def resizeEvent(self, event):
		super(Message, self).resizeEvent(event)
		print(self.width(), self.height())


def showHistoryWindow(parent, entity_type, entity_id, standalone=False, column=''):
	LOG.debug(entity_type)
	import qshot.qgrid2.controller as qgrid_controller
	app = qshot.core.get_app_from_parent(parent)
	if standalone:
		qapp = QtGui.QApplication([])
	from qshot.qgrid2.controller import Controller

	columns = []
	column_widths = {'attribute_name': 106,
	                 'created_at': 113,
	                 'description': 493,
	                 'entity_name': 82,
	                 'entity_type': 67,
	                 'event_type': 71,
	                 'id': 50,
	                 'new_value': 100,
	                 'old_value': 100,
	                 'projectname': 56,
	                 'user': 50}
	for code, typ, hid in [
	    #('id', 'int', True),
	    ('created_at', 'date', False),
	    ('description', 'str', False),
	    ('event_type', 'str', True),
	    ('user', 'str', False),
	    #('entity_type', 'str', True),
	    #('entity_name', 'str', True),
	    ('attribute_name', 'str', False),
	    ('old_value', 'str', False),
	    ('new_value', 'str', False),
	    ]:
		columns.append({
		    'code': code,
		    'nicename': ' '.join([x.capitalize() for x in code.split('_')]),
		    'name': ' '.join([x.capitalize() for x in code.split('_')]),
		    'datatype': typ,
		    'hidden': hid,
			'html': code=='description',
		    'width': column_widths.get(code, 50)
		})

	assert c.CUSTOM_COLUMNS # ide helper
##	if column and column in entity.get(qshot.constants.properties, {}):
##		from qshot.api import ColumnSchemaCache
##		custcols = schema_cache = ColumnSchemaCache.get(entity['entity_type'],
##		                                                entity['project'],
##		                                                return_dict=True)
##		custcols = dict((k.split('/')[-1], v) for k,v in custcols.items())
##	else:
##		custcols = None
	column_clause = (" AND attribute_name='%s'" % column) if column else ''
	query = ("SELECT id, user, created_at, event_type, entity_type, entity_name, "
	         "attribute_name, old_value, new_value FROM eventlog "
	         "\nWHERE entity_type='%s' AND entity_id=%s %s "
	         "\nAND attribute_name NOT IN ('_thumbnail','_metadata') "
	         "\nORDER BY ID desc") % (entity_type, entity_id, column_clause)
	data = api.execute_query(query)

	for d in data:
		for k in ('old_value','new_value'):
			if d[k] in ("''", ''):
				d[k] = 'None'
			elif d[k]:
				if d[k][0] =="'":
					d[k] = d[k][1:]
				if d[k][-1] =="'":
					d[k] = d[k][:-1]
		if d['event_type'] == 'update':
			d['description'] = (u"{green}{user}{f} changed {green}{attribute_name}{f}"
								 " on {entity_type} {pink}'{entity_name}'{f}"
								 " from {yellow}{old_value}{f} to {yellow}{new_value}{f}"
								 ).format(yellow = '<font color=lightgreen>',
										  pink = '<font color=orange>',
										  green = '<font color=yellow>',
										  f = '</font>', **d)
		elif d['event_type'] == 'create':
			d['description'] =  (u"{username} created"
								  " {entity_type} '{entity_name}'") % locals()

	mainWindow = parent.topLevelWidget()

	class HistoryWindow(QtGui.QMainWindow):
		def event(self, event):
			if event.type() == QtCore.QEvent.KeyPress \
			   and event.key() == QtCore.Qt.Key_Escape:
				self.close()
				return False
			else:
				return super(HistoryWindow, self).event(event)
	histWindow = HistoryWindow(mainWindow)

	grid = qgrid_controller.Controller(histWindow,
	                                   APPX=app,
	                                   lazy = False,
	                                   objectName2018 = 'qshot_eventlog3',
	                                   #app_id = ['qshot', 'eventlog2'],
	                                   columnConfig = columns,
	                                   data = data)
	histWindow.setCentralWidget(grid.VIEW)

	import weakref
	ref = weakref.proxy(histWindow)
	if not hasattr(mainWindow, '_dialogs'):
		mainWindow._dialogs = {qshot.constants.DLG_TASKHISTORY:[]}
	mainWindow._dialogs[qshot.constants.DLG_TASKHISTORY].append(ref)

	histWindow.resize(1200, 400)
	histWindow.setWindowTitle('Task History')
	histWindow.show()

	if standalone:
		qapp.exec_()


class HelpPage(QtGui.QWidget):
	_url = ('file:///%s/intro.html' % _qshot_bootstrap.DOCS_DIR).replace('\\', '/')

	def __init__(self, parent):
		super(HelpPage, self).__init__(parent)
		LOG.debug(self._url)
		assert parent is not None
		self.config_page = {'auto_load': True} # hacky schmacky
		self.page_type = 'Help'
		self.setObjectName('HelpPage')
		if qshot.EXECUTABLE in ('nuke','houdini'):
			return
		import qshot.qt.QtWebKit as QtWebKit
		if QtWebKit._ENABLE_QTWEBKIT:
			from qshot.qt.QtWebKit import QWebView
			layout = QtGui.QVBoxLayout(self)
			self.webview = QtWebKit.QWebView(self)
			layout.addWidget(self.webview)
			#self.webview.settings().setAttribute(QWebSettings.PluginsEnabled, True);
			self.webview.setUrl(QtCore.QUrl(self._url))
	def _onShow(self):
		pass


class FontSizeMenu(QtGui.QMenu):
	signal_setFontSize = QtCore.Signal(str)
	def __init__(self, parent):
		super(FontSizeMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.setTitle('Font Size')
		qth.makeAction(self, 'Increase (Control +)', lambda *x: self.emitSignal('+'))
		qth.makeAction(self, 'Decrease (Control -)', lambda *x: self.emitSignal('-'))
		self.addSeparator()
		qth.makeAction(self,  '9', lambda *x: self.emitSignal( '9'))
		qth.makeAction(self, '10', lambda *x: self.emitSignal('10'))
		qth.makeAction(self, '11', lambda *x: self.emitSignal('11'))
		qth.makeAction(self, '12', lambda *x: self.emitSignal('12'))
		qth.makeAction(self, '13', lambda *x: self.emitSignal('12'))
		qth.makeAction(self, '14', lambda *x: self.emitSignal('14'))
		qth.makeAction(self, '16', lambda *x: self.emitSignal('16'))
		self.addSeparator()
		qth.makeAction(self, 'Restore', lambda *x: self.emitSignal('-1'))

	def emitSignal(self, size):
		LOG.debug(size)
		self.signal_setFontSize.emit(size)

def runTest(what, window):
	import _qt_tests
	reload(_qt_tests)
	if what=='main':
		_qt_tests.cycleAllPages(window)
	elif what=='edit':
		_qt_tests.editColumnTest(window)
	elif what=='click':
		_qt_tests.clickGridTest(window)

def showUsd(parent):
	"""
	USD_ROOT=C:\qvisten_pipeline\USD\usd_19.11
	PXR_PLUGINPATH_NAME=C:\qvisten_pipeline\USD\plugins\tutorialPlugin
	PATH=C:\qvisten_pipeline\USD\usd_19.11\lib;C:\qvisten_pipeline\USD\usd_19.11\bin;C:\qvisten_pipeline\USD\usd_19.11\lib;
	"""
	if r'C:\qvisten_pipeline\U2SD\plugins' not in sys.path:
		sys.path.append(r'C:\qvisten_pipeline\USD\plugins')
		sys.path.append(r'C:\qvisten_pipeline\USD\usd_19.11\lib\python')
		os.environ['PATH'] = os.environ['PATH'] + (';C:\qvisten_pipeline\USD\usd_19.11\lib;'
		                                           'C:\qvisten_pipeline\USD\usd_19.11\bin;')
		os.environ['USD_ROOT'] = r'C:\qvisten_pipeline\USD\usd_19.11'
		os.environ['PXR_PLUGINPATH_NAME'] = r'C:\qvisten_pipeline\USD\plugins\tutorialPlugin'
	import pxr.Usdviewq as Usdviewq
	sys.argv = [sys.argv[0], r'c:\qvisten_pipeline\USD\usd_19.11\less_simple_light_test.usd_rop2.usd']
	Usdviewq.Launcher().Run()

if __name__=='__main__':
	import qshot.core.application
	app = qshot.core.application.Application(id_2018=[qshot.__id2__, 'MenuTest'])

	qapp = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QHBoxLayout(mainWidget)

	b1 = QtGui.QPushButton('Debug')
	menu = DebugMenu(mainWidget, app)
	b1.setMenu(menu)
	layout.addWidget(b1)

	b2 = QtGui.QPushButton('Tools')
	menu = ConfigMenu(mainWidget, app)
	b2.setMenu(menu)
	layout.addWidget(b2)

	mainWidget.show()
	qapp.exec_()
