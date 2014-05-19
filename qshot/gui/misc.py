# -*- coding: utf-8-*-
import os, time, sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import icons as qicons
import qshot.icons2 as qicons2
from qshot.lib.qpath import Path
import qshot.sql.helpers as sqh
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.entities.project.find as project_find
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
_LOG = register_logger(_LOGNAME).debug

def audioPrompt(self):
	text, ok = QtGui.QInputDialog.getText(self, 'Audio Offset', 'Enter number of frames:')
	if ok:
		self.config_global['playback']['audio_offset'] = int(text)


def scan_versions(rows):
	project = rows[0]['sourcedata']['project']['code']
	shotnames = [row['sourcedata']['code'] for row in rows]

	pyfile = qshot.rootdir + r"/entities/version/scan_folders_command.py"
	command = '"'+pyfile+'" %s layout,block,anim,render,comp %s' % (project, ','.join(shotnames))
	bat = Path().tempfile(suffix='.bat').write(command)
	print command
	bat.startfile()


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

def historyMenu__showMenu(self, pos):
	for ac in self.actions():
		self.removeAction(ac)
	from qshot.qt.qthelpers import makeAction
	history = self.parent().pages.history
	if len(history)<2:
		return
	history = history[:-1]
	history.reverse()
	for entry in history:
		if entry[1] in ('Project', 'User', 'MyTasks', 'Note', 'Ticket'):
			projectname = ''
		else:
			projectname = entry[0]['name'] + ' - '
		makeAction(self, '%s%s' % (projectname, entry[1]))

	self.exec_(QtGui.QCursor.pos())

class ProjectButtonMenu(QtGui.QMenu):
	project_menu_changed = QtCore.pyqtSignal(dict)
	__debug = register_logger(_LOGNAME+'.ProjectButtonMenu').debug


	_HACK_NAME_OVERRIDES = {
                    'Pelle Politibil 1': u'Pelle Politibil 1: går i vannet',
                    'pelle2': u'Pelle Politibil 2: på Sporet',
                    'solan': u'Solan & Ludvig 1: Jul i Flåklypa',
                    'solan2': u'Solan & Ludvig 2: Herfra til Flåklypa'}

	def __init__(self, parent, owner, button):
		super(ProjectButtonMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.DICT = self.__dict__
		self.button = button
		self.projects = {}

		project_cache = project_find.CachedQueries()
		projects1 = project_cache.active_projects
		projects2 = project_cache.more_projects_hack

		main_projects = []
		more_projects = []
		show_last = []
		for p in projects1:
			if p['code'] in ('knutsen',
			                 'rulletrappen',
			                 'aukrust_maaneferd',
			                 'solan2_animatic3',
			                 'solan2'):
				main_projects.append(p)
			else:
				more_projects.append(p)

		for p in projects2:
			if p['code'] in ('rulletrappen',
			                'solan',
			                'hakkebakke_pilot'):
				show_last.append(p)

		self.addSeparator()

		self.add_project_actions(self, main_projects)
		self.addSeparator()

		submenu_in_production = QtGui.QMenu(self)
		submenu_in_production.setTearOffEnabled(True)
		submenu_in_production.setTitle('In Production')
		self.addMenu(submenu_in_production)
		self.add_project_actions(submenu_in_production, more_projects)

		submenu_old_projects = QtGui.QMenu(self)
		submenu_old_projects.setTearOffEnabled(True)
		submenu_old_projects.setTitle('Old Projects')
		self.addMenu(submenu_old_projects)
		self.add_project_actions(submenu_old_projects,
		                         [p for p in projects2 if p and p['status'] != 'Test'])

		submenu_test_projects = QtGui.QMenu(self)
		submenu_test_projects.setTearOffEnabled(True)
		submenu_test_projects.setTitle('Test Projects')
		self.addMenu(submenu_test_projects)
		self.add_project_actions(submenu_test_projects,
		                         [p for p in projects2 if p and p['status'] == 'Test'])
		self.addSeparator()

		for x in sorted(show_last, key=lambda x: x['code']):
			self.add_project_actions(self, [x])

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9735')


	def add_project_actions(self, parent, projects):
		for prj in projects:
			name = prj['name'] or prj['code']
			name = self._HACK_NAME_OVERRIDES.get(name, name)
			name = name.replace('&', '&&')
			icon = self._get_icon(prj)

			if QtCore.PYSIDE:
				# Dear lord, how can there be a difference between PyQt and PySide on
				# something as basic as the clicked signal?
				callback = lambda p=prj, ic=icon: self._on_project_selected(p, ic)
			else:
				callback = lambda x, p=prj, ic=icon: self._on_project_selected(p, ic)

			ac = qth.makeAction(parent, name, callback, icon)
##			if name in ('knutsen','solan2'):
##				project_subMenu = QtGui.QMenu(self)
##				project_subMenu.setTearOffEnabled(True)
##				project_subMenu.setTitle(name + 'Pages')


			ac._DATA = prj
		#self.addSeparator()
		self.projects.update(dict((e['id'], e) for e in projects))

	def _get_icon(self, prj):
		from qshot.gui.datatypes.project import get_icon
		icon = prj['project_type'] and get_icon('project_type', prj['project_type']) or None
		if prj.get('status')=='Test':
			icon = get_icon('status', 'test')
		return icon

	def _on_project_selected(self, project, icon):
		name = project['name'].replace('&','&&')
		self.button.setText(name+'  ')
		if icon:
			self.button.setIcon(icon.getQIcon())
		self.project_menu_changed.emit(project)

	def set_project(self, project,  blockSignals=True): # code='', id=None, name='',
##		projects_by_code = dict((e['code'], e) for e in self.projects.values())
##		if not name:
##			#if code and code in projects_by_code:
##			id = projects_by_code[code]['id']
##			name = self.projects[id]['name']
		name = project['name']
		name = self._HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

		self.button.setText(name+' ')
		icon = self._get_icon(project)
		if icon:
			self.button.setIcon(icon.getQIcon())


class LoginMenu(QtGui.QMenu):
	signal_user_selected = QtCore.Signal(object)
	user = None

	def __init__(self, parent):
		super(LoginMenu, self).__init__(parent)
		logged_in_user = qshot.LoggedInUser.name.lower()

		import qshot.entities.user.find as user_find
		import qshot.qt.qthelpers as qth
		tm = time.time()

		users = user_find.CachedQueries()

		if CONFIG.debug['print_query_timing']:
			print '    query users 3829:', round(time.time()-tm, 4)

		for usr in users.active:
			ac = qth.makeAction(self, usr['name'],
			                    lambda x, u=usr: self.signal_user_selected.emit(u),
			                    qicons.shotgun.HumanUser,
			                    checkable=False)
			if usr['shortname'] and usr['shortname'].lower()==logged_in_user:
				#ac.setChecked(True)
				self.user = usr
				self.signal_user_selected.emit(usr)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9725')


class ConfigMenu(QtGui.QMenu):
	#changed = QtCore.pyqtSignal(str)
	signal_restore_defaults = QtCore.pyqtSignal()
	signal_save_settings = QtCore.pyqtSignal()
	#changed_beta_settings = QtCore.pyqtSignal(str, bool)
	#export_csv = QtCore.pyqtSignal()
	#set_shotpage_version = QtCore.pyqtSignal(str)
	signal_show_database_queries = QtCore.pyqtSignal()
	#signal_saved_bug_report = QtCore.pyqtSignal()
	show_database_connections = QtCore.pyqtSignal()
	signal_show_task_history = QtCore.pyqtSignal()
	signal_show_editorial_history = QtCore.pyqtSignal()
	show_about_qshot = QtCore.pyqtSignal()

	__debug = register_logger(_LOGNAME+'.ConfigMenu').debug

	def __init__(self, parent, owner, app_id):
		self.__debug('')
		QtGui.QMenu.__init__(self, parent)
		self._app_id = app_id
		self.parent = parent
		self.owner = owner
		self.report_window = None

		self.add_items()


	def qsettings(self):
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)


	def get_settings(self):
		self.__debug('')
		qsettings = QtCore.QSettings(*self._app_id)

		settings = {
			'projectname': qsettings.value('projectname'),
			'page': qsettings.value('page'),
		}
		return settings


	def show_logwindow(self, *x):
		self.__debug('')
		os.startfile(qshot.shitdir + '/external/logview/logview2.pyw')


	def add_items(self):
		self.__debug('')
		MainWindow = self.parent
		settings = self.get_settings()

		def export_rulletrappen(step):
			bat = Path().tempfile(prefix='rulletrappen_export_%s'%step, suffix='.bat')
			bat.write(qshot.rootdir + '/projects/rulletrappen/export_quicktime.py '+step)
			bat.startfile()


##		qth.makeAction(self, 'Export Rulletrappen Anim',
##		           lambda: export_rulletrappen('anim'),
##		           icon=qicons.filetypes.mov)
##		qth.makeAction(self, 'Export Rulletrappen Comp',
##		           lambda: export_rulletrappen('comp'),
##		           icon=qicons.filetypes.mov)
##		self.addSeparator()

		qth.makeAction(self, 'Show Knutsen Asset Status',
		           lambda: show_tasks_status('Asset', 'knutsen'),
		           icon=qicons.view.columnChart)
		qth.makeAction(self, 'Show Rulletrappen Shot Status',
		           lambda: show_tasks_status('Shot', 'rulletrappen'),
		           icon=qicons.view.columnChart)
		qth.makeAction(self, 'Export Solan Shotlist', export_solan_shotlist)

		self.addSeparator()


		def _show_editorial_history(*x):
			import qshot.gui.history as history
			self.editorial_history_window = history.show_history('Editorial', standalone=False)

		def show_msproject_sync(*x):
			pyfile = qshot.rootdir + '/apps/schedule/msproject_sync_gui.py'
			os.startfile(pyfile)

		def _qshot_to_msproject(*x):
			pyfile = qshot.rootdir + '/apps/schedule/export_qshot_csv.py'
			os.startfile(pyfile)

		qth.makeAction(self, 'Show Task History',
		               lambda *x: self.signal_show_task_history.emit())
		qth.makeAction(self, 'Show Editorial History',
		               lambda *x: self.signal_show_editorial_history.emit())

		self.addSeparator()
		apps = QtGui.QMenu(self)

		apps.setTitle('Apps')
		self.addMenu(apps)


		qth.makeAction(apps, 'MovieDrop',
		           lambda: os.startfile(r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qshot\qshot_2_0\qshot\apps\export_movie\gui.pyw"),
		           icon=qicons.icons.monkey128)

		qth.makeAction(apps, 'Import XML',
		           lambda: os.startfile(qshot.rootdir + '/apps/qcut/cutlist_gui.py'),
		           icon=qicons.filetypes.xml)
		apps.addSeparator()

		qth.makeAction(apps, 'Microsoft Project Sync',
		               show_msproject_sync,
		               icon=qicons.apps.msproject)
		qth.makeAction(apps, 'Export qShot to Project csv',
		               _qshot_to_msproject,
		               icon=qicons.apps.msproject)



##		create = QtGui.QMenu(self)
##		create.setTitle('Create')
##		self.addMenu(create)
##
##		qth.makeAction(export, 'Export Data...', icon=qicons.filetypes.csv)


##		for typ in 'Project User Asset Sequence Shot Element Take Task'.split(' '):
##			qth.makeAction(create, 'Create '+typ, enabled=False)
		self.addSeparator()

##		export = QtGui.QMenu(self)
##		export.setTitle('Import/Export Data')
##		self.addMenu(export)
##
##		qth.makeAction(export, 'Export Data...', icon=qicons.filetypes.csv)
##		qth.makeAction(export, 'Import entities from csv...', icon=qicons.filetypes.csv)
##		qth.makeAction(export, 'Import Shots from edl/xml...', icon=qicons.filetypes.csv)
##		self.addSeparator()

		self.add_debug_menu()

		self.addSeparator()

		qth.makeAction(self,
				    'Restore Defaults',
				    lambda x: self._emit_restore_defaults(),
				    qicons.actions.undo_blue_16)

		qth.makeAction(self,
				    'Save Settings',
				    lambda x: self._emit_save_settings(),
				    qicons2.actions.save)

		qth.makeAction(self,
				    'Restart qShot',
				    lambda *x: restart_command(self))

		qth.makeAction(self, 'About QShot',
	                lambda x: self.show_about_qshot.emit(),
	                qicons.film.clapper_blue)
		#qicons.actions.close_circle)


##		qth.makeAction(self,
##				    'Updates',
##				    lambda x: show_updates(self.parent),
##				    qicons.icons.info_12)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9731')

	def _emit_restore_defaults(self):
		self.__debug('')
		self.signal_restore_defaults.emit()

	def _emit_save_settings(self):
		self.__debug('')
		self.signal_save_settings.emit()


	def resize_window(self, width, height):
		self.owner.resize(width, height)

	def add_debug_menu(self):
		submenu = QtGui.QMenu(self)
		submenu.setTitle('Debug')
		#submenu.setIcon()
		self.addAction(submenu.menuAction())

		qth.makeAction(submenu, 'Show Log Window',
	                self.show_logwindow,
	                qshot.shitdir + '/external/logview/atagar.com__section_devLog.png')
		submenu.addSeparator()

		qth.makeAction(submenu, 'Show Database Queries',
		               lambda x: self.signal_show_database_queries.emit(),
		               qicons.icons.database)

		qth.makeAction(submenu, 'Database Connections',
	                lambda x: self.show_database_connections.emit(),
	                qicons.icons.database)
		submenu.addSeparator()

		qth.makeAction(submenu, 'Resize 1280x1024',
	                lambda x: self.resize_window(1280,1024))
		qth.makeAction(submenu, 'Resize 1366x768',
	                lambda x: self.resize_window(1366,768))
		qth.makeAction(submenu, 'Resize 1680x1050',
	                lambda x: self.resize_window(1680,1050))

		qth.makeAction(self,
	                   'Report Bug',
	                   self.report_bug,
	                   qicons.firebug.getQIcon())

	def report_bug(self):
		import qshot.apps.bug_report.bug_report as bug_report
		self.report_window = bug_report.MainWindow(None, self.owner)
		self.report_window.show()
		self.report_window.signal_saved_report.connect(
		    lambda note_id: on_saved_bug_report(self.owner, note_id))

##	import types
##	window = parent_menu.parent.parent()
##	def dump_obj(obj, dump, level=0):
##		for key, value in obj.__dict__.items():
##			if not isinstance(value, types.InstanceType):
##				#print " " * level + "%s -> %s" % (key, value)
##				dump[key] = value
##			else:
##				dump_obj(value, dump, level + 2)
##		return dump
##	dump = dump_obj(window, {})
##	dump_obj(window.config_page)

def show_tasks_status(entity_type, projectname):
	import subprocess
	pyfile = qshot.rootdir + '/apps/task_status.pyw'
	subprocess.Popen('%s %s %s' % (pyfile, entity_type, projectname),shell=True)


def export_solan_shotlist():
	import qshot.projects.solan2.export_breakdown_shotlist as ex
	reload(ex)
	ex.gui(standalone=False)

def on_saved_bug_report(mainwindow, note_id):
	if mainwindow.pages.pages['Ticket']:
		mainwindow.pages.pages['Ticket'].load(force=[note_id]) # and highlight row

def restart_command(menu):
	menu.owner.config_global.save()
	pyfile = qshot.rootdir + "/MAIN.pyw"
	os.startfile(pyfile)
	sys.exit()

def setup_restart_button(pyfile):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.undo_grey_16.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip('Restart')
	button.setStatusTip('Restart')
	def command(*x):
		import os, sys, time
		os.startfile(pyfile)
		sys.exit()
	button.clicked[bool].connect(command)
	return button

def setup_reload_button(pyfile):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.refresh.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip('Restart')
	button.setStatusTip('Restart')
	def command(*x):
		import qshot.lib.refresh
		qshot.lib.refresh.refresh(None)
	button.clicked[bool].connect(command)
	return button


def setup_fullscreen_button(self):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.fullscreen.getQIcon())
	button.setFlat(True)
	button.resize(16, 16)
	button.setToolTip('Show in FullScreen')
	button.setStatusTip('Show in FullScreen')
	self.FULLSCREEN = False
	def command(*x):
		if not self.FULLSCREEN:
			self.showFullScreen()
			button.setToolTip('Show in FullScreen')
			button.setStatusTip('Show in FullScreen')
			button.setIcon(qicons.actions.fullscreen_exit.getQIcon())
			self.FULLSCREEN = True
		else:
			self.showNormal()
			button.setToolTip('Return from FullScreen')
			button.setStatusTip('Return from FullScreen')
			button.setIcon(qicons.actions.fullscreen.getQIcon())
			self.FULLSCREEN = False
	button.clicked[bool].connect(command)
	return button


def show_database_connections(parent):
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


def show_about_qshot(parent):
	message = qshot.get_environment()
	dialog = Message(parent, 'Environment', message)
	dialog.resize(756, 646)
	dialog.gui.plainTextEdit.setStyleSheet('font: 9pt "courier";')
	dialog.show()


def show_stacktrace(parent, err):
	_LOG('show_stacktrace')
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qlib.error_handling import stacktrace
	trace = stacktrace(err)
	print '\n'.join(trace)

	from qshot.qgrid._dependencies.window2 import Dialog

	win = Dialog(parent,
                 title='Python Error',
                 text='\n'.join(trace),
                 buttons=False,
                 width=620, height=400, font='courier',
                 horizontalLayout=False)
	win.layout.insertWidget(0,
            QtGui.QLabel(("An error has ocurred.\n"
                          "Please email the message below to jo@qvisten.no and restart qShot.\n")))
	win.show()


def show_database_error(parent, err):
	_LOG('show_database_error')
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qlib.error_handling import stacktrace
	trace = stacktrace(err)
	print '\n'.join(trace)

	from qshot.qgrid._dependencies.window2 import Dialog

	win = Dialog(parent,
	             title='Database Error',
	             text='\n'.join(trace),
	             buttons=False,
	             width=400, height=200, font='courier',
	             horizontalLayout=False)
	win.layout.insertWidget(0,
		            QtGui.QLabel(("A database error has ocurred. Please wait a few seconds and try again.\n"
		                          "If the problem persists, email the message below to jo@qvisten.no and restart qShot.\n")))
	win.show()


class Message(QtGui.QDialog):
	def __init__(self, parent=None, title='Message', message=""):
		super(Message, self).__init__(parent)
		from qshot.ui.the_unicorn_says_ui import Ui_Form
		self.gui = Ui_Form()
		self.gui.setupUi(self)
		pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\icons\rails_unicorn.png")
		self.gui.unicorn.setPixmap(pix)

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\icons\rails_unicorn.png"))
		self.setWindowIcon(icon)

		self.setWindowTitle(title)
		self.gui.plainTextEdit.setPlainText(message)
		self.gui.okButton.clicked.connect(self.close)
		self.show()

	def resizeEvent(self, event):
		super(Message, self).resizeEvent(event)
		print self.width(), self.height()


def SHOW_HISTORY_FUCK_YEAH(entity_type, entity_id, standalone=False):
	if standalone:
		app = QtGui.QApplication([])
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
	                 'old_value': 70,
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
	    ('old_value', 'str', True),
	    ('new_value', 'str', True),
	    ('projectname', 'str', True),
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

	import qshot.sql.helpers as sqh
	data = sqh.execute("SELECT * FROM eventlog WHERE entity_type='%s' AND entity_id=%s ORDER BY ID desc"
	                   % (entity_type, entity_id))

	grid = Controller(None,
		              lazy = False,
		              name = 'qshot_eventlog',
		              app_id = ['qshot', 'eventlog'],
		              columnConfig = columns,
		              data = data)
	grid.VIEW.resize(900, 400)
	grid.VIEW.show()

	if standalone:
		app.exec_()
##
##
##import qshot.sql.helpers as sqh
##from qshot.qgrid.controller import Controller
##import qshot.lib.helpers
##
##class TaskHistory(QtGui.QMainWindow):
##	def __init__(self, parent=None):
##		super(TaskHistory, self).__init__(parent)
##		self.TASK_ID = None
##
##		widget = QtGui.QWidget(self)
##		lay = QtGui.QVBoxLayout(widget)
##		self.setCentralWidget(widget)
##
##		previous_monday = qshot.lib.helpers.days_in_week(offset=-1)[0]
##
##		self.f_date = QtGui.QDateEdit(self)
##		self.f_date.setMinimumSize(QtCore.QSize(88, 0))
##		self.f_date.setMaximumSize(QtCore.QSize(88, 16777215))
##		self.f_date.setDate(QtCore.QDate(previous_monday))
##		self.f_date.setCalendarPopup(True)
##		self.f_date.dateChanged.connect(lambda *x: self.load())
##
##		self.f_skip_omni = QtGui.QCheckBox('Skip MsProject')
##		self.f_skip_omni.setChecked(False)
##		self.f_skip_omni.clicked.connect(lambda *x: self.load())
##
##		self.f_text = QtGui.QLineEdit()
##		self.b_search = QtGui.QPushButton('Search')
##		self.b_search.clicked.connect(lambda *x: self.load())
##
##		toolbar = QtGui.QHBoxLayout()
##		toolbar.addWidget(QtGui.QLabel(' Show Events after '))
##		toolbar.addWidget(self.f_date)
##		toolbar.addWidget(QtGui.QLabel('  '))
##		toolbar.addWidget(self.f_skip_omni)
##		toolbar.addWidget(QtGui.QLabel('  '))
##		toolbar.addWidget(QtGui.QLabel(' Search Description: '))
##		toolbar.addWidget(self.f_text)
##		toolbar.addWidget(QtGui.QLabel('  '))
##		toolbar.addWidget(self.b_search)
##		lay.addLayout(toolbar)
##
##		lay2 = QtGui.QHBoxLayout()
##		lay2.addWidget(QtGui.QLabel('Sql Query:  '))
##		self.f_sql = QtGui.QLineEdit()
##		self.f_sql.setStyleSheet('color:grey')
##		self.sql_button = QtGui.QPushButton('Execute')
##		self.sql_button.clicked.connect(self.execute_query)
##		lay2.addWidget(self.f_sql)
##		lay2.addWidget(self.sql_button)
##
##		self._add_grid()
##		lay.addWidget(self.grid.gridView)
##		lay.addLayout(lay2)
##
##
##	def _add_grid(self):
##			columns = []
##			column_widths = {'attribute_name': 47,
##				             'created_at': 116,
##				             'time_ago': 75,
##				             'description': 493,
##				             'entity_name': 190,
##				             'entity_type': 67,
##				             'event_type': 71,
##				             'id': 50,
##				             'new_value': 100,
##				             'old_value': 70,
##				             'projectname': 56,
##				             'user': 67}
##
##			for code, typ, hid in [
##				('id', 'int', True),
##				('code', 'str', True),
##				('user', 'str', False),
##				('created_at', 'str', False),
##				('time_ago', 'str', False),
##				('event_type', 'str', True),
##				('entity_type', 'str', True),
##				('entity_name', 'str', False),
##				('attribute_name', 'str', False),
##				('old_value', 'str', True),
##				('new_value', 'str', True),
##				('projectname', 'str', True),
##				('description', 'str', False)
##				]:
##				columns.append({
##					'code': code,
##					'nicename': ' '.join([x.capitalize() for x in code.split('_')]),
##					'name': ' '.join([x.capitalize() for x in code.split('_')]),
##					'datatype': typ,
##					'hidden': hid,
##					'width': column_widths.get(code, 50)
##				})
##
##			self.grid = Controller(None,
##			                  lazy = False,
##			                  name = 'qshot_eventlog',
##			                  app_id = ['qshot', 'eventlog'],
##			                  columnConfig = columns)
##			#data = data)
##
##	def load(self, task_id=None):
##		self.setCursor(Qt.BusyCursor)
##		if task_id:
##			self.TASK_ID = task_id
##		else:
##			task_id = self.TASK_ID
##
##		date = self.f_date.date().toPyDate()
##		text = self.f_text.text().replace('*','%')
##		skip_omni = self.f_skip_omni.isChecked()
##		skip_omni = ['', " AND USER != 'MsProject'"][skip_omni]
##
##		if task_id:
##			task_id = ' AND entity_id=%i' % task_id
##		else:
##			task_id = ''
##
##		if text:
##			text = " AND description LIKE '%"+text+"%'"
##		query = (
##		    "SELECT * FROM eventlog WHERE entity_type = 'Task'"
##		    " AND attribute_name IN ('due_date','start_date', 'duration', 'status','users')"
##		    " AND created_at > '%s'%s%s%s"
##		    " ORDER BY id DESC") % (date, text, skip_omni, task_id)
##
##		#AND USER NOT IN ('jo','joju') %s
##
##		self.f_sql.setText(query)
##		self.execute_query(query)
##
##
##	def execute_query(self, query=''):
##		query = query = query or self.f_sql.text()
##		import qshot.lib.helpers as h
##		data = sqh.execute(query)
##		import datetime as dt
##		for i, d in enumerate(data):
##			d['time_ago'] = h.time_ago(d['created_at'])
##			d['code'] = '%05d %s' % (i, d['created_at'])
##		self.grid.updateView(data)
##		self.setCursor(Qt.ArrowCursor)
##
##		self.setWindowTitle('Showing %i tasks'%len(data))
##
##
##	def keyPressEvent(self, event):
##		keyPress = QtCore.QEvent.KeyPress
##		if event.type() == keyPress and event.key() in (Qt.Key_Enter, Qt.Key_Return):
##			self.load()
##		super(TaskHistory, self).keyPressEvent(event)
##
##
##def show_task_history(standalone=False):
##	if standalone:
##		app = QtGui.QApplication([])
##		app.dark = True
##
##	gui = TaskHistory(None)
##
##	if standalone:
##		import qshot.qt.darkscheme
##		qshot.qt.darkscheme.applyScheme(gui)
##
##	gui.resize(1200, 900)
##	gui.show()
##	QtGui.QApplication.processEvents()
##	gui.load()
##
##	if standalone:
##		app.exec_()
##	else:
##		return gui
##
##
class HelpPage(QtGui.QWidget):
	def __init__(self, parent):
		super(HelpPage, self).__init__(parent)
		self.config_page = {'auto_load': True} # hacky schmacky
		self.page_type = 'Help'

		from qshot.qt import QtWebKit

		#super(WEBTEST,self).__init__(parent)
		#self.widget = self
		#self.setUrl(QtCore.QUrl('http://www.mrdoob.com/#/137/voxels_liquid'))
		layout = QtGui.QVBoxLayout(self)
		#self.widget.setLayout(layout)
		self.webview = QtWebKit.QWebView(self)
		self.webview.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True);
		layout.addWidget(self.webview)
		self.load()

	def load(self, *x, **xx):
		import qshot
		url = qshot.shitdir + '/docs/index.html'
		self.webview.setUrl(QtCore.QUrl('file:///'+url))

##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	help = HelpPage(None)
##	help.show()
##	app.exec_()

##def show_updates(parent=None, shitbanana=False):
##	from qshot.qgrid._dependencies.window2 import Dialog
##	from qshot.lib.qpath import Path
##	import database_config as qsconfig
##	reloax(qsconfig)
##	changelog = Path(qsconfig.scriptdir_current, 'packages/qshot/changelog.txt')
##	text = changelog.read()
##
##	win = Dialog(parent, title='Updates', text=text, buttons=False,
##	             width=630, height=600, font='courier',
##	             horizontalLayout=False)
##
##	if shitbanana:
##		win.layout.insertWidget(0,
##		        QtGui.QLabel('qShot has been updated to %s' % shitbanana))
##	win.show()
##
##def show_pelle_status(parent):
##	import os
##	os.startfile(r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_2\qshot\gui\shot_status.pyw')
##	#Path(Path(__file__).parent, 'shot_status.pyw').startfile()

##class CoolShit(QtGui.QFrame):
##	def __init__(self, parent):
##		super(CoolShit, self).__init__(parent)
##
##		self.setMaximumHeight(20)
##		self.setStyleSheet("background-color: rgb(255, 255, 0); color: rgb(0, 0, 0);")
##		self.setFrameShape(QtGui.QFrame.NoFrame)
##		#self.setFrameShadow(QtGui.QFrame.NoFrame)
##
##		self.horizontalLayout = QtGui.QHBoxLayout(self)
##		self.horizontalLayout.setMargin(0)
##
##		self.label = QtGui.QLabel(self)
##		font = QtGui.QFont()
##		font.setPointSize(10)
##		font.setWeight(75)
##		font.setBold(True)
##		self.label.setFont(font)
##
##		self.horizontalLayout.addWidget(self.label)
##		spacerItem = QtGui.QSpacerItem(50, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
##		self.horizontalLayout.addItem(spacerItem)
##		self.whatsNewButton = QtGui.QPushButton(self)
##		font = QtGui.QFont()
##		font.setPointSize(10)
##		font.setWeight(75)
##		font.setBold(True)
##		self.whatsNewButton.setFont(font)
##		self.whatsNewButton.setStyleSheet("color: rgb(255, 0, 0);")
##		self.whatsNewButton.setFlat(True)
##
##		self.horizontalLayout.addWidget(self.whatsNewButton)
##
##		self.closeButton = QtGui.QPushButton(self)
##		self.closeButton.setMaximumSize(QtCore.QSize(16, 16777215))
##		self.closeButton.setText('')
##		icon = QtGui.QIcon()
##		icon.addPixmap(QtGui.QPixmap(r"C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\gui\resources\icons\gray-close-10.png"))
##		self.closeButton.setIcon(icon)
##		self.closeButton.setFlat(True)
##		self.horizontalLayout.addWidget(self.closeButton)
##
##		import qshot
##		self.label.setText("qShot has been updated to " + qshot.__version_string__)
##		self.whatsNewButton.setText("What\'s New")
##
##		self.closeButton.clicked[bool].connect(lambda x: self.hide())
##		self.whatsNewButton.clicked[bool].connect(lambda x: show_updates())


# doesnt work; gui freeze while running
##class MemoryThread(QtCore.QThread):
##	refresh = QtCore.pyqtSignal(str)
##
##	def run(self):
##		try:
##			from wmi import WMI
##		except:
##			return
##		while 1:
##			try:
##				tm = time.time()
##				w = WMI('.')
##				query =  w.query(("SELECT WorkingSet FROM Win32_PerfRawData_PerfProc_Process "
##				                  "WHERE IDProcess=%d" % os.getpid()))
##				result = int(query[0].WorkingSet) / 1024.0 / 1024.0
##				result = str(round(result, 2))
##				self.refresh.emit(result)
##				prinxt 'wmi:', round(time.time()-tm, 4)
##				time.sleep(1)
##			except Exception as err:
##				prinxt err
##				return


if __name__=='__main__':
	show_task_history(True)