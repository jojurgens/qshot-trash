# -*- coding: utf-8-*-
import os, time, sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
from qshot.lib.qpath import Path
import qshot.api.db as db
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.gui.actions as actions

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
_LOG = register_logger(_LOGNAME).debug


def scan_versions(rows, steps='layout,block,anim,sim,render,comp'):
	project = rows[0]['sourcedata']['project']['code']
	shotnames = [row['sourcedata']['code'] for row in rows]
	shotnames = ','.join(shotnames)

	pyfile = qshot.ROOT + r"/entities/version/scan_folders_command_4.py"
	command = qshot.PYTHON + ' "'+pyfile+'" %s %s %s' % (project, steps, shotnames)
	if project in ('solan2','hakkebakke'):
		pyfile2 = qshot.ROOT + r"/programs/dragon/scan_scene_command.py"
		command += '\n%s denoise_shot solan2 %s' % (pyfile2,shotnames)
		command += '\n%s cleanup_shot solan2 %s' % (pyfile2,shotnames)

	bat = Path().tempfile(suffix='.bat').write(command)
	print command
	bat.startfile()
	if os.getenv('USERNAME',os.getenv('USER')) in ('jo','joju'):
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(command)

##	if project == 'solan2':
##		shots = [row.sourcedata for row in rows]
##		#from qshot.api.find import fancyfind
##		shot_ids = [s['id'] for s in shots]
##		#shot_records = fancyfind('Shot', id=shot_ids, joinedload=['takes'])
##		from qshot.sql.model import Shot
##		shot_records = Shot.find(Shot.id.in_(shot_ids), joinedload=['takes'])
##		pyfile = qshot.ROOT + r"/programs/dragon/scan_scene.py"
##		import qshot.programs.dragon.scan_scene as scan
##		command = []
##		for shot in shot_records:
##			for take in shot.takes:
##				print 'SCAN', take
##				scan.scan_denoisedir(take)
##
##			#  solan2 q002.0_s009.0_anim1_t1 denoise d99739b0-690f-11e4-a720-005056c00008
##			#command.append(qshot.PYTHON + ' "'+pyfile+'" %s %s %s' % (project, steps, ','.join(shotnames))



# DEPERACTED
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

		self.omnibar = self._build_omnibar()
		wac=QtGui.QWidgetAction(self)
		wac.setDefaultWidget(self.omnibar)
		self.addAction(wac)

		project_cache = project_find.CachedQueries()
		projects1 = project_cache.active_projects
		projects2 = project_cache.more_projects_hack

		main_projects =  [x for x in projects1 if 'delete' not in x['code']]
		more_projects = []
		show_last = []
##		for p in projects1:
##			if p['code'] in ('knutsen',
##			                 'amnesty_international',
##			                 'kongsberg_ics',
##			                 'odd',
##			                 'hakkebakke',
##			                 'solan2'):
##				main_projects.append(p)
##			else:
##				more_projects.append(p)

##		for p in projects2:
##			if p['code'] in ('rulletrappen',
##			                 'solan',
##			                 'hakkebakke_pilot'):
##				show_last.append(p)

		self.addSeparator()

		self.add_project_actions(self, main_projects)
		self.addSeparator()

		if more_projects:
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
		self.projects.update(dict((e['id'], e) for e in projects))

	def _get_icon(self, prj):
		prj = self.projects.get(prj['id'], prj)
		icon = prj['project_type'] and qicons.getProjectIcon('project_type', prj['project_type']) or None
		if prj.get('status')=='Test':
			icon = qicons.getProjectIcon('status', 'test')
		return icon

	def _on_project_selected(self, project, icon):
		name = project['name'].replace('&','&&')
		self.button.setText(name+'  ')
		if icon:
			self.button.setIcon(icon.getQIcon())
		self.project_menu_changed.emit(project)

	def set_project(self, project,  blockSignals=True):
		name = project['name']
		name = self._HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

		self.button.setText(name+' ')
		icon = self._get_icon(project)
		if icon:
			self.button.setIcon(icon.getQIcon())


	def _build_omnibar(self):
		import qshot.qt.omnibar.omnibar as omnibar
		import qshot.qt.omnibar.loader as loader
		import qshot.qt.omnibar.constants as constants

		class DataLoader(loader.LoaderThread):
			"""Thread to populate the initial file list"""
			def __init__(self, root='', mask=None, func=None, parent=None):
				super(DataLoader, self).__init__(func, parent)
				self._root = root
				self._mask = mask

			def __len__(self):
				"""Returns how much of the long name to trim"""
				return len(self._root)

			def run(self):
				tm = time.time()
				from qshot.sql.helpers import execute
				assets = execute(("SELECT id, code, name, project_type, agency, client, "
			                      "year, technique, status FROM Project"),
				                 scoped_session=True)
				for ass in assets:
					subject = (ass['name'] or ass['code'])
					item = QtGui.QStandardItem(subject)
					content = str(ass['year']) or ''
					item.setData(subject.lower(), constants.FILTER_ROLE)
					item.setData(ass, constants.DATA_ROLE)
					item.setData('{project_type}/{technique} - {year}'.format(**ass),
				                 constants.LONG_NAME_ROLE)
					#item.setData('%i <b>%s</b>: %s' % (ass['id'], content, ass['technique']),
					#             constants.LONG_NAME_ROLE)
					#item.setData(self._func, constants.COMMAND_ROLE)

					self._model.appendRow(item)
				#print 'OmniBar QThread got %i in %s' % (len(assets), time.time()-tm)

		loader = DataLoader()
		omnibar = omnibar.Omnibar(self, loader)
		omnibar._view.setMinimumWidth(250)
		omnibar._view.setMaximumHeight(600)

		def shitSelected(slef, project):
			icon = slef._get_icon(project)
			slef._on_project_selected(project, icon)
			slef.hide()

		omnibar.somethingSelected.connect(lambda x: shitSelected(self, x))
		return omnibar



class ConfigMenu(QtGui.QMenu):
	signal_restore_defaults = QtCore.pyqtSignal()
	signal_save_settings = QtCore.pyqtSignal()
	signal_show_database_queries = QtCore.pyqtSignal()
	show_database_connections = QtCore.pyqtSignal()
	signal_show_task_history = QtCore.pyqtSignal(str)
	signal_show_editorial_history = QtCore.pyqtSignal(str)
	show_about_qshot = QtCore.pyqtSignal()
	_tearOff = False # stylesheet issue
	signal_command = QtCore.Signal(str, object)


	__debug = register_logger(_LOGNAME+'.ConfigMenu').debug

	def __init__(self, parent, app_id):
		self.__debug('')
		QtGui.QMenu.__init__(self, parent)
		self._DICT = self.__dict__
		self._app_id = app_id
		self.report_window = None
		self.setTearOffEnabled(self._tearOff)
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
		import qshot.loggers
		qshot.loggers.LOGGING = True
		os.startfile(qshot.shitdir + '/external/logview/logview2.pyw')

	def show_shell(self, *x):
		self.__debug('')
		import qshot.qt.window
		qshot.qt.window.internalShell(self.parent())

	def show_dicteditor(self):
		if not any(['spyderlib-py26' in p for p in sys.path]):
			sys.path.insert(1, qshot.ROOT_EXTERNAL+'/spyderlib-py26')
		import spyderlib.widgets.dicteditor as dicteditor

		settings = self.parent().config_global._saved_settings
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


	def add_items(self):
		self.__debug('')
		settings = self.get_settings()
		import socket
		if socket.gethostname().lower() in ('stasjon70','knut','virtuell01'):
			qth.makeAction(self, 'Qshot Junior',
				           self.show_junior,
			               checkable=True,)
			self.addSeparator()

		if 'qshot-dev' in __file__:
			qth.makeAction(self, 'Show Shell',
				           self.show_shell,
			               qicons.icons.command_prompt_16)

			qth.makeAction(self, 'Show Log Window',
			               self.show_logwindow,
			               qshot.shitdir + '/external/logview/atagar.com__section_devLog.png')

			qth.makeAction(self, 'Page Test',
				           lambda: runPageTest(self.parent()))
			qth.makeAction(self, 'Switch CSS',
						   lambda: self.switchCSS())
			self.addSeparator()

		def _show_editorial_history(*x):
			import qshot.gui.history as history
			self.editorial_history_window = history.show_history('Editorial', standalone=False)

		def run_script(what):
			pyfile = qshot.ROOT + what
			print 'RUN SCRIPT', pyfile
			os.startfile(pyfile)


		# TaskStatus
		actions._showTaskStatusAction(self, 'action', 'Shot', 'odd')
		#self.addSeparator()

		history = QtGui.QMenu(self)
		history.setTitle('History')
		history.setTearOffEnabled(self._tearOff)
		self.addMenu(history)
		qth.makeAction(history, 'Show Task History (Odd)',
		               lambda *x: self.signal_show_task_history.emit('odd'))
		qth.makeAction(history, 'Show Task History (Hakkebakke)',
		               lambda *x: self.signal_show_task_history.emit('hakkebakke'))
		qth.makeAction(history, 'Show Editorial History (Odd)',
		               lambda *x: self.signal_show_editorial_history.emit('odd'))
		qth.makeAction(history, 'Show Editorial History (Hakkebakke)',
		               lambda *x: self.signal_show_editorial_history.emit('hakkebakke'))

##		self.addSeparator()
##		apps = QtGui.QMenu(self)
##		apps.setTitle('Apps')
##		apps.setTearOffEnabled(self._tearOff)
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
		schedule.setTearOffEnabled(self._tearOff)
		self.addMenu(schedule)

		qth.makeAction(schedule, 'Microsoft Project Sync...',
		               lambda *x: run_script('/apps/schedule/msproject_sync_gui.py'),
		               icon=qicons.apps.msproject)
		schedule.addSeparator()
		qth.makeAction(schedule, 'Export Assets to MsProject Csv',
		               lambda *x: run_script('/apps/schedule/export_qshot_asset_csv.py'),
		               icon=qicons.filetypes.csv)
		qth.makeAction(schedule, 'Export Shots to MsProject Csv',
		               lambda *x: run_script('/apps/schedule/export_qshot_shot_csv.py'),
		               icon=qicons.filetypes.csv)
		schedule.addSeparator()
		qth.makeAction(schedule, 'Set Bid Days',
		               lambda *x: run_script('/apps/schedule/set_bid_days.py'),
		               icon=qicons.view.calendar)
		qth.makeAction(schedule, 'Tripletex Sync',
		               lambda *x: run_script('/apps/schedule/tripletex_hours.py'),
		               icon=qicons.logos.tripletex_16)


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
				    lambda *x: restart_command(self.parent(), False),
		            qicons.actions.duplicate_window_darkbg)

		qth.makeAction(self,
				    'Restart Qshot',
				    lambda *x: restart_command(self.parent(), True),
				    qicons.actions.undo_grey_16)
		self.addSeparator()

		#self.add_theme_menu()
		qth.makeAction(self, 'About QShot',
	                lambda *x: self.show_about_qshot.emit(),
	                qicons.film.clapper_blue)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-9731')

	def _emit_restore_defaults(self):
		self.__debug('')
		self.signal_restore_defaults.emit()

	def _emit_save_settings(self):
		self.__debug('')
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
		submenu = DebugMenu(self)

		qth.makeAction(self, 'Report Bug',
	                   lambda *x: report_bug(self, self.parent()), qicons.icons.bug.getQIcon())

	def mainWindow(self):
		return self.parent()

	def show_junior(self, *x):
		window = self.mainWindow()
		lay = window.gui.button_open_projectdir.parent().layout()
		lay.addWidget(window.gui.toolButton)
		window.gui.toolButton.setStyleSheet('color:white')
		window.gui.toolButton.setIcon(qicons.actions.config.QIcon)

		if not getattr(self, 'JUNIOR_HACK', False):
			window.gui.top_navBar_scrollArea.hide()
			self.JUNIOR_HACK = True
		else:
			window.gui.top_navBar_scrollArea.show()
			self.JUNIOR_HACK = False

		page = window.currentPage()
		#try:
		det = page.detailsTab()
		det2 = page.tab_details
		det2.gui.mainFrame_right.setContentsMargins(9,0,9,9)
		det2.gui.widget_2.setContentsMargins(0,0,0,0)
		det2.gui.scrollAreaWidgetContents_2.setContentsMargins(9,0,9,9)
		det2.gui.f_code.setStyleSheet('color: rgb(250, 250, 250);font-size:14pt;font-weight:bold')
		window.currentPage().page_layout.kakkakak.setContentsMargins(0, 0, 0, 0)
##		except:
##			pass




class DebugMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(DebugMenu, self).__init__(parent)
		submenu = self
		submenu.setTitle('Debug')
		submenu.setTearOffEnabled(True)
		self.DARKERSTYLE = True

		parent.addAction(submenu.menuAction())
		qth.makeAction(submenu, 'Page Test',
		               lambda: runPageTest(parent.parent()))
		qth.makeAction(submenu, 'Switch CSS',
		               lambda: parent.switchCSS())

		qth.makeAction(submenu, 'Click Grid Test (1000)',
		               lambda: runClickTest(parent.parent(), 1000))

		submenu.addSeparator()

		qth.makeAction(submenu, 'Wing Debug', lambda: wingDebug(),
		               r"C:\qvisten_pipeline\qshot-dev\qshot\apps\qtray\icons\wingIDE.png")

		qth.makeAction(submenu, 'Show Shell',
		               parent.show_shell,
		               qshot.shitdir + '/external/cmdprompt.png')

##		qth.makeAction(submenu, 'ObjBrowser',
##		               self.objBrowser,
##		               qshot.shitdir + '/external/cmdprompt.png')

		qth.makeAction(submenu, 'Show Log Window',
	                parent.show_logwindow,
	                qshot.shitdir + '/external/logview/atagar.com__section_devLog.png')

		qth.makeAction(submenu, 'DictEditor',
	                   parent.show_dicteditor,
		               qshot.shitdir + '/external/spyderlib-dictedit.png')

		qth.makeAction(submenu, 'Api Docs...',
	                   lambda *x: os.startfile(r'"C:\qvisten_pipeline\qshot\external\spyderlib-py26\spyderlib\widgets\pydocgui.pyw"'),
	                   qicons.icons.kukmerke)

		shitACtion = qth.makeAction(self, 'Shitbang',
		                            lambda *x: self.showTimingInfo())
		shitACtion.setShortcut('F2')



		submenu.addSeparator()

##		qth.makeAction(submenu, 'Show Database Queries',
##		               lambda x: parent.signal_show_database_queries.emit(),
##		               qicons.icons.database)

		qth.makeAction(submenu, 'Create Database Error',
		               lambda *x: self.createDatabaseError(),
		               qicons.icons.firebug)

		qth.makeAction(submenu, 'Raise Exception',
		               lambda *x: self.raiseException(),
		               qicons.icons.firebug)

		qth.makeAction(submenu, 'Database Connections',
	                lambda x: parent.show_database_connections.emit(),
	                qicons.icons.database)
		submenu.addSeparator()

		qth.makeAction(submenu, 'Add Tooltips',
		               lambda *x: self.addToolTips(),
		               qicons.icons.info_12)
		submenu.addSeparator()


		qth.makeAction(submenu, 'Resize 1280x994',
	                lambda x: parent.resize_window(1280,994))
		qth.makeAction(submenu, 'Resize 1366x738',
	                lambda x: parent.resize_window(1366,738))
		qth.makeAction(submenu, 'Resize 1680x1000',
		               lambda x: parent.resize_window(1680,1000))

		submenu.addSeparator()
		qth.makeAction(submenu, 'Set Gui Colors',
		               self.showPaletteEditor)

	def createDatabaseError(self):
		from qshot.sql.model import Shot
		shot = Shot(code=[1,2,3])
		shot.add_to_session()
		shot.commit()

	def raiseException(self):
		raise OverflowError('Oh my GODD!')

	def addToolTips(self):
		widgets = self.parent().parent().findChildren(QtGui.QWidget)
		for w in widgets:
			widgetName = str(w)[1:].split(' ')[0].replace('PyQt4.QtGui.','')
			objectName = w.objectName()
			if objectName:
				w.setToolTip('%s\n%s' % (objectName, widgetName))
			else:
				w.setToolTip(widgetName)


	def showTimingInfo(self):
		import pprint
		from qshot.qgrid.delegates_filmstrip import TIMING, TIMING_PIXMAPS
		import qshot.loggers as loggers
##		loggers.TIMING
##
##		text = ['TIMING_LOAD']
##		text.extend(loggers.TIMING_LOAD)
##
##		text.append('TIMING_QUERY')
##		text.extend(loggers.TIMING_QUERY)
##
##		text.append('TIMING')
##		text.append(pprint.pformat(loggers.TIMING))
##		for k in sorted(TIMING):
##			if k=='path':
##				continue
##			if isinstance(TIMING[k], float):
##				tm = str(round(TIMING[k], 4)).rjust(8)
##			else:
##				tm = str(TIMING[k]).rjust(8)
##			text.append('%s - %s' % (tm, k))
##
##		text.append('\n')

		pixmaps = []
		for k in sorted(TIMING_PIXMAPS):
			tm = str(round(TIMING_PIXMAPS[k], 4)).rjust(5)
			pixmaps.append('%s - %s' % (tm, k))
##		text = '\n'.join(text)

		dialog = QtGui.QDialog(self)
		lay = QtGui.QHBoxLayout()
		dialog.setLayout(lay)
		textWidgets = []
		for i in range(4):
			text = QtGui.QPlainTextEdit()
			text.setTabStopWidth(4)
			text.setFrameShape(QtGui.QFrame.NoFrame)
			text.setReadOnly(True)
			text.setStyleSheet('font: 9pt "courier";')
			lay.addWidget(text)
			textWidgets.append(text)

		dialog.resize(1800, 900)
		import copy
		timing = copy.deepcopy(loggers.TIMING)
		lines = []
		for category, entries in timing.items():
			if isinstance(entries, dict):
				for k,v in entries.items():
					if isinstance(v, float):
						entries[k] = round(v, 3)
			elif isinstance(entries, list):
				for i, entry in enumerate(entries):
					if isinstance(entry, tuple):
						entry = entries[i] = list(entry)
					if isinstance(entry, list) and isinstance(entry[1], float):
						entry[1] = round(entry[1], 3)

		fuckyou = pprint.pformat(timing)
		fuckyou = fuckyou.replace("',", ":")\
		                .replace("['", "")\
		                .replace("['", "")\
		                .replace("[u'", '')\
		                .replace("['", ' ')\
		                .replace("[':", ':')\
		                .replace("[", ' ')\
		                .replace("{", " ")\
		                .replace("'", " ")\
		                .replace(" :", ": ")\
		                .replace("],", "")\
		                .replace("]", "")\
		                .replace("[", "")\
		                .replace("}", "")
				#.replace("'", "")
##		textWidgets[0].setPlainText(pprint.pformat(fuckyou))
		textWidgets[0].setPlainText(fuckyou)
##		textWidgets[1].setPlainText('\n'.join(sorted(lines)))
		textWidgets[1].setPlainText('\n'.join(loggers.TIMING_LOAD))
		textWidgets[2].setPlainText('\n'.join(loggers.TIMING_QUERY))
		textWidgets[3].setPlainText('\n'.join(pixmaps))

		textWidgets[0].setMinimumWidth(600)
		textWidgets[3].setMaximumWidth(150)

		dialog.show()


	def showPaletteEditor(self, *x):
		import qshot.qt.darkscheme as scheme
		window = self.parent().parent()
		dlg = scheme.EditScheme(window)
		dlg.show()


	def objBrowser(self):
		sys.path.append(r'S:\pipeline\resources\python\pyqt\objbrowser')
		from objbrowser import ObjectBrowser
		import qshot
		data = {'CONFIG_MENU': parent,
	            'WINDOW': parent.owner,
	            'WINDOW_DICT': parent.owner.__dict__,
	            'PAGE': parent.owner.currentPage(),
	            'PAGE_DICT': parent.owner.currentPage().__dict__,
	            'WINDOW_DICT': parent.owner.__dict__,
	            'QSHOT': qshot,
	            'CONFIG': CONFIG}
		self.objBrowser = ObjectBrowser(data)
		self.objBrowser.show()



def wingDebug():
	if not any(['Wing IDE' in p for p in sys.path]):
		if os.path.exists(r'C:\Program Files (x86)\Wing IDE 5.1'):
			sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.1')
		else:
			sys.path.append(r'C:\Program Files (x86)\Wing IDE 5.0')
	import wingdbstub
	Ensure = wingdbstub.Ensure
	Ensure()
	wingdbstub

def report_bug(self, window):
	import database_config
	import qshot.apps.bug_report.bug_report as bug_report
	if database_config.mysql_hostname == 'localhost':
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
	reload(ex)
	ex.gui(standalone=False)

def on_saved_bug_report(mainwindow, note_id):
	if mainwindow.pages.pages['Ticket']:
		mainwindow.pages.pages['Ticket'].load(force=[note_id]) # and highlight row

##def restart_command(window, exit=True):
##	qsettings = window.config_global.save()
##	if not exit:
##		qsettings.setValue('OVERRIDE_offset_window', True)
##	pyfile = qshot.ROOT + "/MAIN.pyw"
##	os.startfile(pyfile)
##	qshot._update_session_info('result','restart')
##	sys.exit(0)

def restart_command(window, exit=True, pyw=True):
	window.setCursor(Qt.BusyCursor)
	QtCore.QTimer.singleShot(1000, lambda: window.setCursor(Qt.ArrowCursor))
	QtGui.QApplication.processEvents()
	try:
		qsettings = window.config_global.save()
		if not exit and not qshot.DEV:
			qsettings.setValue('OVERRIDE_offset_window', True)
		qshot._update_session_info('result','restart')
	except:
		pass
	pyfile = qshot.ROOT + "/MAIN.pyw"
	if not pyw:
		pyfile = qshot.ROOT + "/gui/main.py"
	os.startfile(pyfile)
	if exit:
		sys.exit(0)
restart = restart_command

def setup_new_qshot_button(parent):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.duplicate_window.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip('Start new Qshot')
	button.setStatusTip('Start new Qshot')
	button.clicked.connect(lambda *x: restart_command(parent, False))
	return button



def setup_restart_button(window):
	button = QtGui.QPushButton()
	button.setIcon(qicons.actions.undo_grey_16.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip('Restart')
	button.setStatusTip('Restart')
	button.clicked[bool].connect(lambda *x:\
	                             restart_command(window, True,
	                                             pyw='qshot-dev' not in __file__))
	return button

def setup_reload_button(what='Qshot'):
	button = QtGui.QPushButton()
	button.setToolTip('Reload all scripts that have been changed since %s was started. Please note that this quite often will not work.')
	button.setStatusTip('Reload all scripts that have been changed since %s was started. Please note that this quite often will not work.')

	button.setIcon(qicons.actions.refresh.getQIcon())
	button.setFlat(True)
	button.resize(30, 16)
	button.setToolTip('Reload Python scripts')
	button.setStatusTip('Reload Python scripts')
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

def test_database_connection(parent):
	from qshot.sql.helpers import execute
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
		                      'data, this has probably not been saved.')
		#ok,yes,cancel,restart = False,True,True,True
	if what=='connection':
		message = ('Could not connect to the database. This may be caused by a '
		           'network error, or because the database is being restarted. \n\n'
		           'Please wait a little, then try again. \n\n'
		           'If the problem continues for more than 5 minutes,\nplease alert Jo and Alexander\n\n')
	win = qtwin.MessageDialog(parent,
	                          title = 'Database Error',
	                          message = message,
	                          height = 200,
	                          #message2 = ['','Do you want to restart Qshot'][what=='c
	                          text = 'Original error message:\n' + '\n'.join(trace),
	                          offerRestart = True)
	win.show()
	def onButtonClicked(what):
		if what=='OK':
			restart(parent)
	win.buttonClicked.connect(onButtonClicked)
	if raise_exception:
		raise type(err), err, sys.exc_info()[2]


if __name__=='__main__':
	app = QtGui.QApplication([])
	show_database_error(None, 'connection', 'fuckwith')
	app.exec_()

def show_stacktrace(parent, err,
                    message2='',
                    raise_exception = True):
	_LOG('show_stacktrace')
	if isinstance(err, (list, tuple)):
		err = err[0]
	from qshot.lib.error_handling import stacktrace
	trace = stacktrace(err)
	print '\n'.join(trace)

	import qshot.qt.window as qtwin
	win = qtwin.MessageDialog(parent,
	                          title='Error',
	                          message = str(err),
	                          text='\n'.join(trace),
	                          message2 = message2,
	                          showDetails = False,
	                          showOk=True, showYes=False, showCancel=False)
	win.show()
	if raise_exception:
		raise type(err), err, sys.exc_info()[2]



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
	release_log = Path(qshot.ROOT_PACKAGE+'/version.txt').read().split('=====\n')[1]+'\n\n\n\n\n\n'
	#message += '\n\n' + ('-'*100) + '\nRELEASE LOG:\n' + release_log
	dialog = AboutDialog(parent)
	dialog.plainTextEdit1.setPlainText(message)
	dialog.plainTextEdit1.setStyleSheet('font: 9pt "courier";')
	dialog.plainTextEdit2.setPlainText(release_log)
	dialog.plainTextEdit2.setStyleSheet('font: 9pt "courier";')
	dialog.resize(1000, 646)
	dialog.plainTextEdit1.setStyleSheet('font: 9pt "courier";')
	dialog.show()


class Message(QtGui.QDialog):
	def __init__(self, parent=None, title='Message', message=""):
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


	grid = Controller(histWindow,
		              lazy = False,
		              name = 'qshot_eventlog2',
		              app_id = ['qshot', 'eventlog2'],
		              columnConfig = columns,
		              data = data)
	histWindow.setCentralWidget(grid.VIEW)

	import weakref
	ref = weakref.proxy(histWindow)
	mainWindow.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['task_history'].append(ref)

	histWindow.resize(1200, 400)
	histWindow.setWindowTitle('Task History')
	histWindow.show()

	if standalone:
		app.exec_()


class HelpPage(QtGui.QWidget):
	project = None
	def __init__(self, parent):
		super(HelpPage, self).__init__(parent)
		self.config_page = {'auto_load': True} # hacky schmacky
		self.page_type = 'Help'
		self.setObjectName('HelpPage')

		from qshot.qt import QtWebKit

		layout = QtGui.QVBoxLayout(self)
		self.webview = QtWebKit.QWebView(self)
		self.webview.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True);
		layout.addWidget(self.webview)
		self.load()

	def load(self, *x, **xx):
		import qshot
		url = qshot.shitdir + '/docs/index.html'
		self.webview.setUrl(QtCore.QUrl('file:///'+url))

	def _swallow(self, *args, **kwargs):
		pass
	hotkey_pressed = _swallow



class NoteCountLabel(QtGui.QLabel):

	def setup(self, mainWindow):
		#if noteCountThread:
		self.hide()
		self.mainWindow = mainWindow
		self._noteCount = None,None
		self.noteCountThread = NoteCountThread(self)
		self.noteCountThread.got_count.connect(self.setCount)

	def setCount(self, all_notes=None, new_notes=None):
		import qshot.entities.note.page.note_page_scratch as scratch
		if all_notes:
			ARGS = all_notes[:], new_notes[:]

		if all_notes is None:
			all_notes, new_notes = scratch.get_user_note_count()

		count_all, count_new = len(all_notes), len(new_notes)

		if self._noteCount != (None, None) \
		   and count_new > self._noteCount[1]:
			self.mainWindow.show_info_popup('You have received a new note', 10000)
			currentPage = self.mainWindow.currentPage()
			if currentPage.page_type == 'Note':
				currentPage.load()

		self._noteCount = count_all, count_new
		self = self
		self.hide()

		if count_new:
##			self.setPixmap(qicons.qshot.note_yellow_10.getQPixmap())
			self.setText('%i' % count_new)
			self.setStyleSheet("""border-radius: 5px;
			                      background: red;
			                      border: 1px solid rgb(88,88,88,222);
			                      color: white;
			                      font-weight: bold;
			                      font-size: 11px;
			                      margin-left: 4px;
			                      margin-bottom: 9px;
			                      padding: 2px""")
			self.show()

		elif all_notes:
			count_notes = [n for n in all_notes if n['type'] == 'todo']
			if count_notes:
				self.setText('%i'%len(count_notes))
				self.setStyleSheet("""border-radius: 5px;
			                          background: grey;
				                      border: 1px solid rgb(88,88,88,222);
				                      color: white;
				                      font-size: 10px;
				                      margin-left: 4px;
				                      margin-bottom: 9px;
				                      padding: 2px""")
				self.show()

	def markAsRead(self):
		# Called from, note_toolbar (hacky)
		import qshot.entities.note.page.note_page_scratch as scratch
		all_notes, new_notes = scratch.get_user_note_count(mark_as_read=True)
		self.set_note_count(all_notes, new_notes)



class NoteCountThread(QtCore.QThread):
	got_count = QtCore.pyqtSignal(list, list)
	def __init__(self, parent):
		super(NoteCountThread, self).__init__(parent)
		import qshot.api.config as api_config
		c = api_config.Config()
		self._sleepAmount = c.get('NoteCountThread-sleep', default=10)

	def run(self):
		# Do not execute queries here, just tell the main thread to do stuff?
		while 1:
			import qshot.entities.note.page.note_page_scratch
			all_notes, new_notes = \
			    qshot.entities.note.page.note_page_scratch.get_user_note_count()
			self.got_count.emit(all_notes, new_notes)
			time.sleep(self._sleepAmount)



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
		qth.makeAction(self, 'Restore',              lambda *x: self.signal_setFontSize.emit('restore'))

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
##		reload(misc)
##		misc._BookmarkMenu__addBookmark(self)
##
##	def editBookmarks(self, *x):
##		reload(misc)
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
"""


# things that don;t work with pyobfuscate

def _STEUP_SHACKALACKA(self, typ):
	button = getattr(self.gui, 'pageLink_'+typ, None)
	if button:
		pikk = typ
		callback = lambda x, t=pikk: self.pages.set_page(self.project, t)
		button.clicked[bool].connect(callback)

def runPageTest(window):
	import main_config
	if qshot.QT_VERSION=='PySide':
		from PySide.QtTest import QTest
	else:
		from PyQt4.QtTest import QTest

	def setPage(typ):
		page = window.setPage(typ)
		view = page.GRID.view2()
		view.selectRows(0)
		QtGui.QApplication.processEvents()
		QTest.mouseClick(view, Qt.RightButton)
		#except:
		#	pass
		if page.sub_tabs:
			view = page.GRID.view2()
			for i, tab in enumerate(page.sub_tabs.tabs.values()):
				page.sub_tabs.setCurrentWidget(tab)
				QtGui.QApplication.processEvents()
				time.sleep(0.3)

	def testProject():
		page = window.setPage('Project')
		box = page.sidebar.boxes['status']
		box.listWidget.selectByValue(1, 'Active', emitSignals=True)
		QtGui.QApplication.processEvents()
		setPage('Project')

	testProject()
	setPage('User')
	setPage('Task')
	setPage('Note')


	#page = window.setPage('Asset')
	def testAsset():
		QTest.mouseClick(window.gui.pageLink_Asset, Qt.LeftButton)
		page = window.currentPage()
		page.sidebar.boxes['assetType2'].listWidget.selectByValue(1, 'Char', emitSignals=True)
		setPage('Asset')
		QTest.mouseClick(page.toolBar.createButton, Qt.LeftButton)
		QtGui.QApplication.processEvents()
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
	setPage('Assetfile')
	setPage('Movie')

def runClickTest(window, clicks=100, doubleClick=False):
	window.currentPage()
	view = window.currentPage().GRID.view2()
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
		QtGui.QApplication.processEvents()
		print i, view.selectedIndexes()


