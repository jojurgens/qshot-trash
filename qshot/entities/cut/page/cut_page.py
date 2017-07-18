import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
import qshot
from qshot.qt import QtGui, QtCore, set_windows_app_id
from qshot import Path

import time
TM_TOTAL = time.time()
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme

import qshot.api as api

from qshot.entities.shot.page.shot_page import *
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.cut.page.cut_menu as cut_menu
import qshot.entities.cut.page.cut_toolbar as cut_toolbar
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.separator as sep
import qshot.apps.conform.load_edl as load_edl
import qshot.gui.pages.entity_page_gui as entity_page_gui
import qshot.entities.cut.page.cut_toolbar as cut_toolbar
#from qshot.gui.pages.details_widgets import TagWidget, DictionaryCompleter
TM_IMPORT = round(time.time()-TM_TOTAL, 3)

_LOGNAME = get_logname(__file__)
NOTEWIDGET = False
DEFAULT_STEP = ('date','comp')[qshot.EXECUTABLE=='hiero']


class EntityPage_Gui(entity_page_gui.EntityPage_Gui):

	def _buildSidePanel(self):
		super(EntityPage_Gui, self)._buildSidePanel()

		import qshot.entities.cut.page.cut_widgets as cut_widgets
		self.panels['cutInfo'] = cut_widgets.CutInfo(self.widget, self.config_page)
		rightTabs = self.sidePanel.tabWidget
		rightTabs.insertTab(0, self.panels['cutInfo'],
		                    qicons.qshot.editorial.getQIcon(), 'Cut')
		rightTabs.setTabPosition(QtGui.QTabWidget.North)
		rightTabs.setContentsMargins(0,10,0,0)
		try:
			# HIERO HACK 2015-04-12
			mainWindow = self.config_global.mainwindow_instance
			if hasattr(mainWindow, '_NOTES_DADDY_WIDGET_HACK'):
				layout = mainWindow._NOTES_DADDY_WIDGET_HACK.layout()
				layout.addWidget(self.note_widget)
				#self.note_widget.build()
				self.note_widget.setVisible(True)

				layout = mainWindow._INFO_DADDY_WIDGET_HACK.layout()
				layout.addWidget(self.panels['cutInfo'])
				#self.panels['cutInfo'].build()
				pg.mainSplitter_rightWidget.hide()
		except:
			pass


class Page(shot_page.Page):
	page_type = 'Cut'

	_config_overrides = {
		'classes': {
		    'GridContextMenuX': cut_menu.ViewContextMenu,
		    'GridContextMenuX_module': cut_menu
		    },
		'config': {
		    'viewLayout_box': True,
		    'viewLayout_card': True,
		    'has_toolbar': True,
		    'has_sidebar': True,
		    'has_details': False,
		    'has_subtabs': False,
		    'config overrides hello': __file__,
		    'sidebar_width': 280
		}
	}
	__log = register_logger(_LOGNAME+'.Page')

	def __init__(self, *args, **kwargs):
		self._orig_data = None
		self.currentEdl = ''
		self.projectname = ''
		super(Page, self).__init__(	*args, **kwargs)

	def set_step(self, x):
		pass


	def filterData(self, filters):
		#self.load(filters=None, caller='filterData')

		filtered = filterData(self, **filters)
		if filtered is not False:
			self.GRID._afterLoad(filtered,
			                     caller='filterData',
			                     emit_selection_changed=False)

	def _get_quicktime(self):
		for x in ('.mov','.mp4','m4v','avi'):
			if Path(self.currentEdl.lower().replace('.edl',x)).exists():
				return Path(self.currentEdl.lower().replace('.edl',x))
		return ''


	def load(self, filters=None, caller=''):
		# 3.0 self.currentEdl:
		projectname, edl = self.gui.filterBar.reel_combo.currentEdl()
		if not edl:
			self.clear()
			return
		data = load_edl.load(projectname, edl, load_tasks=True)

		self.GRID._afterLoad(data,
				                  caller='CutPage.load',
				                  emit_selection_changed=False)
		self._orig_data = self.ENTITY_LIST2
		self.GUI.pathWidget.setText(self.currentEdl)

	def reloadGridFromPage(self, *args, **kwargs):
		self.load()

	def get_info(self, length_key=''):
		return super(Page, self).get_info('length_edit')


	def currentStep(self):
		# implement version menu later
		return 'date'

	def _command_delegator(self, what, args):
		if what == 'play_quicktime_sjksjk':# 2.37 CutPage
			mov = self._get_quicktime()
			mov.startfile()
		if what == 'hiero:build_reel':# 2.37 CutPage
			import qshot.programs.hiero.build_reel as build_reel
			from qshot import Path
			Path(self.currentEdl).stem.replace('knutsen_','').replace('Knutsen_','')
			args['cutlist'] = self.ENTITY_LIST2
			build_reel.build_reel(**args)
		else:
			super(Page, self)._command_delegator(what, args)

	def _afterBuild(self):
		#super(EntityPage_Gui, self)._afterBuild()
		# this really belongs to, EntityPage_Gui, but just keep it here to make a few things easier
		gui = self.GUI
		tagWidget = TagEditPanel(self.widget, self.config_page,
		                         'Shot Tags', APPX=self.appx)
		injectWidget_notePanel(self, tagWidget)
		tagWidget.hide()

		gui.filterBar = cut_toolbar.FilterWidget(self.widget, APPX=self.appx)
		gui.filterBar.filters_changed.connect(self.filterData) # emit something
		gui.filterBar.loadEdl.connect(self.load)

		layout = gui.page_layout.grid_mainLayout
		layout.insertWidget(0, sep.Separator(self.widget, active=70))
		layout.insertWidget(0, gui.filterBar)
		layout.setMargin(0)
		layout.setSpacing(5)

		from qshot.qt.widgets.pathWidget3 import PathWidget
		gui.pathWidget = PathWidget(self.widget)
		def selectionChanged(paths):
			qth.setValue(gui.filterBar.reel_combo, 0, True)
			filters = gui.filterBar.getFilters()
			filters['edl'] = paths[0]
			self.filterData(filters)
		gui.pathWidget.selectionChanged.connect(selectionChanged)
		gui.page_layout.grid_mainLayout.insertWidget(1, gui.pathWidget)

		filters = gui.filterBar.getFilters()
		self.filterData(filters)
		if NOTEWIDGET:
			gui.notesdsdsdsdsd.setVisible(NOTEWIDGET)




""" 3.0 filterData
def filterData(self, filters):
	import qshot.entities.cut.page.cut_page as kuk
	edl = filters.pop('edl')
	projectname = filters.pop('projectname')
	if edl != self.currentEdl:
		self.currentEdl = edl
		self.projectname = projectname
		if not edl:
			self.clear()
		else:
			data = load_edl.load(projectname,
								 edl,
								 load_tasks = True,
								 step = 'date')
			self.GRID._afterLoad(data,
									  caller='CutPage.filterData',
									  emit_selection_changed=False)
			self._orig_data = self.ENTITY_LIST2
	if any([x for x in filters.values()]):
		filtered = kuk.filterData(self, **filters)
		if filtered:
			self.GRID._afterLoad(filtered,
								 caller = 'filterData',
								 emit_selection_changed = False)
	self.GUI.pathWidget.setText(self.currentEdl)
	#self.GUI.toolBar.play_quicktime_button.setEnabled(self._get_quicktime() != '')
"""



import fnmatch
def filterData(page, text='', **swallow):
	if not page._orig_data:
		return False
	if not text:
		return page._orig_data
	from qshot.api.shot import shot_searchstring
##	if not any([ok, errors, not_fin, text]):
##		return page._orig_data
	filtered1 = []
	shotname = shot_searchstring(text)
	print shotname
	if text:
		for i, d in enumerate(page._orig_data):
			if all([x.isdigit() for x in text]) and len(text) > 3:
				# cant search for edit_in under 999, but doesnt matter for hakkebakke
				digit = int(text)
##				if i>0:
##					prev_shot = page._orig_data[i-1]
##					this_shot = d
##					next_shot = page._orig_data[i+1]
				if d['edit_in'] <= digit and d['edit_out']>=digit:
					filtered1.append(d)
##			elif ':' in text:
##				if text in d['edit_in_tc']:
##					filtered1.append(d)
			elif '*' in shotname:
				if fnmatch.fnmatch(d['shotname'], shotname):
					filtered1.append(d)
			elif d['shotname'] == shotname:
				filtered1.append(d)

##	if any([ok, errors, not_fin]):
##		data = filtered1 or page._orig_data
##		filtered2 = []
##		for d in data:
##			comp_task = [t for t in d['tasks'] if t['step']=='comp']
##			if not_fin:
##				if comp_task and comp_task[0]['status'] != 'fin':
##					filtered2.append(d)
##			else:
##				filtered2.append(d)
##		return filtered2
	return filtered1


class TagEditPanel(QtGui.QWidget):
	from qshot.gui.tagEditor2 import TagEditor as _TagWidget
	from qshot.gui.tagEditor2 import TagCompleter as _DictionaryCompleter
	def __init__(self, parent, APPX, config_page, label='', fixedHeight=70):
		super(TagEditPanel, self).__init__(parent)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'TagEditPanel')

		lay = QtGui.QVBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
		if fixedHeight:
			self.setFixedHeight(fixedHeight)
		if label:
			self.label = QtGui.QLabel('Shot Tags')
			lay.addWidget(self.label)
##		self.setTitle('Shot Tags')
		# 2.6.3 - broken
		tagWidget = self._TagWidget(self, self.appx)
		lay.addWidget(tagWidget)

		# tags completer
		project_id = 409 # self.DADDY.config_page['project']['id']
		tags = api.cache.Tags.get('Shot', project_id)

		tagWidget.setCompleter(
			self._DictionaryCompleter(tags, self, self.appx, 'Shot'))
		# words, parent, App, entity_type
		tagWidget.minimumCompletionLength = 1
		self.widget = tagWidget

# not in use
def injectWidget_rightSidebar(page, widget, tab=None, insert=None, separator=True):
	rightSideBarLayout = page.sidebar_right_tabwidget.parent().layout()
	if separator:
		rightSideBarLayout.addWidget(sep.Separator(self))
	rightSideBarLayout.addWidget(widget)
	return rightSideBarLayout

def injectWidget_notePanel(page, widget, separator=True):
	if not NOTEWIDGET:
		return
	layout = page.notePanel().layout()
	if separator:
		layout.addWidget(sep.Separator(self))
	layout.addWidget(widget)
	return layout




class CutListWindow(QtGui.QMainWindow):
	# hacks for making GuiConfig work
	project = None
	_unMaximisedSize = None


	def __init__(self, app):
		super(CutListWindow, self).__init__(None)#app_id = qshot.__id__)
		self.appx = qshot.core.connect_to_app2(self, APPX, 'CutListWindow')
		tm = time.time()
		self.config_global = main_config.GuiConfig(self, self.appx)
		self.build()
		self.setWindowTitle('Qshot Conform - %s' % qshot.__detailed_version__)
		self.setWindowIcon(qicons.qshot.cut.QIcon)
		set_windows_app_id('CutListWindow')
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[]}
		self._actions = {}
		self._actions['playSelected'] = QtGui.QAction(self)
		self._actions['playSelected'].setShortcut("Space")
		self._actions['playSelected'].triggered.connect(
		    lambda: self._page.cmd_play(slectedOnly=True))
		self._actions['playAll'] = QtGui.QAction(self)
		self._actions['playAll'].setShortcut("Ctrl+Space")
		self._actions['playAll'].triggered.connect(
		    lambda: self._page.cmd_play(slectedOnly=False))
		self.addAction(self._actions['playSelected'])
		self.addAction(self._actions['playAll'])

	def build(self):
		from qshot._config._default_projects import default_projects

		tm = TM = time.time()
		self._page = Page(None, APPX = self.appx,
		                 projectname='hakkebakke',
		                 project=default_projects['hakkebakke'],
		                 config_global = self.config_global)
		scheme.applyScheme(self._page.widget)
		self._page.build()
		self.setCentralWidget(self._page.widget)

		self._setupHotkeys()
		notePanel = self._page.notePanel()
		if notePanel:
			notePanel.setDisabled(True)


	def show(self):
		try:
			self.restoreGeometry(self.config_global.main_window['geometry'])
			self.restoreState(self.config_global.main_window['state'], 1)
		except:
			print 'Restoring window geometry failed'
		#self._page.sidebar_right_tabwidget.parent().setMaximumWidth(300)
		super(CutListWindow, self).show()
		#self._page.sidePane.parent().setMaximumWidth(2300)
		#self._page.sidebar_right_tabwidget.setMaximumWidth(1300)

		# 3.0
		try:
			notePanel = self._page.notePanel()
			if notePanel:
				tabWidget = notePanel.parent().parent()
				widget    = notePanel.parent().parent().parent().parent()
				splitter  = notePanel.parent().parent().parent().parent().parent()
		except:
			print '3.0 fail notePanel'
		super(CutListWindow, self).show()
		self.restoreSettings()


	def _sidePanel(self):
		tabWidget = self._page.notePanel()
		if tabWidget:
			tabWidget = tabWidget.parent().parent().parent().parent()
			splitter  = tabWidget.parent().parent()
			return tabWidget, splitter
		return None, None

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		self._page.GUI.filterBar.reel_combo.saveSettings()
		qsettings.setValue('window_geo', self.saveGeometry())
		qsettings.setValue('window_state', self.saveState())
		tabWidget, splitter = self._sidePanel()
		if tabWidget:
			qsettings.setValue('splitter_geo', splitter.saveGeometry())
			qsettings.setValue('splitter_state', splitter.saveState())
			qsettings.setValue('tabWidget_geo', tabWidget.saveGeometry())
			#qsettings.setValue('tabWidget_state', tabWidget.saveState())
			qsettings.setValue('splitterSizes', splitter.sizes())
			#super(CutListWindow, self).closeEvent(event)
		sys.exit(0)

	@qshot.swallow
	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self.appx.__id__)
		if qsettings.value('window_geo'):
			tabWidget, splitter = self._sidePanel()
			if tabWidget:
				splitter.restoreGeometry(qsettings.value('splitter_geo'))
				splitter.restoreState(qsettings.value('splitter_state'))
				tabWidget.restoreGeometry(qsettings.value('tabWidget_geo'))
			#tabWidget.restoreState(qsettings.value('tabWidget_state'))
			self.restoreGeometry(qsettings.value('window_geo'))
			self.restoreState(qsettings.value('window_state'), 1)
			#splitter.setSizes(qsettings.value('splitterSizes'))
			self.FUCKING_SPLITTER_SIZE = qsettings.value('splitterSizes')


	def _setupHotkeys(self):
		# we just use functions instead of lambdas a few places so we can set breakpoint
		def seqPromp(*x):
			page = self.page()
			page.set_focus_searchfield()

		def open_dir(*x):
			page = self.page()
			page.cmd_open_dir()

		def hotkey_pressed(key):
			# pass on to current page
			if hasattr(self.page(), '_on_hotkey_pressed'):
				self.page()._on_hotkey_pressed(key)

		def clear_grid_selection():
			self.page().GRID.CONTROLLER.clearSelection(True)


		self._hotkeyActions = [
		    ('Ctrl+Space', lambda: self.cmd_play(False),     'Play all in Rv'),
		    ('Space',      lambda: self.cmd_play(True), 'Play selected in Rv'),
		    ('Ctrl+F',     seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Ctrl+O',     open_dir, 'Open folder'),
		    #('F5',         self.reload_page, 'Reload'),
		    #('Ctrl-R',     self.reload_page, 'Reload'),
		    ('Esc',        lambda: hotkey_pressed('esc'),    'Hide Qtray, disable custom filter or deselect all rows'),
		    ('Ctrl+S',     lambda: hotkey_pressed('Ctrl+S'), 'Save Note'),
		    ('Ctrl+N',     lambda: hotkey_pressed('Ctrl+N'), 'Create Note'),
		    ('Ctrl+R',     lambda: hotkey_pressed('Ctrl+R'), 'Reply to Note')
		]
		for hotkey, callback, x in self._hotkeyActions:
			if hotkey=='-' or callback is None:
				continue
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

		def set_thumbnail_size(sz):
			self.__log.debug('set_thumbnail_size %i'%sz)
			self.page()._set_thumbnail_size(sz)

	def cmd_play(self, slectedOnly):
		self._page.cmd_play(slectedOnly)

	def currentPage(self):
		return self._page
	page = currentPage



def cutlistWindow(SPLASH=None):
	tm_build = time.time()
	#
	tm_build = time.time()

	appi = ConformApp(appi=None, widget=None, projectname='', errorlogger='')
	gui = CutListWindow(appi)
	appi.window = gui
	#gui.show()
	QtGui.QApplication.processEvents()
	tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	gui._page.load()
	gui.show()
	if SPLASH:
		SPLASH.hide()

	print '-'*80
	print 'Imports    ', TM_IMPORT
	print 'Built in   ', tm_build
	print 'Load in    ', round(time.time()-tm_load, 3)
	print 'Total      ', round(time.time()-TM_TOTAL, 3)
	return gui



import qshot.application
class ConformApp(qshot.application.QshotApp):
	__id__ = ('qshot', 'ConformApp-2')
##	def __init__(self, app, widget, project, what,
##	             seqs=None, shots=None):
##		self._initial_args = {'project':project,
##		                      s'WHAT': what,
##		                      'seqs': seqs,
##		                      'shots': shots}
##		super(BatchGuiApp, self).__init__(app, widget)
##		self.__dict__.update(self._initial_args)
##		del(self._initial_args)
##		#isinstance(self, qshot.core.Application)
##
##
##	def build_gui(self):
##		self.qapplication()
##		self.window = Window(self._parent_widget, self.WHAT, project=self.project,
##		                     seqs=self.seqs, shots=self.shots)
##		self.window.accepted.connect(self.run)
##
##	def compile_command(self):
##		values = self.window.getValues()
##		if self.WHAT=='export_movie_dialog':
##			pyscript = r'C:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov2.py'
##			commands = [[pyscript, str(values)]]
##			return commands
##		else:
##			import qshot.entities.version.scan_folders_command_4 as cmd
##			commands = cmd.scan_versions_command(self.shots, values['steps'],
##			                                     self.project['code'], execute=False)
##			return commands
##
##	def _validate_command(self):
##		if self.WHAT=='export_movie_dialog':
##			if self.window.outputSettings.path().lower().startswith('c:'):
##				return self.show_question(('Your output folder appears to be on your local C drive. '
##				                           'This will probably not work, as the movie conversion will '
##				                           'be run on the renderfarm.\nAre you sure you want to continue?'))
##		return True
##
##	def run(self):
##		commands = self.compile_command()
##		if not self._validate_command():
##			return
##
##		self.window.processWidget.setCommands(commands)
##		self.window.processWidget.run()
####		self.window.info.show()

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	#app.processEvents()
	gui = cutlistWindow()
	sys.exit(qapp.exec_())
