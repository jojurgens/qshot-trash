# -*- coding: utf-8-*-

import os
import pprint
import sys
import time
from functools import partial

import _qshot_bootstrap
import qshot
import qshot.actions.dialogs as acdialogs
import qshot.actions.run_script as acrun
import qshot.config as CONFIG
import qshot.core
import qshot.gui.tooltips
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.widgets
from qshot import Path
from qshot import constants as c
from qshot import loggers
from qshot.core import credentials
from qshot.lib import qdebug
from qshot.lib.qdebug import widgets as qdebug_widgets
from qshot.qsix import reload
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import qtawesome

LOG = loggers.getLogger(__name__)

if qshot.TYPE_CHECKING:
	from qshot.gui.main import QshotWindow
	from qshot.application import QshotApp

PROJECTS = ('sabeltann2', 'fullgass', 'julenissen')

class ConfigMenu(QtGui.QMenu):
	signal_restore_defaults = QtCore.Signal()
	signal_save_settings    = QtCore.Signal(bool)
	show_about_qshot        = QtCore.Signal()
	signal_command          = QtCore.Signal(str, object)

	_log = loggers.getLogger(__name__+'.ConfigMenu')

	def __init__(self, parent, APPX):
		# type: (QtGui.QWidget, QshotApp) -> None
		self._log.debug('')
		QtGui.QMenu.__init__(self, parent)
		self._DICT = self.__dict__
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ConfigMenu')
		self._app_id = self.appx.id_2018
		self.mainWindow = self.appx.window # type: QshotWindow

		self.report_window = None
		self.setTearOffEnabled(True)
		self.addItems()

	def get_settings(self):
		qshot.RAISE_HELL('get_settings')
		if not self._app_id:
			return
		qsettings = QtCore.QSettings(*self._app_id)
		settings = {
			'projectname': qsettings.value('projectname'),
			'page': qsettings.value('page'),
		}
		return settings

	settings = get_settings

	def addItems(self):
		self._log.debug('')


		qth.makeAction2(
			self, 'Cfx Manager',
			lambda: acrun.show_cfx_manager(self.mainWindow.project['code']),
			icon=ima.icon2('fa.copyright'),
		)

		self.addMenu(self._historyMenu())
		self.addMenu(self._scheduleMenu())

		self.addSeparator()
		self._maintenanceMenu()
		##fontMenu = FontSizeMenu(self)
		##fontMenu.signal_setFontSize.connect(
		##    lambda x: self.signal_command.emit('setFontSize', x))
		##self.addMenu(fontMenu)

		self.addSeparator()

		qth.makeAction(
		    self, 'Save Settings',
		    lambda *x: self.mainWindow.saveWindowSettings(writeJson=True),
		    qtawesome.icon('fa.save')
		)

		qth.makeAction(
		    self, 'Restore Defaults',
		    lambda *x: self._emit_restore_defaults(),
		    qtawesome.icon('fa.mail-reply')
		)
		self.addSeparator()

		if CONFIG.SHOW_DUPE_BUTTON:
			qth.makeAction(
			    self, 'Start new Qshot',
			    lambda *x: self.appx.restart(exit=False),
			    qicons.actions.duplicate_window_darkbg,
			)

		qth.makeAction(
		    self, 'Restart Qshot',
		    lambda *x: self.appx.restart(exit=True),
		    qicons.actions.undo_grey_16,
		)
		self.addSeparator()

		qth.makeAction(
		    self, 'Show Log File',
		    lambda *x: Path(_qshot_bootstrap._LOGFILE).selectfile(),
			qicons.icons.log,
			enabled = _qshot_bootstrap._LOGFILE != ''
		)

		qth.makeAction(
		    self, 'Show Keyboard Shortcuts',
		    lambda *x: self.mainWindow._hotkeys.showHelp(),
		    qicons.film.clapper_blue,
		)
		qth.makeAction(
		    self, 'About QShot',
		    lambda *x: self.show_about_qshot.emit(),
		    qicons.film.clapper_blue,
		)
		if CONFIG._old_debug_settings['show_menu_labels']:
			qth.makeAction(self, 'm-9731')

	def _historyMenu(self):
		menu = QtGui.QMenu(self)
		menu.setTitle('History')
		menu.setTearOffEnabled(True)

		for prj in PROJECTS: # dbconfig
			qth.makeAction(
			    menu, '%s Task History' % prj.capitalize(),
			    partial(acrun.show_history, 'task', prj),
			    icon=qicons.icons.history,
			    noBool=True,
			)
		menu.addSeparator()

		for prj in PROJECTS: # dbconfig
			qth.makeAction(
			    menu, '%s Editorial History' % prj.capitalize(),
			    partial(acrun.show_history, 'editorial', prj),
			    icon=qicons.icons.menu,
			    noBool=True,
			)
		return menu

	def _scheduleMenu(self):
		menu = QtGui.QMenu(self)
		menu.setTitle('Scheduling')
		menu.setTearOffEnabled(True)

		def inmport_omni_csv():
			if not qshot._PY3:
				QtGui.QMessageBox.information(
					self.mainWindow, 'OmniPlan Import',
					'OmniPlan Import is not supported in Python 2',
				)
			else:
				from qshot.programs.omniplan.gui import main
				self.omniImporter = main(self.mainWindow)
				self.omniImporter.show()


		# TaskStatus
		qth.makeAction(
		    menu, 'Schedule/Status',
		    partial(acdialogs.showScheduleWindow, self.mainWindow),
		    qicons.view.calendar,
		    noBool=True,
		)
		qth.makeAction2(
		    menu, 'Import OmniPlan Csv...',
		    inmport_omni_csv,
		    icon=qicons.logos.omniplan,
		)
		menu.addSeparator()

		def omniExport(typ, prj):
			acrun.omniplan_dump(typ, prj)

		for prj in PROJECTS:
			qth.makeAction2(
			    menu, 'Export Assets to OmniPlan (%s)' % prj,
			    partial(omniExport, 'Asset', prj),
			    icon=qicons.filetypes.excel,
			)
			qth.makeAction2(
			    menu, 'Export Seqs to OmniPlan (%s)' % prj,
			    partial(omniExport, 'Sequence', prj),
			    icon=qicons.filetypes.excel,
			)

		#menu.addSeparator()
		#qth.makeAction2(
		#    menu, 'Batch create tasks...',
		#    acrun.bulk_create_tasks,
		#    icon=qicons.icons.command_prompt_16,
		#)
		return menu

	def _maintenanceMenu(self):
		maintenance = QtGui.QMenu(self)
		self.addMenu(maintenance)
		maintenance.setTitle('Maintenance')
		maintenance.setTearOffEnabled(True)

		qth.makeAction2(
		    maintenance, 'Update Sequence Tasks...',
		    lambda x: acrun.maintenance('sequence_task_status'),
		    icon=qicons.icons.command_prompt_16,
		)

		qth.makeAction2(
		    maintenance, 'Update Sequence shot count, assets...',
		    lambda x: acrun.maintenance('sequence_summaries'),
		    icon=qicons.icons.command_prompt_16,
		)

		qth.makeAction2(
		    maintenance, 'Update Sequence thumbnails...',
		    lambda x: acrun.maintenance('sequence_set_thumbnail'),
		    icon=qicons.icons.command_prompt_16,
		)

	def _emit_restore_defaults(self):
		self._log.debug('')
		self.signal_restore_defaults.emit()

		QtGui.QMessageBox.information(
			self.appx.window, 'Revertarooni',
			'Preferences have been reset to default.'
			'\nChanges take effect after Qshot restart.',
		)

	def resize_window(self, width, height):
		self.parent().resize(width, height)

	def mainWindow(self):
		return self.mainWindow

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




_TIPS = qshot.gui.tooltips.DebugMenuTips


class DebugMenu(qshot.qt.widgets.MenuWithTips):
	signal_debugMenuCommand = QtCore.Signal(str, dict)

	def __init__(self, parent, APPX):
		# type: (QtGui.QMenu, QshotApp) -> None
		super(DebugMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.appx = qshot.core.connect_to_app2(self, APPX, 'DebugMenu')
		self.setTitle('Debug')
		self.setTearOffEnabled(True)

		self._parent = parent
		self._shell = None
		self.mainWindow = self.appx.window # type: MainWindow
		menu = self

		qth.makeAction(
			menu, 'Script Editor...',
			lambda: self.showShell('scripteditor'),
			qicons.icons.command_prompt,
			shortcut = 'Ctrl+Alt+E',
		)

		if not qshot.qt._QT5:
			qth.makeAction(
				menu, 'IPython...',
				lambda: self.showShell('ipython'),
				qicons.Icon(
					r"C:\Python27\Lib\site-packages\qtconsole\resources\icon\JupyterConsole.svg"
				).QIcon,
				shortcut = 'Ctrl+Alt+Y',
			)
			qth.makeAction(
				menu, 'Shell...',
				lambda: self.showShell('spydershell'),
				qicons.icons.command_prompt_16,
				shortcut = 'Ctrl+Alt+Y',
			)

		qth.makeAction(
			menu, 'Enable Logging/Show LogWindow',
			lambda: self._runCommand(
				'Enable Logging', self.appx.execute_command, c.CMD_SHOW_LOGWINDOW
			),
			qicons.icons.log,
			shortcut = 'Ctrl+L',
			tooltip = _TIPS.logWindow,
		)
		menu.addSeparator()
		qth.makeAction(
			menu, 'Wing Debug',
			lambda: self._runCommand('Wing Debug', qdebug.wing),
			qicons.apps.wing_ide,
			shortcut = 'Alt+W',
			tooltip = _TIPS.wingIDE,
		)
		qth.makeAction(
			menu, 'Reload Code',
			lambda: self._runCommand('Reload Scripts', qshot.refresh),
			qicons.actions.refresh,
			shortcut = 'Alt+R',
			tooltip = _TIPS.reloadScripts,
		)
		menu.addSeparator()

		qth.makeAction(
			menu, 'Run Page Tests',
			lambda: self.signal_debugMenuCommand.emit('runPageTests', {}),
			ima.icon2('run', color = QtGui.QColor(200, 200, 200)),
			shortcut = 'Ctrl+Shift+P',
			tooltip = _TIPS.pageTest,
		)
		qth.makeAction(
			menu, 'Run All Page Tests',
			lambda: self.signal_debugMenuCommand.emit('runAllPageTests', {}),
			ima.icon2('run', color=QtGui.QColor(200, 200, 200)),
			shortcut = 'Ctrl+Alt+P',
			tooltip = _TIPS.pageTest
		)
		self.addSeparator()

		qth.makeAction(
			menu, 'Launch Qshot TestDB',
			lambda: self.launchWithTestDb('qshot'),
			ima.icon2('run', color = QtGui.QColor(200, 200, 200))
		)
		def _addTestingMenu(self):
			# Old click tests. Kind'a broken
			testingMenu = QtGui.QMenu(menu)
			testingMenu.setTitle('Gui Testing')
			testingMenu.setTearOffEnabled(True)
			menu.addMenu(testingMenu)

			qth.makeAction(
				testingMenu, 'Edit Test',
				lambda: self.signal_debugMenuCommand.emit('runEditTest', {}),
			)
			qth.makeAction(
				testingMenu, 'Click Test',
				lambda: self.signal_debugMenuCommand.emit('runClickTest', {}),
				shortcut='Ctrl+Alt+K',
				tooltip=_TIPS.clickTest,
			)
			qth.makeAction(
				testingMenu, 'Gallery Test',
				lambda: self.signal_debugMenuCommand.emit('runGalleryTest', {}),
				shortcut='Ctrl+Alt+G',
				tooltip=_TIPS.clickTest,
			)
			return testingMenu
		self.testingMenu = _addTestingMenu(self)



		if qshot.debug.DEBUGGERI.split_entpage_gui:
			from qshot.gui.pages import entity_page_gui_split as entity_page_gui
		else:
			from qshot.gui.pages import entity_page_gui

		self.pageDebugMenu = entity_page_gui.PageDebugMenu(self, self.mainWindow)
		self.pageDebugMenu.setTitle('Gui Debug')
		self.addMenu(self.pageDebugMenu)

		self.iconMenu = iconMenu(self, exec_=False)
		self.addMenu(self.iconMenu)
		self.addSeparator()

		def _addErrorMenu(self):
			errorMenu = QtGui.QMenu(self)
			errorMenu.setTitle('Error Handling')
			errorMenu.setTearOffEnabled(True)
			self.addMenu(errorMenu)

			qth.makeAction(
				errorMenu, 'Create Database Error',
				lambda *x: self.createDatabaseError(),
				qicons.icons.bug
			)

			qth.makeAction(
				errorMenu, 'Destroy SQlAlchemy Session',
				lambda *x: self.destroySession(),
				qicons.icons.bug,
				tooltip = _TIPS.destroySession
			)

			qth.makeAction(
				errorMenu, 'Raise Exception',
				lambda *x: self.raiseException(),
				qicons.icons.bug
			)

			qth.makeAction(
				errorMenu, 'Raise Hell', lambda *x: self.raiseHell(), qicons.icons.bug
			)

			#qth.makeAction(errorMenu, 'InstaKill DB Connection',
			#	           lambda: acrun.kill_database_connections(instakill=True),
			#	           qicons.actions.kill)
			return errorMenu
		self.errorMenu = _addErrorMenu(self)

		self.messageMenu(menu)
		menu.addSeparator()

		qth.makeAction(
			menu, 'Database Connections...',
			lambda x: show_database_connections(self.mainWindow),
			qicons.icons.database,
		)

		apiMenu = ApiVersionMenu(self)
		apiMenu.setTitle('Web Api')
		self.addMenu(apiMenu)

		qshot._API2_SWITCH
		def toggleApi2(state):
			self.appx.preferences2018.set_preference_value('api2', state)
			self.mainWindow.gui.api2butt.setVisible(True)

		self._api2Action = qth.makeAction(
			menu, 'Api 2 beta',
			toggleApi2,
			checkable = True
		)

		self._api2DebugAction = qth.makeAction(
			menu, 'Api 2 debug (slow)',
			lambda x: self.appx.preferences2018.set_preference_value('api2_compare', x),
			checkable = True,
			checked = self.appx.preferences2018.get('api2_compare', False)
		)

		menu.addSeparator()
		self.experimentsMenu = self._addExperimentsMenu()


	def _addExperimentsMenu(self):
		experimentsMenu = QtGui.QMenu(self)
		experimentsMenu.setTitle('Experiments')
		experimentsMenu.setTearOffEnabled(True)
		self.addMenu(experimentsMenu)

		def reloadTagColors():
			from  qshot.qt.style.stylesheet.tag_colors import TagColors
			TagColors.refresh = True
			self.appx.page().reloadGridFromPage()

		qth.makeAction(
			experimentsMenu, 'Reload Tag Colors (crashy)',
			reloadTagColors,
			qicons.icons.colorwheel,
		)
		qth.makeAction(
			experimentsMenu, 'Edit Tag Colors',
			lambda: Path(r'S:\pipeline\qscripts\qshot\global_settings').startfile()
		)
		experimentsMenu.addSeparator()

##		if qshot.DEBUGMODE:
##			qth.makeAction(
##				experimentsMenu, 'Edit Main Gui Colors...',
##				lambda *x: self.showColorEditor(),
##				qicons.icons.colorwheel,
##				tooltip = 'This doesnt work at all'
##			)

		qth.makeAction(
			experimentsMenu, 'QtAwesome...',
			self.showQtAwesome,
			tooltip=(
				'Demo app for the Qt implememtation of FontAwesome.\n%s'
				% os.path.normpath(qshot.ROOT + '/qt/qtawesome')
		))

		qth.makeAction(
		    experimentsMenu, 'Dayu Widgets...',
		    self.showDayuWidgets,
		    qicons.Icon(
		        r"C:\qvisten_pipeline\qshot\vendor\dayu_widgets\dayu_widgets\static\avatar.png"
		        ).QIcon,
		    tooltip=(
		        'Demo app for Dayu Widgets.'
		        '\nC:\qvisten_pipeline\qshot\vendor\dayu_widgets'
		        ),
		)

		qth.makeAction(
			experimentsMenu,
			'Apply Dayu Style',
			self.applyDayuStyle,
			qicons.Icon(
				r"C:\qvisten_pipeline\qshot\vendor\dayu_widgets\dayu_widgets\static\avatar.png"
			).QIcon,
		)
		def qsd_version():
			from qshot.filesys.qsd_commands import version_info
			info = version_info(self.mainWindow)
			from qshot.lib.qdebug.widgets import TracebackDialog
			dlg = TracebackDialog(
				self.mainWindow, title='Happy Ballz',
				message='foo=barf', detailsText=info, courier=True
			)
			dlg.resize(999, 444)
			dlg.exec_()

		experimentsMenu.addSeparator()
		qth.makeAction(
			experimentsMenu, 'QSD test', qsd_version
		)

	def showEvent(self, e):
		with qshot.qt.BlockAppSignals():
			api2 = self.appx.preferences2018.get('api2', False)
			self._api2Action.setChecked(api2)
			self._api2DebugAction.setEnabled(api2)
		super(DebugMenu, self).showEvent(e)

	def launchWithTestDb(self, what):
		"""
		/usr/local/bin/python3.10 "$HOME/Library/Application Support/qvisten/qshot/qshot-beta/qshot/apps/qclock/__main__.py" -testdb;
		'/usr/local/bin/python3.10 "$HOME/Library/Application Support/qvisten/qshot/qshot-beta/qshot/gui/main.py" -testdb'
		"""
		self.mainWindow.showMinimized()
		os.system('/usr/local/bin/python3.10 "$HOME/Library/Application Support/qvisten/qshot/qshot-beta/qshot/gui/main.py" -testdb')
		"""subprocess.Popen(
			['/usr/local/bin/python3.10',

				"$HOME/Library/Application Support/qvisten/qshot/qshot-beta/qshot/gui/main.py",
				"-testdb"
			 ]
		)"""

	def _runCommand(self, popupText, func, *args):
		if popupText:
			self.signal_debugMenuCommand.emit(
				'showPopup', {'message': popupText, 'timeout': 1000}
			)
		self.appx.gui.setBusyCursor(restore=1000)
		func(*args)

	def showScriptEditor(self):
		#self._scriptEditorShown = True
		self.appx.execute_command('show_scripteditor')

	def showShell(self, what):
		if what=='ipython' and self._shell not in (None, 'ipython'):
			self.appx.show_warning(
				'Cannot show IPython after ScriptEditor or Shell has been loaded',
				'Incompatibilitilitylity Warning'
			)
			return
		elif what!='ipython' and self._shell=='ipython':
			self.appx.show_warning(
				'Cannot show %s after IPython has been loaded' % what,
				'Incompatibilitilitylity Warning',
			)
			return
		self._shell = what
		self.appx.execute_command('show_'+what)

	def messageMenu(self, menu):
		subMenu = QtGui.QMenu(menu)
		subMenu.setTitle('Messages')
		subMenu.setTearOffEnabled(True)
		menu.addMenu(subMenu)

		def logLevels():
			from qshot import loggers
			levels = sorted([
				(k, v) for k, v in loggers._levelNames.items()
				if isinstance(k, int) and k > 0
			])

			LOG.info(', '.join([x[1] for x in levels]))
			for level, name in levels:
				func = getattr(LOG, name.lower())
				func('%s (%i)' % (name, level))
				# Make sure LogView window manages to catch everything
				time.sleep(0.1)

		qth.makeAction(subMenu, 'Log LogLevels', logLevels)

		qth.makeAction(
			subMenu, 'Show Message',
			lambda *x: self.appx.show_info('hello')
		)
		qth.makeAction(
			subMenu, 'Show Warning',
			lambda *x: self.appx.show_warning('Look behind you!', 'Warny')
		)

		def showError(*x):
			try:
				make_wrongness() # type: ignore
			except Exception as err:
				self.appx.show_error('wrongness')
				self.appx.show_error(err)
				self.appx.show_error(err, title='We gonna DIIIIEEE',
									 raise_exception=True)
		qth.makeAction(subMenu, 'Show Error', showError)
		subMenu.addSeparator()

		qth.makeAction(
			subMenu, 'Rollbar: Report Exception',
			lambda *x: self.reportException(),
			qicons._ROOT + '/logos/rollbar.ico'
		)

		qth.makeAction(
			subMenu, 'RollBar: Send Message',
			lambda *x: self.appx.report_message('hello'),
			qicons._ROOT + '/logos/rollbar.ico'
		)

		qth.makeAction(
			subMenu, 'Show StackTrace',
			lambda *x: self.showStackTrace()
		)
		qth.makeAction(
			subMenu, 'Show StackTrace2',
			lambda *x: self.showStackTrace2()
		)

	def showColorEditor(self):
		#import qshot.qt.style.config.editors.ColorEditor
		from qshot.qt.darkscheme import EditScheme
		self._colorEditor = EditScheme(self.mainWindow)
		self._colorEditor.show()

	def showDayuWidgets(self):
		# Force Qt.py to use same Qt as QShot
		os.environ['QT_PREFERRED_BINDING'] = qshot.qt.QT_VERSION

		# C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\vendor\dayu_widgets\__init__.py
		# C:\qvisten_pipeline\qshot\vendor\dayu_widgets\menu_tab_widget.py
		import dayu_widgets # type: ignore
		os.environ.pop('QT_PREFERRED_BINDING')
		examples_syspath = os.path.dirname(dayu_widgets.__file__)
		if examples_syspath not in sys.path:
			sys.path.insert(0, examples_syspath)
		from examples import demo # type: ignore
		sys.path.pop(0)
		from dayu_widgets import dayu_theme # type: ignore
		self.demoWidget = demo.MDemo(self.mainWindow.centralWidget())
		dayu_theme.apply(self.demoWidget)
		self.demoWidget.show()

	def showQtAwesome(self):
		from qshot.qt.qtawesome.icon_browser import IconBrowser
		self._qtAwesome = IconBrowser(self.mainWindow)
		self._qtAwesome.show()

	def applyDayuStyle(self):
		from dayu_widgets import dayu_theme # type: ignore
		dayu_theme.apply(self.mainWindow)

	def createDatabaseError(self):
		from qshot.sql.model import Shot
		shot = Shot(code=[1, 2, 3])
		shot.add_to_session()
		shot.commit(auto_reconnect=False)

	def destroySession(self):
		"""
		Purposely do something that will invalidate the session.
		This is to test Qshot's automatic reconnect functionality."""
		from qshot.sql.session import SESSION
		SESSION.SHOW_DIALOG_HACK = self.appx.show_info
		from qshot.sql.model import Shot
		try:
			shot = Shot(code=[1,2,3])
			shot.add_to_session()
			shot.commit(auto_reconnect=False)
		except Exception as err:
			qdebug_widgets.showTracebackDialog(self.mainWindow)

	def raiseException(self):
		raise OverflowError('Oh my GODD!')

	def raiseHell(self):
		qshot.RAISE_HELL('Hellraiser!', echo=True)

	def reportException(self):
		try:
			self.raiseException()
		except:
			self.appx.report_exception()

	def showStackTrace(self):
		try:
			self.raiseException()
		except Exception as err:
			qdebug_widgets.showTracebackDialog(self.mainWindow)

	def showStackTrace2(self):
		try:
			self.raiseException()
		except Exception as err:
			qdebug_widgets.showTracebackDialog(
				self.mainWindow,
				title = 'Shit got sick',
				message = 'Stop doing stupid stuff',
				raise_exception=False
			)




class HelpMenu(qshot.qt.widgets.MenuWithTips):
	show_about_qshot = QtCore.Signal()
	show_hotkeys = QtCore.Signal()

	def __init__(self, parent, APPX):
		super(HelpMenu, self).__init__(parent)
		import webbrowser
		qth.makeAction(
			self, 'Qshot Introduction',
			lambda *x: webbrowser.open('https://coda.io/d/Qvisten_diKOJDJdz3O/Qshot_suDUB#_lu2Sc'),
		    qicons.film.clapper_blue,
		)
		qth.makeAction(
			self, 'QClock/Time Reporting',
			lambda *x: webbrowser.open('https://coda.io/d/Qvisten_diKOJDJdz3O/QClock-Time-Reporting_suWYt'),
		    qicons.launcher.clock,
		)
		self.addSeparator()

		qth.makeAction(
		    self, 'Hotkeys',
		    lambda *x: self.show_hotkeys.emit(),
		    qicons.film.clapper_blue,
		)
		qth.makeAction(
		    self, 'About QShot',
		    lambda *x: self.show_about_qshot.emit(),
		    qicons.launcher.clock
		)

class ApiVersionMenu(QtGui.QMenu):

	def __init__(self, parent, qclock=False):
		super(ApiVersionMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self._addActions(qclock)

	def _addActions(self, qclock):
		CREDENTIALS = credentials.rest_credentials()
		actions = []

		rest_enabled = qshot.REST or not qclock
		if qclock:
			actions.append(qth.makeAction(
				self, 'Database Connection',
				self.useDb,
				checkable = True,
				checked = not rest_enabled,
				enabled = not rest_enabled,
			))

		current_url = CREDENTIALS.api_url
		actions.extend([
			qth.makeAction(
				self, 'Api Prod',
				lambda *x: self.useapi(CREDENTIALS._prod, 'gui override 1'),
				checkable = True,
				checked = rest_enabled and current_url==CREDENTIALS._prod,
			),
			qth.makeAction(
				self, 'Api Dev',
				lambda *x: self.useapi(CREDENTIALS._dev, 'gui override 2'),
				checkable = True,
				checked = rest_enabled and current_url==CREDENTIALS._dev,
			),
			qth.makeAction(
				self, 'Api Live',
				lambda *x: self.useapi(CREDENTIALS._live, 'gui override 3'),
				checkable = True,
				checked = rest_enabled and current_url==CREDENTIALS._live,
			),
			qth.makeAction(
				self, 'LocalHost',
				lambda *x: self.useapi(CREDENTIALS._local, 'gui override 4'),
				checkable = True,
				checked = rest_enabled and current_url==CREDENTIALS._local,
			)
		])
		grp = QtGui.QActionGroup(self)
		for ac in actions:
			grp.addAction(ac)

		self.addSeparator()
		qth.makeAction(self, 'QApi Test', self.test)
		self.addSeparator()
		for WAT in ('Standard', 'Multiple Recipients', 'CC', 'BCC', 'Wrong Mail'):
			qth.makeAction(self, 'Email Test - %s' % WAT, lambda x, vat=WAT: self.testMail(vat))
		self.addSeparator()
		qth.makeAction(self, 'Email Test (Azure)', lambda: self.testMail('Standard', azure=True))

	def useDb(self, *x):
		import qshot
		qshot.REST = False
		qshot.REST_NO_SQLA = False
		from qshot.sql import session, base
		if not session.SESSION:
			session.setup_session()
			base.EntityBase._session = session.SESSION

	def useapi(self, url, from_where):
		CREDENTIALS = credentials.rest_credentials()
		qshot.REST = True
		CREDENTIALS.set_url(url, from_where),

	def test(self):
		from qshot import _api_request
		from qshot.qt.widgets.dialogs import TextDialog2

		response = _api_request('/qclock/qshot/info', return_data=False)
		TextDialog2(
			qshot.get_app(self).window,
			title = 'Daniel made such a nice little API. So sad he quit',
			text = '<pre>%s</pre>' % pprint.pformat(response),
			html = True
		).exec_()

	def testMail(self, what, azure=False):
		from qshot.qt.widgets.dialogs import TextDialog2
		import datetime
		from qshot.api.mail import send_mail

		import time
		from qshot.lib.helpers import lorem_ipsum
		tm = time.time()
		now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
		current_user_mail = qshot.LoggedInUser.data['email']
		defaults = {
			'to':      current_user_mail,
			'subject': "MAIL TEST",
			'body':     "Ålen Børre og ørreten Åsmund drakk så mye øl fra en bøtte at de måtte bæsje",
			'azure': azure,
			'return_data': False,
		}
		options = {
			'Standard': {
				#'to': 'jo@qvisten.no',
			},
			'Multiple Recipients': {
				'to': 'jojurgens@gmail.com',
			},
			'CC': {
				'to': current_user_mail,
				'cc': 'jojurgens@gmail.com',
			},
			'BCC': {
				'to': current_user_mail,
				'bcc': 'jojurgens@gmail.com',
			},
			'Wrong Mail': {
				'to': 'SikleFar@qvisten.no,jo@qvisten.no',
			},
		}
		defaults.update(options[what])
		defaults['subject'] += ' - %s - %s' % (what, now)

		response = send_mail(**defaults)
		response['time'] = '{:1f} sec'.format(time.time()-tm)

		TextDialog2(
			qshot.get_app(self).window,
			title='Check your InBox!',
			text='<pre>%s</pre>' % qshot.qsix.escape(pprint.pformat(response)),
			html=True,
		).exec_()



def iconMenu(parent=None, dir_path=":/", exec_=True):
	if exec_:
		qapp = QtGui.QApplication([])
	from qshot.gui.ui.icons import qrc # type: ignore
	from qshot.gui.ui.icons_gui import gui_qrc # type: ignore

	def set_clipboard_text(text):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)

	menu = QtGui.QMenu('Icons', parent)
	qdir_iter = QtCore.QDirIterator(dir_path,  QtCore.QDirIterator.Subdirectories)
	processed_dirs = set()
	while qdir_iter.hasNext():
		if qdir_iter.next():
			file_path = qdir_iter.filePath()
			file_name = qdir_iter.fileName()
			dir_name = "/".join(file_path.split("/")[:-1])
			if dir_name not in processed_dirs:
				if dir_name.startswith(':/qt-project.org/'):
					try:
						name = 'qt - ' + dir_name.split("/")[3]
					except:
						name = 'qt - ' + dir_name.split("/")[-1]
				else:
					name = dir_name
				submenu = QtGui.QMenu(name.replace(':/', ''), menu)
				menu.addMenu(submenu)
				processed_dirs.add(dir_name)
			action = QtGui.QAction(QtGui.QIcon(file_path), file_name, menu)
			submenu.addAction(action)
			action.triggered.connect(lambda checked, path=file_path: set_clipboard_text(path))
	if exec_:
		menu.show()
		qapp.exec_()
	return menu



# Refactor - this class will be moved out soon, but keeping it here now for diffing
class HotKeys(object):
	# FixMe: this class accesses too much on window
	def __init__(self, window):
		self.window = window
		self._log = window._log

	def setup(self):
		window = self.window # type: QshotWindow
		self._hotkeyActions = [
			('Ctrl+Space',     lambda: window.cmd_play(),     'Play all in Rv'),
			('Space',          lambda: window.cmd_play(True), 'Play selected in Rv'),
			('Q',              lambda: window.cmd_play(quickPreview=True), 'Play single shot/version in QShot\'s embedded VLC playerVLC '),

			('Alt+`',         lambda: window._hideThings('header'),     'Toggle showing bottom and right panels'),
			('Alt+|',         lambda: window._hideThings('header'),     'Toggle showing bottom and right panels'), # same as ` on Norwegian keyboards

			('`',             lambda: window._hideThings('panels'),     'Toggle showing bottom and right panels'),
			('|',             lambda: window._hideThings('panels'),     'Toggle showing bottom and right panels'), # same as ` on Norwegian keyboards

			('Ctrl+`',         lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'),
			('Ctrl+|',         lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'), # same as ` on Norwegian keyboards
			('Shift+`',        lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'),
			('Shift+|',        lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'), # same as ` on Norwegian keyboards
			('Ctrl+Shift+`',   lambda: window._hideThings('all'),       'Toggle showing left sidebar'),
			('Ctrl+Shift+|',   lambda: window._hideThings('all'),       'Toggle showing left sidebar'), # same as ` on Norwegian keyboards

			('Ctrl+Left',      lambda: self.hotkeyPressed('Ctrl+Left'),  'Previous Something'),
			('Ctrl+Right',     lambda: self.hotkeyPressed('Ctrl+Right'), 'Next Something'),

			('Alt+Left',       lambda: window.pageLoader.history.go(-1), 'Go to previous page'),
			('Alt+Right',      lambda: window.pageLoader.history.go(1), 'Go to previous page'),

			('-','-','-'),
			('Ctrl+F',         self.focusFind, 'Set focus to Search Field.'),
			('Ctrl+O',         self.openDir, 'Open folder'),

			('Ctrl+D',         self.dragnDropOptions, "Drag'n Drop Options"),
			('-','-','-'),
			('Alt+D',          lambda: window.setPage('Admin'    , window.project), 'Go to Admin pages'),
			('Alt+P',          lambda: window.setPage('Project'  , window.project), 'Go to Project pages'),

			('Alt+A',          lambda: window.setPage('Asset'    , window.project), 'Go to Asset page'),
			('Alt+Q',          lambda: window.setPage('Sequence' , window.project), 'Go to Sequence page'),
			('Alt+S',          lambda: window.setPage('Shot'     , window.project), 'Go to Shot page'),
			('Alt+T',          lambda: window.setPage('Task'     , window.project), 'Go to Task page'),
			('Alt+N',          lambda: window.setPage('Note'     , window.project), 'Go to Note page'),
			('Alt+V',          lambda: window.setPage('Version'  , window.project), 'Go to Version page'),
			('Alt+K',          lambda: window.setPage('Take'     , window.project), 'Go to Take page'),
			('Alt+G',          lambda: window.setPage(qshot.constants.GALLERY, window.project), 'Go to Gallery page'),
			('Alt+H',          lambda: window.setPage('Hours', window.project), 'Go to Hours page'),
			('-','-','-'),
			#('F1',             lambda: window.setPage('Help'), 'Show Help'),
			('Ctrl+F1',        self.showHelp, 'Show Help'),
			('Ctrl+R',         window.reloadPage, 'Reload'),
			('-','-','-'),
			('Esc',            self.escPressed, 'Disable custom filters when active - otherwise, deselect all rows'),
			('Alt+Backspace',  lambda: self.hotkeyPressed('Backspace'), 'xxx'),
			('Ctrl+Backspace', lambda: self.hotkeyPressed('Ctrl+Backspace'), 'xxxx'),
			('Ctrl+S',         lambda: self.hotkeyPressed('Ctrl+S'), 'Save Note'),
			('Ctrl+N',         lambda: self.hotkeyPressed('Ctrl+N'), 'Create Note'),
			('Ctrl+K',         lambda: self.hotkeyPressed('Ctrl+K'), 'Close Note'),
			('Ctrl+R',         lambda: self.hotkeyPressed('Ctrl+R'), 'Reply to Note'),
			('Ctrl+G',         lambda: self.hotkeyPressed('Ctrl+G'), 'Context dependent'),
			#('Ctrl+E',        lambda: self.hotkeyPressed('Ctrl+E'), 'Context dependent'),
			#('Ctrl+D',        lambda: self.hotkeyPressed('Ctrl+D'), ''),

			('Ctrl+E',         lambda: self.hotkeyPressed('Ctrl+E'), 'Export Excel'),
			('Ctrl+M',         lambda: self.hotkeyPressed('Ctrl+M'), 'Export Quicktime'),
			('Ctrl+Shift+Q',   lambda: window.showQClock(), 'Show QClock'),

			##('Ctrl++',         lambda: window.setFontSize('+'), 'Increase Font Size'),
			##('Ctrl+-',         lambda: window.setFontSize('-'), 'Decrease Font Size'),
			('-','-','-'),
			('Ctrl+Alt+Shift+B',  lambda: window.setProject('bukkene'), 'Set project to Bukkene Bruse'),
			('Ctrl+Alt+Shift+S',  lambda: window.setProject('sabeltann2'), 'Set Project to Sabeltann 2'),
			('Ctrl+Alt+Shift+P',  lambda: window.setProject('spermageddon'), 'Set Project to Spermageddon'),
			('Ctrl+Alt+Shift+K',  lambda: window.setProject('kardemommeby'), 'Set Project to Kardemommeby'),
			('Ctrl+Alt+Shift+H',  lambda: window.setProject('heltsuper'), 'Set Project to Helt Super'),
			('Ctrl+Alt+Shift+G',  lambda: window.setProject('fullgass'), 'Set Project to Full Gass'),
			('Ctrl+Alt+Shift+J',  lambda: window.setProject('julenissen'), 'Set Project to Julenissens Verk'),
			('Ctrl+Alt+Shift+W',  lambda: window._testOpenWindows(), 'Test something'),

			('-','-','-'),
			('Ctrl+Alt+Backspace',  lambda: window._log.debug('CLEAR_LOGVIEW!'), 'Debug stuff'),
			('Ctrl+Alt+Shift+Q',  lambda: window.setProject('qshot_test_project'), 'Debug stuff'),
			('Ctrl+Alt+Shift+I',  lambda: window.setProject('pipepath'), 'Debug stuff'),
			('Ctrl+Alt+Shift+U',  lambda: window.setProject('big_buck_bunny'), 'Big Buck Bunny'),

			('E',  lambda: self.hotkeyPressed('E'), 'Show export menu on shot page'),
			('F',  lambda: self.hotkeyPressed('F'), 'Show open folder menu, where applicable'),
			('N',  lambda: self.hotkeyPressed('N'), 'Open Nuke menu, where applicable'),
			('U',  lambda: self.hotkeyPressed('U'), 'Open Usd menu, where applicable'),
		]
		if qshot.config.Permissions.show_taskwork_page:
			c._nav.QPROJECT # adding TaskWork page hotkey
			self._hotkeyActions.append(
				('Alt+L', lambda: window.setPage('TaskWork', window.project), 'Go to Time Logs page'),
			)

		# hotkey actions
		for hotkey, callback, x in self._hotkeyActions:
			if hotkey != '-' and callback is not None:
				action = QtGui.QAction(window)
				action.setShortcut(hotkey)
				action.triggered.connect(callback)
				window.addAction(action)

	# we just use functions instead of lambdas in a few places so we can set breakpoint
	def focusFind(self, *x):
		self._log.debug('')
		page = self.window.pageManager.currentPage()
		page.GUI.page_layout.sidebarParent.search_lineedit_UGLY.setFocus()

	def openDir(self, *x):
		self._log.debug('')
		page = self.window.pageManager.currentPage()
		if hasattr(page, 'cmd_open_dir'):
			page.cmd_open_dir()

	def dragnDropOptions(self, *x):
		self._log.debug('')
		import qshot.gui.pages.qgrid_dragdrop as dnd
		dlg = dnd.DragDropOptionsDialog(self.window)
		dlg.show()

	def hotkeyPressed(self, key):
		self._log.debug(key)
		# pass on to current page
		page = self.window.pageManager.currentPage()
		if hasattr(page, '_on_hotkey_pressed'):
			page._on_hotkey_pressed(key)

	def escPressed(self, *x):
		self._log.debug('')
		window = self.window
		if hasattr(QtGui.QApplication.instance(), 'RUNNING_CLICKTEST'):
			window.gui.runClickTest(False)

		elif hasattr(self, 'qlaunch') and window.qlaunch.gui.isVisible():
			window.qlaunch.gui.hide()
		else:
			# First see if focused widget has an Escape key handler
			focused = QtGui.QApplication.focusWidget()
			if hasattr(focused, 'escapePressed'):
				handled = focused.escapePressed()
				if handled:
					return

			for k in ('gallery','note','explorer'):
				imgViewer = window._dialogs['imageViewers'][k]
				if imgViewer and imgViewer.isVisible():
					imgViewer._restoreMainWindow()
			else:
				self.hotkeyPressed('esc')

	def showHelp(self, *x):
		self._log.debug('')
		text = ('<h3>HotKeys:</h3><br><b>Some of these don\'t work</b><br><br><table>')
		for hotkey, x, tip in self._hotkeyActions:
			if hotkey=='-':
				text += '</table><hr color=grey><table>'
			else:
				text += '<tr><td width=100>%s</td><td>%s</td></tr>' % (hotkey, tip)
		text += '</table>'
		from qshot.qt.widgets.dialogs import TextDialog
		textWindow = TextDialog(self.window, 'Help', text, html=True)
		textWindow.resize(500, 700)
		textWindow.exec_()

def show_database_connections(parent):
	import qshot.sql.database_connections as conn
	conn.connectionDialog(parent)

# Removed show_database_queries - last in 03594c112ae91f2e61602fce8e5cb9edb634f414

def test_database_connection(parent):
	# This doesn't work yet:
	##if not qshot.database_config().password:
	##	pw, ok = QtGui.QInputDialog.getText(
	##	    parent,
	##	    'Password, what?',
	##	    'Something went wrong. Please enter the database password'
	##	)
	##	qshot.database_config().set_password(pw)
	from qshot.sql.helpers import _sq_exe
	if qshot.database_config().sqlite:
		return True
	try:
		processes = _sq_exe('SHOW PROCESSLIST', scoped_session=True)
		LOG.debug('Found %i processes' % len(processes))
		return True
	except Exception as err:
		show_database_error(parent, 'connection', err)
		return False

def show_database_error(parent, what, err, message='', which_database='Qshot'):
	if qshot.REST_NO_SQLA:
		return
	LOG.debug('')
	if isinstance(err, (list, tuple)):
		err = err[0]
	try:
		from qshot.lib.qdebug import format_traceback
		trace = format_traceback(err)
		print('\n'.join(trace))
	except:
		trace = []
	import qshot.qt.widgets.dialogs as dialogs

	if what=='commit':
		message = message or (
			'Qshot lost connection to the database. If you were in the middle '
			'of writing something, this has probably not been saved.\n\n'
			'Qshot will now try to reconnect to the database. '
			'If the problem continues, please restart.'
		)
	elif what=='connection':
		if os.name=='posix' or 'dev' in __file__:
			message = (
				"Could not connect to the %s database."
				"<br><br>Make sure you're actually <i>at</i> Qvisten (Qshot cannot be used outside"
				" the Qvisten network yet) and are connected to <b>QvistenWPAE</b> in the WiFi menu."
				"<br><br>If you still can't connect, something may be wrong with your Qshot"
				" installation. If so, please tell <b>pipeline@qvisten.no</b>."
				% which_database
			)

			if trace:
				message += (
					' <br><br>Please send a screengrab of this to pipe:'
					'<br><i>%s</i>' % trace[-1]
				)

			message = message

		else:
			message = (
				'Could not connect to the %s database.'
				'\nPlease wait a little, then try again. \n\n'
				'If the problem continues, please email pipeline@qvisten.no\n'
				'and support@hovedkvarteret.no\n\n'
				% which_database
			)


	if isinstance(message, Exception):
		message = repr(message)

	win = dialogs.MegaDialog(
		parent,
		title = 'Database Error',
		message = message,
		height = 200,
		text = 'Original error message:\n' + '\n'.join(trace),
		showOk = True,
		showCancel = False,
		offerRestart = False
	)
	win.exec_()

@qshot.catch_errors
def get_ram_usage():
	try:
		import psutil
	except:
		return ''
	def bytes_to_mb_gb(bytes):
		mb = bytes / (1024 * 1024)
		gb = bytes / (1024 * 1024 * 1024)
		return mb, gb

	pid = os.getpid()
	py_process = psutil.Process(pid)

	cpu_usage = py_process.cpu_percent()
	memory_info = py_process.memory_info()

	ram_usage_bytes = memory_info.rss
	ram_usage_mb, ram_usage_gb = bytes_to_mb_gb(ram_usage_bytes)

	LOG.debug("CPU usage: {}%".format(cpu_usage))
	if ram_usage_gb > 1:
		return "{:.2f} GB".format(ram_usage_gb)
	else:
		return "{} MB".format(int(ram_usage_mb))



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
	release_log = Path(qshot.PACKAGE_ROOT, 'README.md').read()
	dialog = AboutDialog(parent)
	dialog.plainTextEdit1.setPlainText(message)
	fontSize = 'font: 12pt' if os.name=='posix' else 'font: 10pt'
	dialog.plainTextEdit1.setStyleSheet(fontSize)
	dialog.plainTextEdit2.setPlainText(release_log)
	dialog.plainTextEdit2.setStyleSheet(fontSize)
	dialog.resize(800, 700)
	dialog.plainTextEdit1.setStyleSheet(fontSize)
	dialog.show()


class Message(QtGui.QDialog):
	def __init__(self, parent, title='Message', message=""):
		#assert parent is not None
		super(Message, self).__init__(parent)
		unicorn = qicons.stupid.rails_unicorn
		from qshot.gui.ui.the_unicorn_says_ui import Ui_Form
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


class HelpPage(QtGui.QWidget):
	urls = {
		'Help': ('file:///%s/intro.html' % _qshot_bootstrap.DOCS_DIR).replace('\\', '/'),
		#'ReleaseNotes': _qshot_bootstrap.RELEASE_NOTES
	}

	def __init__(self, parent, what='Help'):
		super(HelpPage, self).__init__(parent)
		LOG.debug(what)
		assert parent is not None
		self.config_page = {'auto_load': True} # hacky schmacky
		self.page_type = what
		self.setObjectName(what+'Page')
		if qshot.EXECUTABLE in ('nuke','houdini'):
			return

		if qshot.qt._PYQT4:
			from PyQt4 import QtWebKit # type: ignore
			self.webview = QtWebKit.QWebView(self)
		elif qshot.qt._ENABLE_WEBVIEW:
			from qtpy.QtWebEngineWidgets import QWebEngineView
			self.webview = QWebEngineView(self)
		else:
			from qshot.qt import QWebViewPlaceHolder
			self.webView = QWebViewPlaceHolder(self)

		layout = QtGui.QVBoxLayout(self)
		layout.addWidget(self.webview)
		url = self.urls['Help']
		self.webview.setUrl(QtCore.QUrl(url))

	def _onShow(self):
		pass


"""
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
"""

class PageHistory(object):
	"""
	Ths History functionality is supposed to let us go back and forth between
	pages, but it's a bit worthless as long as we don't also allow history on
	age filters. We'll keep it as a reminder though - the arrow buttons are
	hidden in the gui, so the use won't have access to the functionality
	except with alt-left, alt-right
	"""
	def __init__(self, loader):
		self.loader = loader
		self.history = []
		self.history_current = 0
		self.window = loader.w

	def add(self, pageType, project):
		if self.history_current != -1:
			self.history = self.history[:self.history_current+1]
			self.history_current = -1
		if not self.history or self.history[-1] != (pageType, project):
			self.history.append((pageType, project))

		tip = []
		for i,h in enumerate(self.history):
			project = h[1]
			if project:
				tip.append('%i: %s/%s' % (i,h[0],project['code']))
			else:
				tip.append('%i: %s/%s' % (i,h[0],'None'))

		self.window.gui.nextButton.setStyleSheet('color:yellow')
		self.window.gui.previousButton.setStyleSheet('color:yellow')
		self.window.gui.nextButton.setToolTip('\n'.join(tip))
		self.window.gui.previousButton.setToolTip('\n'.join(tip))

	def go(self, where):
		#self._log.debug('history_go')
		if (self.history_current, where) == (-1, 1):
			return
		try:
			page, project = self.history[self.history_current + where]
		except IndexError:
			return
		print('%s/%s -- %s/%s' % (self.history_current + where,
		                          len(self.history), project, page))
		self.loader._setPage(page, project, addToHistory=False)
		self.history_current = self.history_current + where


def runTest(what, window):
	from qshot.gui import tests as _qt_tests
	reload(_qt_tests)
	if what=='main':
		_qt_tests.cycleAllPages(window)
	elif what=='edit':
		_qt_tests.editColumnTest(window)

if __name__=='__main__':
	import qshot.core
	app = qshot.core.DemoApplication(id_2018=[qshot.__id2__, 'MenuTest'])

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
