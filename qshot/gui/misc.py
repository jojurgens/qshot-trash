# -*- coding: utf-8-*-
import os, time, sys

import qshot
import qshot.core
from qshot.qt import QtGui, QtCore, Qt, NoCrashThread
import qshot.icons2 as qicons
from qshot.lib.qpath import Path
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.gui.actions as actions

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
_LOG = register_logger(_LOGNAME).debug


def scan_versions(rows, steps='layout,block,anim,sim,render,comp'):
	project = rows[0]['sourcedata']['project']
	shots = []
	for row in rows:
		shots.append({'id': row['sourcedata']['id'],
		              'code': row['sourcedata']['code'],
		              'project': project})

	args = {'project': project,
		    'shots': shots,
	        'seqs': None,
	        'what': 'export_versions_dialog'}
	pickle = Path().tempfile(suffix='.pcl').write(args, pickle=True)
##		# c:\qvisten_pipeline\qshot-dev\qshot\apps\footage\scan_footage_window.pyw
##		commands.append(('{python} {root}/apps/footage/scan_footage_window.pyw '
##			      ' "{args}"').format(python = qshot.PYTHON,
##		                              root = qshot.ROOT,
##		                              args = args)
	command = ('{python} {root}/apps/footage/'
	           'scan_footage_window.pyw "{pickle}"').format(python = qshot.PYTHON,
	                                                        root = qshot.ROOT,
	                                                        pickle = pickle)
	import subprocess
	process = subprocess.Popen(command,
	                           stdin=subprocess.PIPE,
	                           stdout=subprocess.PIPE,
	                           stderr=subprocess.STDOUT,
	                           creationflags=0x08000000)

	if qshot.USERNAME in ('jo','joju'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command)


def history_go(self, where): # self.history_current, self.history = -1,[]
	if (self.history_current, where) == (-1, 1):
		return
##	if self.history_current == where:
##		return

	try:
		project, page = self.history[self.history_current + where]
	except:
		return
	print '%s/%s -- %s/%s' % (self.history_current + where, len(self.history), project, page)
	if project != self.current_page().project:
		self.signal_go_to_project.emit(project, False)

	self.set_page(project, page, add_to_history=False)

	self.history_current = self.history_current + where

def __historyMenu__showMenu(self, pos):
	for ac in self.actions():
		self.removeAction(ac)
	from qshot.qt.qthelpers import makeAction
	history = self.parent().pages.history
	if len(history)<2:
		return
	history = history[:-1]
	history.reverse()
	for entry in history:
		if entry[1] in ('Help', 'Project', 'User', 'MyTasks', 'Note', 'Ticket'):
			projectname = ''
		else:
			projectname = entry[0]['name'] + ' - '
		makeAction(self, '%s%s' % (projectname, entry[1]))

	self.exec_(QtGui.QCursor.pos())


class ConfigMenu(QtGui.QMenu):
	signal_restore_defaults = QtCore.pyqtSignal()
	signal_save_settings = QtCore.pyqtSignal()
	signal_show_database_queries = QtCore.pyqtSignal()
	show_database_connections = QtCore.pyqtSignal()
	show_about_qshot = QtCore.pyqtSignal()
	signal_command = QtCore.Signal(str, object)


	_log = register_logger(_LOGNAME+'.ConfigMenu')

	def __init__(self, parent, APPX):
		self._log.debug('')
		QtGui.QMenu.__init__(self, parent)
		self._DICT = self.__dict__
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ConfigMenu')
		self._app_id = self.appx.__id__

		self.report_window = None
		self.setTearOffEnabled(True)
		self.add_items()


	def qsettings(self):
		self._log.debug('')
		settings = QtCore.QSettings(*self._app_id)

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

	def show_logwindow(self, *x):
		self._log.debug('')
		os.startfile(qshot.ROOT_EXTERNAL+ '/logview/logview3.pyw')


	def add_items(self):
		self._log.debug('')
		settings = self.get_settings()
		"""
		import socket
		if socket.gethostname().lower() in ('stasjon70','knut','virtuell01'):
			qth.makeAction(self, 'Qshot Junior',
				           lambda *x:show_junior(self.mainWindow()),
			               checkable=True,)
			self.addSeparator()

		if 'qshot-dev' in __file__:
			qth.makeAction(self, 'Show Shell',
				           lambda: self.appx.execute_command('show_shell'),
			               qicons.icons.command_prompt_16)

			qth.makeAction(self, 'Show Log Window',
			               lambda: self.appx.execute_command('show_logwindow'),
			               qshot.ROOT_EXTERNAL+ '/logview/atagar.com__section_devLog.png')

			qth.makeAction(self, 'Page Test',
				           lambda: runPageTest(self.parent()))
			qth.makeAction(self, 'Switch CSS',
						   lambda: self.switchCSS())
			self.addSeparator()
		"""

		def show_history(what, projectname):
			pyscript = os.path.normpath(qshot.ROOT + '/apps/history/history.py')
			import subprocess
			subprocess.Popen(' '.join([qshot.PYTHONW, pyscript, what, projectname]))

		def run_script(what):
			pyfile = qshot.ROOT + what
			print 'RUN SCRIPT', pyfile
			os.startfile(pyfile)


		def run_qshot_script(what):
			pyfile = qshot.ROOT + '\\' + what
			print 'RUN SCRIPT', pyfile
			os.startfile(pyfile)

		# TaskStatus
		qth.makeAction(self, 'Schedule/Status',
		               lambda *x: actions.showScheduleWindow(self.mainWindow()),
				       qicons.view.calendar)

		history = QtGui.QMenu(self)
		history.setTitle('History')
		history.setTearOffEnabled(True)
		for prj in ('kutoppen','solan3','sabeltann','pode'): # dbconfig
			qth.makeAction(history, '%s Task History' % prj.capitalize(),
				           lambda x, p=prj: show_history('task', p),
			               icon=qicons.icons.history.QIcon)
			qth.makeAction(history, '%s Editorial History' % prj.capitalize(),
				           lambda x, p=prj: show_history('editorial', p),
			               icon=qicons.icons.history.QIcon)
			if qshot.BETA:
				qth.makeAction(history, '%s EventLog' % prj.capitalize(),
					           lambda x, p=prj: show_history('eventlog', p),
					           icon=qicons.icons.history.QIcon)
			history.addSeparator()


##		self.addSeparator()
##		apps = QtGui.QMenu(self)
##		apps.setTitle('Apps')
##		apps.setTearOffEnabled(True)
##		self.addMenu(apps)

##		qth.makeAction(apps, 'MovieDrop',
##		               lambda: os.startfile(qshot.ROOT + '/apps/export_movie/gui.pyw'),
##		               icon=qicons.icons.monkey128)
##
##		qth.makeAction(apps, 'Import XML',
##		               lambda: os.startfile(qshot.ROOT + '/apps/qcut/cutlist_gui.py'),
##		               icon=qicons.filetypes.xml)
##		apps.addSeparator()

		schedule = QtGui.QMenu(self)
		schedule.setTitle('Scheduling')
		schedule.setTearOffEnabled(True)


		qth.makeAction(schedule, 'Tripletex Sync',
		               lambda *x: run_qshot_script('/apps/schedule/tripletex_import3.py'),
		               icon=qicons.logos.tripletex_16)
		qth.makeAction(schedule, 'Tripletex Jupyter',
		               lambda *x: run_jupyter(),
		               icon=qicons.logos.tripletex_16)

		qth.makeAction(schedule, 'Microsoft Project Sync...',
		               lambda *x: run_script('/apps/schedule/msproject_sync_gui.py'),
		               icon=qicons.apps.msproject,
		               enabled=True)
		schedule.addSeparator()
		qth.makeAction(schedule, 'Export Assets to MsProject Csv',
		               lambda *x: run_script('/apps/schedule/export_qshot_asset_csv.py'),
		               icon=qicons.filetypes.csv,
		               enabled=False)
		qth.makeAction(schedule, 'Export Shots to MsProject Csv',
		               lambda *x: run_script('/apps/schedule/export_qshot_shot_csv.py'),
		               icon=qicons.filetypes.csv,
		               enabled=False)
		schedule.addSeparator()
		qth.makeAction(schedule, 'Set Bid Days',
		               lambda *x: run_script('/apps/schedule/set_bid_days.py'),
		               icon=qicons.view.calendar,
		               enabled=False)


		self.addMenu(schedule)
		self.addMenu(history)
		self.add_debug_menu()
		self.addSeparator()

		fontMenu = FontSizeMenu(self)
		fontMenu.signal_setFontSize.connect(
		    lambda x: self.signal_command.emit('setFontSize', x))
		self.addMenu(fontMenu)

		qth.makeAction(self,
			           'Restore Defaults',
			           lambda *x: self._emit_restore_defaults())

		qth.makeAction(self,
				    'Save Settings',
				    lambda *x: self._emit_save_settings(),
				    qicons.actions.save)

		self.addSeparator()

		if CONFIG.SHOW_DUPE_BUTTON:
			qth.makeAction(self,
				    'Start new Qshot',
				    lambda *x: self.appx.restart(exit=False),
		            qicons.actions.duplicate_window_darkbg)

		qth.makeAction(self,
				    'Restart Qshot',
				    lambda *x: self.appx.restart(exit=True),
				    qicons.actions.undo_grey_16)
		self.addSeparator()

		#self.add_theme_menu()
		qth.makeAction(self, 'About QShot',
	                lambda *x: self.show_about_qshot.emit(),
	                qicons.film.clapper_blue)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9731')

	def _emit_restore_defaults(self):
		self._log.debug('')
		self.signal_restore_defaults.emit()

	def _emit_save_settings(self):
		self._log.debug('')
		self.signal_save_settings.emit()

	def resize_window(self, width, height):
		self.parent().resize(width, height)


	def switchCSS(self):
		if not hasattr(self, 'DARKERSTYLE'):
			self.DARKERSTYLE = True
		import qshot.configg.colors.dark as dark
		css = dark.default_stylesheet(not self.DARKERSTYLE)
		self.DARKERSTYLE = not self.DARKERSTYLE
		QtGui.QApplication.setStyleSheet(QtGui.QApplication.instance(), css)


	def add_debug_menu(self):
		submenu = DebugMenu(self, self.appx)
		submenu.shitACtion.setShortcut('Alt+1')

		qth.makeAction(self, 'Report Bug',
	                   lambda *x: report_bug(self, self.parent()), qicons.icons.bug.getQIcon())
		self.debugMenu = submenu

	def mainWindow(self):
		return self.parent()


def show_junior(window):
	subBarLayout = window.gui.button_open_projectdir.parent().layout()
	pageLayout = window.page().GUI.page_layout
	window.gui.toolButton.setStyleSheet('color:white')
	window.gui.toolButton.setIcon(qicons.actions.config.QIcon)

	if not getattr(window, 'JUNIOR_HACK', False):
		window.gui.top_navBar_scrollArea.hide()
		window.gui.widget.setFixedHeight(30)
		window.JUNIOR_HACK = True
		subBarLayout.addWidget(window.gui.fullScreenButton)
		subBarLayout.addWidget(window.gui.toolButton)

		#pageLayout.mainContentLayout.setContentsMargins(0,0,0,0)
	else:
		window.gui.top_navBar_scrollArea.show()
		window.gui.widget.setFixedHeight(90)
		window.JUNIOR_HACK = False
		#pageLayout.mainContentLayout.setContentsMargins(10,0,0,0)

	page = window.page()
	try:
		det = page.detailsTab()
		det2 = page.tab_details
		det2.gui.mainFrame_right.setContentsMargins(9,0,9,9)
		det2.gui.widget_2.setContentsMargins(0,0,0,0)
		det2.gui.scrollAreaWidgetContents_2.setContentsMargins(9,0,9,9)
		det2.gui.f_code.setStyleSheet('color: rgb(250, 250, 250);font-size:14pt;font-weight:bold')
	except:
		pass



class DebugMenu(QtGui.QMenu):
	def __init__(self, parent, APPX):
		super(DebugMenu, self).__init__(parent)
		self.DICT = self.__dict__
		self.appx = qshot.core.connect_to_app2(self, APPX, 'DebugMenu')
		submenu = self
		submenu.setTitle('Debug')
		submenu.setTearOffEnabled(True)
		self.DARKERSTYLE = True
		self._actions = _DebugMenuActions(self, parent, self.appx)

class _DebugMenuActions(object):
	_log = register_logger(_LOGNAME+'.ConfigMenu')
	def __init__(self, menu, parent, APPX):
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ConfigMenu', False)
		self.menu = menu
		self.parent = parent
		mainWindow = self.mainWindow()


		qth.makeAction(menu, 'Page Test',
		               lambda: runPageTest(mainWindow))
		qth.makeAction(menu, 'Edit Colors...',
		               lambda *x: self.showColorEditor(),
		               qicons.icons.colorwheel)
		menu.addSeparator()

		qth.makeAction(menu, 'Show Log Window',
	                lambda: self.appx.execute_command('show_logwindow'),
	                qshot.ROOT_EXTERNAL+ '/logview/atagar.com__section_devLog.png')

		qth.makeAction(menu, 'Wing Debug',
		               lambda: self.appx.debug.wing_debug(),
		               r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png")

		qth.makeAction(menu, 'Reload Code',
		               lambda: self.appx.debug.reload_scripts(),
		               qicons.actions.refresh)

		menu.addSeparator()

		qth.makeAction(menu, 'Run Database Maintenance',
		               lambda *x: parent.signal_command.emit('run_database_maintenance',
		                                                     {'caller': 'shot toolbar'}),
		               qicons.icons.medicine)

		parent.addAction(menu.menuAction())

		qth.makeAction(menu, 'Switch CSS',
		               lambda: parent.switchCSS())

		menu.addSeparator()

		qth.makeAction(menu, 'Show Shell',
		               lambda: self.appx.execute_command('show_shell'),
		               qshot.ROOT_EXTERNAL+ '/cmdprompt.png')

		qth.makeAction(menu, 'ObjBrowser',
		               self.objBrowser,
		               qshot.ROOT_EXTERNAL + '/external/cmdprompt.png')

		qth.makeAction(menu, 'DictEditor',
	                   self.showDictEditor,
		               qshot.ROOT_EXTERNAL + '/spyderlib-dictedit.png')

		qth.makeAction(menu, 'Api Docs...',
	                   lambda *x: os.startfile(r'"C:\qvisten_pipeline\qshot\external\spyderlib-py26\spyderlib\widgets\pydocgui.pyw"'),
	                   qicons.icons.kukmerke)

		menu.addSeparator()

		menu.shitACtion = qth.makeAction(menu, 'Show Timing Info',
		                            lambda *x: self.showTimingInfo())

		menu.shitACtion = qth.makeAction(menu, 'app.windows()',
		                            lambda *x: self.appx.windows())

		menu.shitACtion = qth.makeAction(menu, 'app.orphans()',
		                            lambda *x: self.appx.orphans())

		menu.addSeparator()

##		qth.makeAction(menu, 'Show Database Queries',
##		               lambda x: parent.signal_show_database_queries.emit(),
##		               qicons.icons.database)

		qth.makeAction(menu, 'Create Database Error',
		               lambda *x: self.createDatabaseError(),
		               qicons.icons.bug)

		qth.makeAction(menu, 'Destroy Session',
		               lambda *x: self.destroySession(),
		               qicons.icons.bug,
		               tooltip = ("Purposely do something that will invalidate the session."
		                          " This is to test Qshot's automatic reconnect functionality."))

		qth.makeAction(menu, 'Raise Exception',
		               lambda *x: self.raiseException(),
		               qicons.icons.bug)

		qth.makeAction(menu, 'Rollbar: Report Exception',
		               lambda *x: self.reportException(),
		               qicons._ROOT/'logos/rollbar.ico')

		qth.makeAction(menu, 'RollBar: Send Message',
		               lambda *x: self.appx.report_message('hello'),
		               qicons._ROOT/'logos/rollbar.ico')

		qth.makeAction(menu, 'Show StackTrace',
		               lambda *x: self.showStackTrace(),
		               qicons.icons.bug)

		qth.makeAction(menu, 'Database Connections...',
	                lambda x: self.parent.show_database_connections.emit(),
	                qicons.icons.database)
		menu.addSeparator()

		qth.makeAction(menu, 'Add Tooltips',
		               lambda *x: self.addWidgetToolTips(),
		               qicons.icons.info_12,
		               tooltip = ("Add tooltips to every widget showing their"
		                          " objectName and parent hierarchy."))

##		qth.makeAction(menu, 'Find Widget bny Address',
##		               lambda *x: menu.findByAddress(),
##		               qicons.icons.info_12)
		menu.addSeparator()

		qth.makeAction(menu, 'Resize 1280x994',
	                lambda x: parent.resize_window(1280,994))
		qth.makeAction(menu, 'Resize 1366x738',
	                lambda x: parent.resize_window(1366,738))
		qth.makeAction(menu, 'Resize 1680x1000',
		               lambda x: parent.resize_window(1680,1000))
		qth.makeAction(menu, 'Resize 1920x1160',
		               lambda x: parent.resize_window(1920, 1160))


		def angelsQuickFix():
			import qshot.sm.gui.shotform_scratch
			menu.x = qshot.sm.gui.shotform_scratch.AngelsQuickFix(self.mainWindow())

		qth.makeAction(menu, "Angel's WidthFix",
	                   lambda x: angelsQuickFix())

		menu.addSeparator()
		qth.makeAction(menu, 'Set Gui Colors',
		               self.showPaletteEditor)

		qth.makeAction(menu, 'Set Task Colors',
		               self.showPaletteEditor)

	def showColorEditor(self):
		import qshot.config2.editors as ed
		self._colorEditor = ed.ColorEditor(self.parent)
		self._colorEditor.show()

	def mainWindow(self):
		return self.parent.parent()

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
			qshot.lib.debug.show_stacktrace(self.menu, err)

	def addWidgetToolTips(self):
		self._log.nag2('nag2')
		self._log.nag('nag')
		self._log.debug('debug')
		self._log.info('info')
		self._log.important('important')
		self._log
		self._log.warn('warn')
		self._log.error('error')
		self._log.critical('critical')
		qth.addWidgetToolTips(self.parent.parent())

##	def findByAddress(self):
##		w = qth.findByAddress(self.parent().parent())
##		if w:
##			print w, w.objectName()


	def showTimingInfo(self):
		import qshot._timing
		qshot._timing.showTimingInfoDialog(self.parent)


	def showPaletteEditor(self, *x):
		import qshot.config2.gui as guiconfig3
		self.colorConfigGui = guiconfig3.showColorConfigGui(self.parent)


	def objBrowser(self):
		sys.path.append(r'C:\qvisten_pipeline\GIGAPY-2017\qt')
		from objbrowser import ObjectBrowser
		import qshot
		window = self.mainWindow()
		data = {'CONFIG_MENU': self.parent,
	            'WINDOW': window,
	            'WINDOW_DICT': window.__dict__,
	            'self.appx': window.appx,
	            'PAGE': window.page(),
	            'PAGE_DICT': window.page().__dict__,
	            'QSHOT': qshot,
	            'CONFIG': CONFIG}
		self.objBrowser = ObjectBrowser(data,
		                                show_special_attributes=False)
		self.objBrowser.show()

	def showDictEditor(self):
		if not any(['spyderlib-py26' in p for p in sys.path]):
			sys.path.append(qshot.ROOT_EXTERNAL+'/spyderlib-py26')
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




def report_bug(self, window):
	import qshot.apps.bug_report.bug_report as bug_report
	if qshot.database_config.hostname == 'localhost':
		Path(qshot.apps.bug_report.bug_report.__file__).startfile()
		return
	self.report_window = bug_report.MainWindow(window, window)
	windowPos = window.pos()
	self.report_window.move(windowPos.x()+(window.width()-300),
	                        windowPos.y() + 100)
	self.report_window.show()
	self.report_window.signal_saved_report.connect(
        lambda note_id: on_saved_bug_report(window, note_id))

def export_solan_shotlist():
	import qshot.projects.solan2.export_breakdown_shotlist as ex
	ex.gui(standalone=False)

def on_saved_bug_report(mainwindow, note_id):
	if mainwindow.pages.pages['Ticket']:
		mainwindow.pages.pages['Ticket'].load(force=[note_id]) # and highlight row




def show_database_connections(parent):
	# FOUND THIS IN A STASH #834937
	# self.appi = qshot._get_app_from_parent(parent)
	# self.appi.engine.errorlogger.report_rollbar_message('go fuck yourself, mama bear')
	if qshot.database_config.sqlite:
		return
	_LOG('show_database_connections')
	from qshot.sql.helpers import execute
	processlist = execute('SHOW PROCESSLIST')
	hosts = {}
	for process in processlist:
		hostname = process['Host'].split('.')[0].split(':')[0]
		hosts.setdefault(hostname, 0)
		hosts[hostname] += 1

	text = '%i database connections\n' % (len(processlist))
	text += '\n'.join(['%s: %i'%(k,v) for k,v in hosts.items()])

	parent.show_message('Database Connections', text)


def show_database_queries(parent):
	import qshot.sql.session as session

	class DatabaseQueries(QtGui.QWidget):
		def __init__(self, parent):
			super(DatabaseQueries, self).__init__(parent)
			layout = QtGui.QVBoxLayout(self)
			self.textEdit = QtGui.QPlainTextEdit(self)
			butt = QtGui.QPushButton(self)
			butt.setText('Clear')
			butt.clicked.connect(self.clear)
			layout.addWidget(self.textEdit)
			layout.addWidget(butt)

			#session.QUERY_CALLBACK = self.query_callback
			session.QUERY_CALLBACK = None

		def query_callback(self, statement_str, statement, parameters, result):
			print statement_str
			currentText = self.textEdit.toPlainText()
			self.textEdit.setPlainText(currentText+'\n\n'+statement_str)

		def closeEvent(self, event):
			super(DatabaseQueries, self).closeEvent(event)
			session.QUERY_CALLBACK = None

		def clear(self):
			self.textEdit.setPlainText('')

	db_widget = DatabaseQueries(None)
	db_widget.show()
	db_widget.raise_()
	parent.DB_QUERIES_WIDGET = db_widget
	return db_widget

def test_database_connection(parent):
	from qshot.api.db import execute
	if qshot.database_config.sqlite:
		return True
	try:
		execute('SHOW PROCESSLIST', scoped_session=True)
		return True
	except Exception as err:
		show_database_error(parent, 'connection', err)
		return False
##		import qshot.qt.window as qtwin
##		win = qtwin.MessageDialog(parent, 'Database Error',
##	        ('Could not connect to the database. This may be caused by a network error, '
##	         'or because the database is being restarted. Please wait a little, then try '
##	         'again. If the problem continues for more than 5 minutes, please alert Jo and Alecxander'),
##		    message2='',
##	        showCancel = False)
##		win.show()
##		win.buttonClicked.connect(lambda *x: sys.exit(0))


def show_database_error(parent, what, err, message='', raise_exception=True):
	_LOG('show_database_error')
	if isinstance(err, (list, tuple)):
		err = err[0]
	try:
		from qshot.lib.error_handling import stacktrace
		trace = stacktrace(err)
		print '\n'.join(trace)
	except:
		trace = []
	import qshot.qt.window as qtwin

	if what=='commit':
		message = message or ('A database error has ocurred, or Qshot lost '
		                      'connection to the database If you were editing '
		                      'data, this has probably not been saved.\n\n'
		                      'Qshot will now try to reconnect to the database. '
		                      'If the problem continues, please restart.')
	elif what=='connection':
		message = ('Could not connect to the database. This may be caused by a '
		           'network error, or because the database is being restarted. \n\n'
		           'Please wait a little, then try again. \n\n'
		           'If the problem continues for more than 5 minutes,;'
		           '\nplease email it@qvisten.no\n\n')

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


def showTextDialog(parent, text, width=600, height=300):
	class AboutDialog(QtGui.QDialog):
		def __init__(self, parent):
			super(AboutDialog, self).__init__(parent)
			self.setWindowTitle("Message")
			self.setWindowIcon(qicons.qvisten.rails_unicorn.getQIcon())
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
			print self.width(), self.height()

	message = qshot.get_environment()['text']
	##release_log = Path(qshot.ROOT_PACKAGE+'/CHANGELOG.txt').read()
	###message += '\n\n' + ('-'*100) + '\nRELEASE LOG:\n' + release_log
	dialog = AboutDialog(parent)
	dialog.plainTextEdit1.setPlainText(text)
	dialog.plainTextEdit1.setStyleSheet('font: 10pt')
	dialog.resize(width, height)
	return dialog

def show_about_qshot(parent):

	class AboutDialog(QtGui.QDialog):
		def __init__(self, parent):
			super(AboutDialog, self).__init__(parent)
			self.setWindowTitle("Message")
			self.setWindowIcon(qicons.qvisten.rails_unicorn.getQIcon())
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
			print self.width(), self.height()

	message = qshot.get_environment()['text']
	release_log = Path(qshot.ROOT_PACKAGE+'/CHANGELOG.md').read()
	#message += '\n\n' + ('-'*100) + '\nRELEASE LOG:\n' + release_log
	dialog = AboutDialog(parent)
	dialog.plainTextEdit1.setPlainText(message)
	dialog.plainTextEdit1.setStyleSheet('font: 10pt')
	dialog.plainTextEdit2.setPlainText(release_log)
	dialog.plainTextEdit2.setStyleSheet('font: 10pt')
	dialog.resize(1000, 646)
	dialog.plainTextEdit1.setStyleSheet('font: 10pt')
	dialog.show()


class Message(QtGui.QDialog):
	def __init__(self, parent, title='Message', message=""):
		assert parent is not None
		super(Message, self).__init__(parent)
		unicorn = qicons.qvisten.rails_unicorn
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
		print self.width(), self.height()


def SHOW_HISTORY_FUCK_YEAH(parent, entity_type, entity_id, standalone=False, column=''):
	import qshot.api.db as db # lazy import
	import qshot.qgrid2.controller as qgrid_controller
	if standalone:
		qapp = QtGui.QApplication([])
	if qshot.QGRID1:
		from qshot.qgrid.controller import Controller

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
	    ('id', 'int', True),
	    ('user', 'str', False),
	    ('created_at', 'str', False),
	    ('event_type', 'str', True),
	    ('entity_type', 'str', True),
	    ('entity_name', 'str', True),
	    ('attribute_name', 'str', False),
	    ('old_value', 'str', False),
	    ('new_value', 'str', False),
	    #('projectname', 'str', True),
	    ('description', 'str', False)
	    ]:
		columns.append({
		    'code': code,
		    'nicename': ' '.join([x.capitalize() for x in code.split('_')]),
		    'name': ' '.join([x.capitalize() for x in code.split('_')]),
		    'datatype': typ,
		    'hidden': hid,
		    'width': column_widths.get(code, 50)
		})

	if column:
		column = " AND attribute_name='%s' " % column
	query = ("SELECT id, user, created_at, event_type, entity_type, entity_name, "
	         "attribute_name, old_value, new_value, description FROM eventlog "
	         "WHERE entity_type='%s' AND entity_id=%s %s "
	         "AND attribute_name NOT IN ('_thumbnail','_metadata') "
	         "ORDER BY ID desc") % (entity_type, entity_id, column)
	data = db.execute(query)

	for d in data:
		for k in ('old_value','new_value'):
			if d[k] == "''":
				d[k] = ''
			elif d[k]:
				if d[k][0] =="'":
					d[k] = d[k][1:]
				if d[k][-1] =="'":
					d[k] = d[k][:-1]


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
	                                   lazy = False,
	                                   objectName2018 = 'qshot_eventlog3',
	                                   #app_id = ['qshot', 'eventlog2'],
	                                   columnConfig = columns,
	                                   data = data)
	histWindow.setCentralWidget(grid.VIEW)

	import weakref
	ref = weakref.proxy(histWindow)
	mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['task_history'].append(ref)

	histWindow.resize(1200, 400)
	histWindow.setWindowTitle('Task History')
	histWindow.show()
	#grid.MODEL.sort(0,0,False) # Randi's weird bug

	if standalone:
		qapp.exec_()


class HelpPage(QtGui.QWidget):
	project = None
	_url = 'https://webix.com/widget/charts/'
	_url = 'https://www.jqwidgets.com/jquery-widgets-demo/demos/jqxchart/'
	_url = qshot.ROOT_PACKAGE + '/docs/index.html'
	_url = 'http://webix.com/skin-builder/06e21231'
	def __init__(self, parent):
		super(HelpPage, self).__init__(parent)
		assert parent is not None
		self.config_page = {'auto_load': True} # hacky schmacky
		self.page_type = 'Help'
		self.setObjectName('HelpPage')

		from qshot.qt import QtWebKit

		layout = QtGui.QVBoxLayout(self)
		self.webview = QtWebKit.QWebView(self)
		if not qshot.QT_VERSION=='PySide2':
			self.webview.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True);
		layout.addWidget(self.webview)
		self.webview.setUrl(QtCore.QUrl(self._url))

##	def _swallow(self, *args, **kwargs):
##		pass
##
##	hotkey_pressed = _swallow




##class HeaderLinkButton(QtGui.QPushButton):
##	def __init__(self, parent):
##		super(HeaderLinkButton, self).__init__(parent)
##		self.clicked.connect(self.onClicked)
##
##	def onClicked(self):
##		self

class FontSizeMenu(QtGui.QMenu):
	signal_setFontSize = QtCore.Signal(str)
	def __init__(self, parent):
		super(FontSizeMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.setTitle('Font Size')
		qth.makeAction(self, 'Increase (Control +)', lambda *x: self.signal_setFontSize.emit('+'))
		qth.makeAction(self, 'Decrease (Control -)', lambda *x: self.signal_setFontSize.emit('-'))
		self.addSeparator()
		qth.makeAction(self,  '9', lambda *x: self.signal_setFontSize.emit( '9'))
		qth.makeAction(self, '10', lambda *x: self.signal_setFontSize.emit('10'))
		qth.makeAction(self, '11', lambda *x: self.signal_setFontSize.emit('11'))
		qth.makeAction(self, '12', lambda *x: self.signal_setFontSize.emit('12'))
		qth.makeAction(self, '13', lambda *x: self.signal_setFontSize.emit('12'))
		qth.makeAction(self, '14', lambda *x: self.signal_setFontSize.emit('14'))
		qth.makeAction(self, '16', lambda *x: self.signal_setFontSize.emit('16'))
		self.addSeparator()
		qth.makeAction(self, 'Restore',              lambda *x: self.signal_setFontSize.emit('-1'))

"""
##class __HistoryMenu(QtGui.QMenu):
####	def __init__(self, parent):
####		super(HistoryMenu, self).__init__(parent)
####		#self.DADDY = daddy
##
##	def showMenu(self, pos):
##		misc.historyMenu__showMenu(self,pos)
##
##class BookmarkMenu(QtGui.QMenu):
##	set_bookmarked_page = QtCore.pyqtSignal(str, str)
##
##	def __init__(self, parent, parent_window):
##		super(BookmarkMenu, self).__init__(parent)
##		self._inited = False
##		self._parent_window = parent_window
##
##	def showEvent(self, x):
##		misc._BookmarkMenu__showEvent(self)
##		super(BookmarkMenu, self).showEvent(x)
##
##	def	setPage(self, project, page):
##		self._parent_window.setPage(page, project)
##
##	def addBookmark(self, *x):
##		misc._BookmarkMenu__addBookmark(self)
##
##	def editBookmarks(self, *x):
##		misc._BookmarkMenu__editBookmarks(self)
##def _BookmarkMenu__showEvent(self):
##
##	if not self._inited:
##		from qshot.qt.qthelpers import makeAction
##		bookmarks = [
##			({'code': 'knutsen', 'name': 'Knutsen', 'id': 408}, 'Shot'),
##			({'code': 'knutsen', 'name': 'Knutsen', 'id': 408}, 'Asset'),
##			({'code': 'solan2', 'name': 'Solan og Ludvig 2', 'id': 409}, 'Shot')]
##
##		for project, page in bookmarks:
##			makeAction(self, '%s - %s' % (project['name'], page),
##			           lambda x, pr=project, pg=page: self.setPage(pr,pg))
##		self.addSeparator()
##		makeAction(self, 'Add bookmark')
##		makeAction(self, 'Edit bokkmarks...')
##		self._inited = True
##
##
##def _BookmarkMenu__addBookmark(self):
##	self
##def _BookmarkMenu__editBookmarks(self):
##	self

##		self.history_menu = HistoryMenu(self._parent)
##		self.previousButton.setContextMenuPolicy(Qt.CustomContextMenu )
##		self.previousButton.customContextMenuRequested.connect(self.history_menu.showMenu)
##		self.previousButton.setIcon(qicons.arrow.thin_left_12.getQIcon())
##		self.nextButton.setIcon(qicons.arrow.thin_right_12.getQIcon())
"""


# things that don;t work with pyobfuscate

def _STEUP_SHACKALACKA(self, typ):
	button = getattr(self.gui, 'pageLink_'+typ, None)
	if button:
		pikk = typ
		callback = lambda x, t=pikk: self.pages.set_page(self.project, t)
		button.clicked[bool].connect(callback)



def run_jupyter():
	import os
	notebook_path = ''
	notebook_paths = [r"C:\qvisten_pipeline\Python27-64-Jupyter\Scripts\jupyter-notebook.exe",
	                  r"C:\Python27\Scripts\jupyter-notebook.exe",
	                  r"C:\Miniconda2\Scripts\jupyter-notebook.exe",
	                  r"C:\Python27x64\Scripts\jupyter-notebook.exe"]
	for p in notebook_paths:
		if os.path.exists(p):
			notebook_path = p
			break

	os.chdir(r'C:\qvisten_pipeline\qshot_testing\qshot-3_64\scripts\ipython')
	print "os.chdir(r'C:\qvisten_pipeline\qshot_testing\qshot-3_64\scripts\ipython')"
	print "os.startfile(r'%s')" % notebook_path
	os.startfile(notebook_path)


def runPageTest(window):
	import main_config
	QTest = qshot.qt._import_qtest()

	def setPage(typ):
		page = window.setPage(typ)
		view = page.GRID.view2()
		view.selectRows(0)
		QtGui.QApplication.processEvents() # ok
		QTest.mouseClick(view, Qt.RightButton)
		#except:
		#	pass
		if page.sub_tabs:
			view = page.GRID.view2()
			#try: # 2.6 new
			# attempt to make SubTab visible by setting QSplitter sizes
			splitter = page.GUI.page_layout.centerSplitter
			hSplitSize = splitter.sizes()
			if hSplitSize[1] < 40:
				splitter.setSizes([hSplitSize[0]/2,hSplitSize[0]/2])
				QtGui.QApplication.processEvents()
##			except:
##				pass
##			try:
			# attempt to make RightTab visible by setting QSplitter sizes
			splitter = page.GUI.page_layout.mainSplitter
			vSplitSize = splitter.sizes()
			QtGui.QApplication.processEvents()
			if vSplitSize[1] < 40:
				splitter.setSizes([vSplitSize[0]/2,vSplitSize[0]/2])
				QtGui.QApplication.processEvents()
##			except:
##				pass

			# todo: Fix load when tab is first shown
			for i, tab in enumerate(page.sub_tabs.tabs.values()):
				page.sub_tabs.setCurrentWidget(tab)
				QtGui.QApplication.processEvents() # ok
				view.clearSelection()
				view.selectRows(0)

	def testProject():
		page = window.setPage('Project')
		#if hasattr(box, 'sidebar'):
		box = page.sidebar.boxes['status']
		box.listWidget.selectByValue(1, 'Active', emitSignals=True)
		QtGui.QApplication.processEvents() # ok
		setPage('Project')

	testProject()
	setPage('User')
	setPage('Task')
	try:
		setPage('Note')
	except Exception as err:
		print 'QTEST NOTE PAGE FAIL'
		print repr(err)

	#page = window.setPage('Asset')
	def testAsset():
		QTest.mouseClick(window.gui.pageLink_Asset, Qt.LeftButton)
		page = window.page()
		page.sidebar.boxes['assetType2'].listWidget.selectByValue(1, 'Char', emitSignals=True)
		setPage('Asset')
		QTest.mouseClick(page.toolBar.createButton, Qt.LeftButton)
		QtGui.QApplication.processEvents() # ok
		page._pageWindows['createEntity'][-1].close()
	#for i, tab in enumerate(page.sub_tabs.tabs):
	#	page.sub_tabs.setCurrentIndex(i)

	window.setProject(CONFIG.default_projects['big_buck_bunny'])
	QTest.mouseClick(window.gui.pageLink_Overview, Qt.LeftButton)
	testAsset()
	setPage('Sequence')
	setPage('Shot')
	#setPage('Take')
	setPage('Version')
	setPage(qshot.constants.GALLERY)
	setPage('Movie')

def runClickTest(window, clicks=100, doubleClick=False):
	window.page()
	view = window.page().GRID.view2()
	w = view.width()
	h = view.height()
	thumbCol = view.columns().get('thumbnail').num
	#view.setColumnWidths({'thumbnail': 20})
	rowHeight = view.gridConfig['delegates']['thumbnailWidth']
	rowHeight = rowHeight or 35
	rows_y = [0]
	for x in range(int(h/rowHeight)):
		rows_y.append(int(rows_y[-1]+rowHeight-5))

	if qshot.QT_VERSION=='PySide':
		from PySide.QtTest import QTest
	else:
		from PyQt4.QtTest import QTest

	y = 0
	for i in range(clicks):
		if doubleClick:
			QTest.mouseDClick(view.viewport(), Qt.RightButton, Qt.NoModifier, QtCore.QPoint(20, rows_y[y]))
		else:
			QTest.mouseClick(view.viewport(), Qt.LeftButton, Qt.NoModifier, QtCore.QPoint(20, rows_y[y]))

		if y==len(rows_y)-1:
			y = 0
		else:
			y += 1
		QtGui.QApplication.processEvents() # ok
		print i, view.selectedIndexes()


