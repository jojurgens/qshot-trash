# -*- coding: utf-8-*-

import os,sys,time
import datetime as dt
_TM = time.time()
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

#os.environ['QSHOT_SQLITE'] = 'True'

# to run in Maya:
'''
import sys, time
import pymel.all as p

tm = time.time()
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')
import qshot.apps.published.published_window as pub
print 'imports',round(time.time()-tm, 3)
"""
reload(pub)
pub.refresh()
"""


app = pub.PublishApp()
app.show()
'''

import database_config as main_config
import _qshot_core

if __name__=='__main__':
	x,y,z, qapp = _qshot_core._init_qt()
	del(x,y,z)
	_splashscreen  = _qshot_core._show_splashscreen('qshot_loader.jpg')

from qshot.qt import QtGui, QtCore, QtWebKit, Qt, set_windows_app_id
import qshot
qshot.NO_SPLASHSCREEN = True
MAYA = 'maya' in sys.executable


from qshot import Path
import qshot.sql.model as m
import qshot.icons2 as qicons
from qshot.config import default_projects
import qshot.gui.main_config as main_config
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.stateful as stateful
import qshot.qt.window
import qshot.qt.qtwidgets as qtw
import qshot.lib.spyder.icon_manager as ima
import qshot.gui.misc
import qshot.entities.publishevent.page.publishevent_page as publishevent_page
import qshot.entities.publishfile.page.publishfile_page as publishfile_page
import qshot.qt.tank.debug as qtdb
import actions
import context
import sidebar
import publish_scratch
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

def refresh():
	reload(publishevent_page)
	reload(publishfile_page)
	reload(actions)
	reload(context)
	#reload(sidebar) super fail
	reload(publish_scratch)

class PublishedWindow(qshot.qt.window.MainWindow):
	_log = loggers.register_logger(_LOGNAME+'.PublishedWindow')
	_closed = QtCore.Signal()

	def __init__(self, parent, APP, project=None):
		super(PublishedWindow, self).__init__(parent)
		self._log.info('')
		set_windows_app_id('PublishedWindow')
		self.config_global = main_config.GuiConfig(self, APP=APP)
		self.APP = APP
		self._app_id_refactor = APP.__id__
		self.context = None

		self.page_type = 'Asset'
		self.currentEntity = None
		if self.APP.engine.database_config['mysql_test_database']:
			self.setWindowTitle('Qshot Loader - TEST DATABASE')
		else:
			self.setWindowTitle('Qshot Loader')

		self.setWindowIcon(qicons.qshot.load4.QIcon)
		#http://icons.iconarchive.com/icons/designbolts/thin-download/512/Download-Button-icon.png

		self.widget = qtw.qWidget(self, 'dentralWidget')
		self.setCentralWidget(self.widget)
		self.resize(900, 550)
		self.build()


	def closeEvent(self, event):
		self._log.debug('')
		if 'maya' in sys.executable:
			self.hide()
			print 'DONT DIE ON ME, ARGENTINA'
			event.ignore()
		else:
			self.APP.shutdown()
			super(PublishedWindow, self).closeEvent(event)

	def __build(): pass


	def build(self):
		self._log.debug('build start')
		layout = qtw.qHBoxLayout(self.widget, 'mainLayout')

		self._buildSidebar() # ads self.projectButton, self.assetList

		self.leftLayout = qtw.qVBoxLayout(None, 'sideBarLayout')
		self.leftLayout.addWidget(self.projectButton)
		self.leftLayout.addWidget(self.assetList)
		self.assetList.setMinimumWidth(150)
		layout.addLayout(self.leftLayout)

		# FileList (main gui area)
		#publishfile_page.standalone(self, None, app_id=self.APP.__id__)
		self.fileList = publishfile_page.Page(self,
		                                      app_id = None,
		                                      project = default_projects['no_project'],
		                                      projectname = default_projects['no_project']['code'],
		                                      #config_page = {'hello': 'publishfile_page.standalone()'},
		                                      config_global = None,
		                                      MEGA = self.APP,
		                                      gridConfig = {'tiss': 'promp'})
		self.fileList.build()

		self.fileList.widget.signal_view_doubleclicked.connect(self.onFileListDoubleClick)
		layout.addWidget(self.fileList.widget)

		self.contextLabel = qtw.EllideLabel('Context:', self, maximumHeight=20)
		self.fileList.GUI.page_layout.mainContentLayout.addWidget(self.contextLabel)

		self.fileList.GRID.CONTROLLER.\
		    signal_afterSelectionChanged_DATA.connect(lambda *x: self._onFileListClicked(*x))

		self.fileList.toolBar.filters_changed.connect(
		    lambda *x: self._onFileListFiltersChanged())

		if 'qshot-dev' in __file__:
			self._buildDebugMenu()

		self.notePanel    = self.fileList.sidePanel.tabs['NotePanelXYZ']
		self._buildToolBar()

		if qshot.STANDALONE and qshot.SCHEME!='light':
			import qshot.qt.darkscheme as dar
			dar.applyScheme(self)
		self._log.debug('build done')


	def _buildToolBar(self):
		def toolbarCommand(what):
			self.APP.execute_command(what, {'entities': self.fileList.selectedEntities(),
			                                'caller': 'toolbar'})
		self._toolBar = ToolBar(self)

		orientation = QtCore.QSettings(*self._app_id_refactor)\
		    .value('mainWindow_toolBar_orientation')
		if orientation==2:
			self.addToolBar(Qt.LeftToolBarArea, self._toolBar)
			self._toolBar._onOrientationChanged(2)
		else:
			self.addToolBar(self._toolBar)
			self._toolBar._onOrientationChanged(1)
		self._toolBar.signal_command.connect(lambda x: toolbarCommand(x))


	def _buildSidebar(self):
		self._log.debug('_buildSidebar start')
		self.projectButton = projectmenu.ProjectMenuButton(self)
		if self.APP.project:
			self.projectButton.setProject(self.APP.project['code'])
			self.projectButton.setText(self.APP.project.get('name', self.APP.project['code']))
		self.projectButton.changed.connect(lambda prj: self.APP.set_project(prj))

		self.assetList = sidebar.AssetTocWidget(self)
		self.assetList.load(self.APP.project.get('code'))
		self.assetList.setMaximumWidth(180)
		self.assetList.itemClicked.connect(lambda *x: self._onAssetListClicked(self.assetList, *x))
		self._log.debug('_buildSidebar done')


	def _buildDebugMenu(self):
		self._debugMenu = DebugMenu(self)
		self._debugMenu.signal_command.connect(
		    lambda *x: self.APP.execute_command(*x))
		self.fileList.toolBar.debugButton.setMenu(self._debugMenu)


	def keyPressEvent(self, event):
		if event.key() == Qt.Key_Escape:
			if self._toolBar.launcher:
				self._toolBar.launcher.hide()
		super(PublishedWindow, self).keyPressEvent(event)


	def __dildo_and_anusis(): pass

	def _onAssetListClicked(self, widget, item, column):
		self._log.debug('')
		if item:
			key = item.data(1,Qt.EditRole)

			if not key:
				self.APP.clear_context()
				self.fileList.clear()
				return

			if QtGui.PYSIDE:
				# Strange bug - tuple is transformed to list
				key = tuple(key)

			self.currentEntity = widget.lazyAssModelHack[key]
			self.APP.set_context(self.currentEntity, self.currentEntity.project)
			self.loadFileList([self.currentEntity])
		else:
			self.fileList.clear()


	def loadFileList(self, entities):
		self._log.debug('')
		page = self.fileList
		self.fileList.load(entities[0], self.context)


	def _onFileListFiltersChanged(self):
		self._log.debug('')
		self.loadFileList([self.currentEntity])


	def onFileListDoubleClick(self, view, index):
		self._log.debug('onFileListDoubleClick')
		item = index.internalPointer()
		data = item.sourceData()
		self.APP.set_context(**data['context_data'])
		filepath = data['code']

		self.APP.execute_command('integrator_open_file')
		self.fileList.reloadGrid()
		self._log.debug('onFileListDoubleClick done')


	def _onFileListClicked(self, view, itemData):
		self._log.debug('')
		publishPage, panel = None, None
		if self.publishPanelVisible():
			panel = self.publishPanel()
			publishPage = panel.content
			panel.clear()

			if not itemData:
				panel.clear()

		if not itemData:
			self.APP.clear_context()
			if panel:
				panel.clear()
			return

		sourceData = itemData[0]['sourcedata']
		self.APP.set_context(**sourceData['context_data'])

		if sourceData['id'] is None \
		   or isinstance(sourceData['id'], basestring):
			# imaginary file that doesnt actually exist yet, and so won't have any PublishEvents
			return
		# quickfix with SqlAlchemy
		# projfile_id = projectfile.sourcedata['id']
		projectfile_db = m.ProjectFile.find_one(m.ProjectFile.id==sourceData['id'])

		# Get ALL the PublishEvents on given file. This is completely stupid,
		# since normally we only want the LATEST event, but fuckit
		publishevents = projectfile_db.publish_events

		# infinite recurse on extract() - fuck it
		publishevents = [x.__dict__.copy() for x in publishevents]
		for x in publishevents:
			x['entity_type'] = 'PublishEvent'


		#-----------------------------------------------------------------------
		""" HACKY CODE ALERT"""
		# `code` column is replaced with a number counting from newest record and down
		# worst hack of the week, to get sorting to work
		shatapp = dict((x['created_at'], x) for x in publishevents)
		dates = sorted(shatapp.keys())
		#dates.reverse()
		files2 = []
		for i, d in enumerate(dates):
			x = shatapp[d]
			x['_CODE'] = x['code']
			x['code'] = i
			files2.append(x)
		files2.reverse()
		#publishevents =
		#-----------------------------------------------------------------------

		if publishPage:
			publishPage.GRID._afterLoad(files2, emit_selection_changed=True,
			                            caller='FileStructure Page.load')


	def _onPublishEventSelected(self, view, rowdata):
		self._log.debug('')


	def _onContextChanged(self):
		self.logEntry('set_context', {'filepath': self.context.filepath,
		                                     'context': self.context})
		print self.context
		self.contextLabel.setText(self.context.info(html=False))
		self.contextLabel.setToolTip(self.context.info(html=True))


	def reloadFileLists(self):
		self._log.debug('')
		self.projectFilesTab.reloadShit()


	def selectedEntities(self):
		return self.projectFilesTab.content


	def settingsWrite(self):
		self._log.debug('')
		if hasattr(self, '_RESTORED_DEFAULTS'):
			return
		qsettings = super(PublishedWindow, self).settingsWrite()
		#qsettings.clear()
		self.config_global.save_widgets(qsettings)
		self.config_global.save_grids(qsettings)
		self.assetList.saveSettings(qsettings)
		qsettings.setValue('mainWindow_toolBar_orientation', self._toolBar.orientation())
		self.APP.saveSettings()


	def restoreDefaults(self):
		qsettings = QtCore.QSettings(*self._app_id_refactor)
		qsettings.clear()
		self._RESTORED_DEFAULTS = True
		self.APP.show_messagebox('info', 'Restored defaults. Restart for changes to take effect')


	def publishPanel(self):
		self.__publishPanel = self.fileList.sidePanel.tabs['PublishEvent']
		return self.__publishPanel


	def publishPanelVisible(self):
		panel = self.publishPanel()
		#if 'LazyWidget' in str(panel):
		#	return False
		yes = panel.isVisible() and panel.width() > 20 and panel.width() > 20
		return yes


	def logEntry(self, operation, data):
		data = data or {}
		data = data.copy()
		data.update({'operation': operation,
		             'filepath': data.get('filepath',''),
		             'time': dt.datetime.now()})
		logTab = self.fileList.sub_tabs.tabs['log']
		if 'LazyWidget' not in str(logTab):
			logTab.load(data)
		else:
			# stupid hack - fill up a list with events, so that they will be
			# displayed if log panel is built
			if not hasattr(self, '_logEntriesHACK'):
				self._logEntriesHACK = []
			self._logEntriesHACK.append(data)


	def _onSubtabBuilt(self, tabWidget, code, label, lazyWidget, widget):
		# @8474874 goddamm laziness: Connect signals later
		if code == 'log' and hasattr(self, '_logEntriesHACK'):
			for entry in self._logEntriesHACK:
				self.fileList.sub_tabs.tabs['log'].load(entry)
			del(self._logEntriesHACK)


	def addWidgetToolTips(self):
		qth.addWidgetToolTips(self)

##SINGLETON_WIDGETS = {}
##def gui(class_, parent=None, run=True, *args, **kwargs):
##	name = str(class_)
##	if 'maya' in sys.executable and name in SINGLETON_WIDGETS:
##		SINGLETON_WIDGETS[name].show()
##		return SINGLETON_WIDGETS[name]
##
##	if 'maya' in sys.executable and parent is None:
##		from qshot.qt import mayaWindow
##		parent = mayaWindow()
##	if run:
##		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
##
##
##	def _trackObjects(window):
##		def getChildren(widgets):
##			if not isinstance(widgets, list):
##				qtdb.monitor_qobject_lifetime(widgets, str(widgets))
##			else:
##				for w in widgets:
##					if isinstance(w, QtGui.QWidget):
##						qtdb.monitor_qobject_lifetime(w, str(w))
##						getChildren(w.children())
##					elif isinstance(w, QtCore.QObject):
##						qtdb.monitor_qobject_lifetime(w, str(w))
##
##		getChildren(window.children())
##
####	@qtdb.dbg_info
####	def launch(class_, *args):
####		window = class_(*args)
####		_trackObjects(window.widget)
####
####		if qshot.STANDALONE:
####			import qshot.qt.darkscheme as dar
####			dar.applyScheme(window.widget)
####
####		# preselect gunn
####		index = window.assetList.model().index(0,0).child(0, 0)
####		window.assetList.setCurrentIndex(index)
####		window._onAssetListClicked(window.assetList, window.assetList.currentItem(), 1)
####
####		window.show()
####		return window
##
##	app = APP(parent)
##	#launch(PublishedWindow, parent, None)
##	if 'maya' in sys.executable:
##		SINGLETON_WIDGETS[name] = window
##		import qshot.configg.colors.dark_stylesheet as sheet
##		window.setStyleSheet(sheet.QHEADER)
##	if run:
##		sys.exit(qapp.exec_())
##	else:
##		return window





class ToolBar(QtGui.QToolBar):
	signal_command = QtCore.Signal(str)
	def __init__(self, parent):
		super(ToolBar, self).__init__(parent)
		#self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
		self.setOrientation(Qt.Vertical)
		#self.setMouseTracking(True)
		#if conf.code=='thumbnail':
		self._addActions()

	def _addActions(self):
		emit = self.signal_command.emit
		maya = 3
		if maya==1:
			maya_open = qicons.qshot.maya1_open
			maya_impr = qicons.qshot.maya1_import
			maya_refr = qicons.qshot.maya1_reference
		if maya==2:
			maya_open = qicons.qshot.maya2_open
			maya_impr = qicons.qshot.maya2_import
			maya_refr = qicons.qshot.maya2_reference
		if maya==3:
			maya_open = qicons.qshot.maya3_open
			maya_impr = qicons.qshot.maya3_import
			maya_refr = qicons.qshot.maya3_reference
		#------------------------------------------------
		actions = self._actions = {}

		actions['integrator_create_thumbnail'] = \
		    qth.makeAction(self, 'New Asset',
		                   self.cmd_create_MOVE_THIS_WHERE_IT_BELONGS,
		                   qicons.actions.new,
		                   shortcut = 'Ctrl+N',
		                   tooltip = 'Create a new Asset in Qshot')

		actions['integrator_create_thumbnail'] = \
		    qth.makeAction(self, 'Thumbnail',
		                   lambda: emit('integrator_create_thumbnail'),
		                   qicons.film.camera_negative,
		                   shortcut = 'Ctrl+T',
		                   tooltip = 'Create a screengrab to use as thumbnail')
		self.addSeparator()

		actions['integrator_create_file'] = \
		    qth.makeAction(self, 'Create',
		                   lambda: emit('integrator_create_file'),
		                   qicons.qshot.maya_create,
		                   shortcut = 'Ctrl+K',
		                   tooltip = 'Create file and add to database')

		actions['open'] = qth.makeAction(self, 'Launch',
		                                 lambda: emit('integrator_launch_file'),
		                                 qicons.qshot.maya_launch_20b,
		                                 shortcut = 'Ctrl+L',
		                                 tooltip = 'Open file in new Maya')

		actions['integrator_open_file'] = \
		    qth.makeAction(self, 'Open',
		                   lambda: emit('integrator_open_file'),
		                   maya_open,
		                   shortcut = 'Ctrl+O',
		                   tooltip = 'Open file')

		actions['integrator_import_file'] = \
		    qth.makeAction(self, 'Import',
		                   lambda: emit('integrator_import_file'),
		                   maya_impr,
		                   shortcut = 'Ctrl+I',
		                   tooltip = 'Import file')

		actions['integrator_reference_file'] = \
		    qth.makeAction(self, 'Reference',
		                   lambda: emit('integrator_reference_file'),
		                   maya_refr,
		                   shortcut = 'Ctrl+R',
		                   tooltip = 'Create reference')
		self.addSeparator()

		actions['open_parent'] = \
		    qth.makeAction(self, 'Folder',
		                   lambda: emit('open_parent'),
		                   ima.icon2('fa.folder-open', scale_factor=0.8),
		                   shortcut = 'Ctrl+1',
		                   tooltip = 'Open parent folder')
		self.addSeparator()

		actions['register'] = \
		    qth.makeAction(self, 'Register',
		                   lambda: emit('register_existing_file'),
		                   qicons.actions.database_add,
		                   shortcut = 'Ctrl+D',
		                   tooltip = 'Add file to database')

		actions['integrator_save_snapshot'] = \
		    qth.makeAction(self, 'Snapshot',
		                   lambda: emit('integrator_save_snapshot'),
		                   qicons.actions.save_grey,
		                   shortcut = 'Ctrl+S',
		                   tooltip = 'Save a snapshot of currently open file')

		actions['integrator_publish'] = \
		    qth.makeAction(self, 'Publish...',
		                   lambda: emit('integrator_publish'),
		                   qicons.qshot.qpublish16,
		                   shortcut = 'Ctrl+U',
		                   tooltip = 'Publish currently open file')

		self._spacer = QtGui.QWidget(self)
		self._spacer.setSizePolicy(QtGui.QSizePolicy.Expanding,QtGui.QSizePolicy.Preferred);
		self.addWidget(self._spacer);

		import qshot.apps.qtray.launcher as launcher
		self.launcher = None
		self._qlaunchButton = launcher.qlaunchButton(self)
		self.addWidget(self._qlaunchButton)

		self.orientationChanged.connect(self._onOrientationChanged)



	def _onOrientationChanged(self, orientation):
		if orientation==1:
			self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
			self.parent().centralWidget().setContentsMargins(0,0,0,0)# ltrb
		else:
			#self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
			self.setToolButtonStyle(Qt.ToolButtonIconOnly)
			self.parent().centralWidget().setContentsMargins(0,10,0,0)# ltbg

	def cmd_create_MOVE_THIS_WHERE_IT_BELONGS(self):
		def after_save(records):
			ids = [r['id'] for r in records]
			self.filelireloadGrid(caller='cmd_create', filters=qshot.NO_VALUE,
			                force_load=ids, select_rows=ids)
		import qshot.gui.create_entities as cr
		gui = cr.show_dialog(self, 'Asset', project=self.parent().APP.project['code'])
		#gui.after_save.connect(after_save)
		self.createEntity = []
		self.createEntity.append(gui)





import qshot.gui.misc
class DebugMenu(qshot.gui.misc.DebugMenu):
	signal_command = QtCore.Signal(str, dict)
	def __init__(self, parent):
		QtGui.QMenu.__init__(self, parent)
		self.DICT = self.__dict__

		qth.makeAction(self, 'Reload Scripts',
		               lambda: self.signal_command.emit('reload_scripts',{}),
		               qicons.actions.refresh,
		               r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png")
		qth.makeAction(self, 'Wing Debug',
		               lambda: self.signal_command.emit('wing_debug',{}),
		               r"C:\qvisten_pipeline\qshot\qshot\apps\qtray\icons\wingIDE.png")

		qth.makeAction(self, 'Show Log Window',
		               lambda: self.signal_command.emit('show_logwindow',{}),
		               qshot.ROOT_EXTERNAL + '/logview/atagar.com__section_devLog.png')
		self.addSeparator()
		qth.makeAction(self, u'ShitMaker ™',
		               lambda: self.signal_command.emit('shitmaker',{}),
		               qicons.icons.heart)
		self.addSeparator()
		qth.makeAction(self, 'Restore Defaults',
		               lambda: self.signal_command.emit('restore_defaults',{}),
		               qicons.actions.undo_grey_16)
		qth.makeAction(self, 'Delete Test Files',
		               lambda: self.signal_command.emit('delete_files',{}),
		               qicons.actions.kill)
		qth.makeAction(self, 'Delete Database Records',
		               lambda: self.signal_command.emit('delete_records',{}),
		               qicons.actions.kill)
		self.addSeparator()
		#qth.makeAction(self, 'Delete Files && Data!', self._deathMurderKill)
		self.addSeparator()
		qth.makeAction(self, 'Show Shell',
		               lambda: self.signal_command.emit('show_shell',{}),
		               qicons.icons.command_prompt_16)
		qth.makeAction(self, 'Add Widget Tooltips',
		               lambda: self.signal_command.emit('add_widget_tooltips',{}),
		               qicons.icons.info_12)

		self.addSeparator()
		qth.makeAction(self, 'Restart',
		               lambda: self.signal_command.emit('restart',{}),
		               qicons.actions.undo_blue_16)
		qth.makeAction(self, 'About Qshot Loader...',
		               lambda: qshot.gui.misc.show_about_qshot(self),
		               qicons.icons.very_happy)


class PublishApp(_qshot_core.Application):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-PublishedWindow3'
	_log = loggers.register_logger(_LOGNAME+'.APP')


	def build_gui(self):
		self.window = PublishedWindow(self._parent_widget, self)
		self._install_commands()
		self.window._closed.connect(self.shutdown)
		self.window.show()

	def _install_commands(self):
		# delay adding commands until we have the gui
		if not self.window:
			return
		self._commands = actions.CommandManager(self.window, self)
		self._commands.something_happened.connect(
		    lambda *x: self._something_happened(*x))


	def set_project(self, project):
		if project is self.project:
			# bug: projectButton.changed is emitted twice
			return
		self.window.logEntry('set_project',
		                     {'context': '%s/%s' % (project['code'],project['id'])})
		super(PublishApp, self).set_project(project)
		self._log.info(str(project))
		#self.set_context(None, project)
		#self.window.logEntry('set_project', {})
		self.window.assetList.load(project['code'])


	def execute_command(self, operation, args=None):
		self.window.logEntry('execute '+operation, args)
		if operation in self._commands._commands\
		   or operation.startswith('register'):
			if not self.context:
				self.show_warning('Nothing selected')
				return
			return super(PublishApp, self).execute_command(operation,
			                                        {'filepath': self.context.filepath,
			                                        'context': self.context})
		if operation in ('integrator_open_file', 'integrator_import_file',
		                 'integrator_reference_file', 'integrator_launch_file',
		                 'integrator_create_file', 'register_existing_file'):
			raise FloatingPointError('sdjskjdksjkdjskjd')

		reload(publish_scratch)
		publish_scratch.APP_execute_command(self, operation, args, _qshot_core.Application)


	def _something_happened(self, operation, data):
		# hackbang because of silly scratch module
		if operation == 'log':
			self.window.logEntry(data.pop('operation'), data)
			return
		self.window.logEntry(operation, data)
		if operation in ('integrator_create_file', 'register_workfile', 'integrator_create_thumbnail'):
			# may get two reloads on integrator_create_file/register_workfile
			self.window.fileList.reloadGrid(highlight=1000)


	def _death_murder_kill(self, files=False, records=False):
		import database_config
		if records and database_config.mysql_hostname not in ('localhost','stasjon70'):
			self.show_messagebox('error', 'Not using test database')
			return
		if files and self.project['code'] != 'qshot_test_project':
			self.show_messagebox('error', 'Only on Qshot Test Project')
			return

		reply = self.show_question(("This will delete EVERYTHING!\n"
		                            "If you fuck up, you can go shoot yourself"),
		                           'Are you serious?', default_yes=False)
		if reply:
			if records:
				import qshot.api
				import qshot.sql.session
				qshot.sql.session.SESSION.close_all()
				for table in ('x_publishevent_projectfile', 'x_projectfile_self', 'x_asset_projectfile',
				              'x_asset_publishevent', 'projectfile','publishevent',):
					print  'TRUNCATE TABLE `qshot4.%s`;' % table
					qshot.api.execute('TRUNCATE TABLE `%s`;' % table, _kdowbfpo2bfol='ejdieje0wjeo')
			if files:
				for f in Path(r'S:\pipeline\test_projects\qshot_test_project\asset').walk():
					try:
						if 'leif' not in f and 'elias' not in f:
							f.remove()
						print f
					except:
						pass

	def restart(self):
		self.window.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(1000, lambda: window.setCursor(Qt.ArrowCursor))
		QtGui.QApplication.processEvents() # ok
		self.window.settingsWrite()
		pyfile = qshot.ROOT_PACKAGE + "/qshot_loader.pyw"
		os.startfile(pyfile)
		sys.exit(0)


def screenGrab(APP, entities):
	reload(actions)
	actions.screenGrab(APP, entities)

if __name__=='__main__':
	app = PublishApp()
	app.show()
##	app2 = PublishApp(engine=app.engine)
##	app2.show()
	if _splashscreen:
		_splashscreen.hide()
		_splashscreen.deleteLater()
	print 'Showed Publish window in %s seconds' % round(time.time()-_TM, 3)
	app.exec_()

	#qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	#sys.exit(QtGui.QApplication.instance().exec_())