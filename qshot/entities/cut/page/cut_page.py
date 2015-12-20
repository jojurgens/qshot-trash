import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
import qshot
from qshot.qt import QtGui, QtCore
from qshot import Path

import time
TM_TOTAL = time.time()
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
from qshot.entities.shot.page.shot_page import *
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.cut.page.cut_menu as cut_menu
import qshot.entities.cut.page.cut_toolbar as cut_toolbar
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.separator as sep
import qshot.apps.conform.load_edl as load_edl
import qshot.gui.pages.entity_page_gui as entity_page_gui
from qshot.gui.pages.details_widgets import TagWidget, DictionaryCompleter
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
	#_guiClass = EntityPage_Gui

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

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	def __init__(self, *args, **kwargs):
		self._orig_data = None
		self.currentEdl = ''
		self.projectname = ''
		super(Page, self).__init__(	*args, **kwargs)

	def set_step(self, x):
		pass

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
				reload(load_edl)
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
		self.GUI.toolBar.play_quicktime_button.setEnabled(self._get_quicktime() != '')

	def _get_quicktime(self):
		for x in ('.mov','.mp4','m4v','avi'):
			if Path(self.currentEdl.lower().replace('.edl',x)).exists():
				return Path(self.currentEdl.lower().replace('.edl',x))
		return ''


	def load(self, filters=None, caller=''):
		if not self.currentEdl:
			self.clear()
			return
		reload(load_edl)
		data = load_edl.load(self.projectname,
		                     self.currentEdl,
		                     load_tasks = True,
		                     step = self.currentStep())
		self.GRID._afterLoad(data,
				                  caller = 'CutPage.load',
				                  emit_selection_changed = False)
		self._orig_data = self.ENTITY_LIST2
		self.GUI.pathWidget.setText(self.currentEdl)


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
			reload(build_reel)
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
		tagWidget = TagEditPanel(self.widget, self.config_page, 'Shot Tags')
		injectWidget_notePanel(self, tagWidget)
		tagWidget.hide()

		gui.filterBar = cut_toolbar.FilterWidget(self.widget, self._app_id)
		gui.filterBar.filters_changed.connect(self.filterData) # emit something

		layout = gui.page_layout.grid_mainLayout
		layout.insertWidget(0, sep.Separator(active=70))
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



import fnmatch
from qshot.api.scratch import expand_shotname
ALLLLLLLLLLL = all # fuckwit
def filterData(page, all=True, ok=False, errors=False, not_fin=False, text=''):
	if not any([ok, errors, not_fin, text]):
		return page._orig_data
	filtered1 = []
	shotname = expand_shotname(text)
	if text:
		for d in page._orig_data:
			if ALLLLLLLLLLL([x.isdigit() for x in text]):
				if len(text) < 3:
					return False
				digit = int(text)
				if d['edit_in'] == digit:
					filtered1.append(d)
			elif ':' in text:
				if text in d['edit_in_tc']:
					filtered1.append(d)
			elif '*' in text:
				if text.startswith('q') and not text.endswith('*'):
					text += '*'
				if fnmatch.fnmatch(d['shotname'], text):
					filtered1.append(d)
			elif d['shotname'] == shotname:
				filtered1.append(d)
			elif text in d['shotname']:
				filtered1.append(d)

	if any([ok, errors, not_fin]):
		data = filtered1 or page._orig_data
		filtered2 = []
		for d in data:
			comp_task = [t for t in d['tasks'] if t['step']=='comp']
			offline_task = [t for t in d['tasks'] if t['step']=='offline']
			if not_fin:
				if comp_task and comp_task[0]['status'] not in ('fin','apr','omt'):
					filtered2.append(d)
			elif ok:
				if comp_task and comp_task[0]['status'] in ('fin','apr','omt'):
					filtered2.append(d)
			elif errors:
				if offline_task and offline_task[0]['status'] == 'SOME KIND OF STATUS':
					filtered2.append(d)
			else:
				filtered2.append(d)
		return filtered2
	return filtered1


class TagEditPanel(QtGui.QWidget):
	from qshot.gui.pages.details_widgets \
		 import TagWidget as _TagWidget, DictionaryCompleter as _DictionaryCompleter
	def __init__(self, parent, config_page,
		         label='',
		         fixedHeight=70):
		super(TagEditPanel, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
		if fixedHeight:
			self.setFixedHeight(fixedHeight)
		if label:
			self.label = QtGui.QLabel('Shot Tags')
			lay.addWidget(self.label)
##		self.setTitle('Shot Tags')

##		tagWidget = self._TagWidget()
##		lay.addWidget(tagWidget)
##
##		# tags completer
##		import qshot.api.cache as api_cache
##		project_id = 409 # self.DADDY.config_page['project']['id']
##		tags = api_cache.Tags.get('Shot', project_id)
##
##		tagWidget.setCompleter(
##			self._DictionaryCompleter(tags, self))
##		tagWidget.minimumCompletionLength = 1
##		self.widget = tagWidget

# not in use
def injectWidget_rightSidebar(page, widget, tab=None, insert=None, separator=True):
	rightSideBarLayout = page.sidebar_right_tabwidget.parent().layout()
	if separator:
		rightSideBarLayout.addWidget(sep.Separator())
	rightSideBarLayout.addWidget(widget)
	return rightSideBarLayout

def injectWidget_notePanel(page, widget, separator=True):
	if not NOTEWIDGET:
		return
	layout = page.notePanel().layout()
	if separator:
		layout.addWidget(sep.Separator())
	layout.addWidget(widget)
	return layout


class CutListWindow(QtGui.QMainWindow):
	def __init__(self):
		super(CutListWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self._app_id = ('qshot', 'CutListWindow3b')
		self.config_global = main_config.Config(self,
		                                        standalone=True,
		                                        app_id=self._app_id)
		print 'load config', round(time.time()-tm, 3)
		self.build()
		self.setWindowTitle('Qshot Conform (%s)' % qshot.__detailed_version__)
		self.setWindowIcon(qicons.launcher.conform_blue.QIcon)
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[]}

		#import qshot.qt.darkscheme as scheme
		#scheme.applyScheme(self)

	def build(self):
		ARGS = {
		    'app_id': qshot.__id__,
		    'config_global': self.config_global}

		tm = TM = time.time()
		self.page = Page(None, projectname='knutsen',
		                 project=CONFIG.default_projects['knutsen'],
		                 **ARGS)
		scheme.applyScheme(self.page.widget)
		self.page.build()
		self.setCentralWidget(self.page.widget)

		self._setupHotkeys()
		notePanel = self.page.notePanel()
		if notePanel:
			notePanel.setDisabled(True)



	def show(self):
		try:
			self.restoreGeometry(self.config_global.main_window['geometry'])
			self.restoreState(self.config_global.main_window['state'], 1)
		except:
			print 'Restoring window geometry failed'
		notePanel = self.page.notePanel()
		if notePanel:
			tabWidget = notePanel.parent().parent()
			widget    = notePanel.parent().parent().parent().parent()
			splitter  = notePanel.parent().parent().parent().parent().parent()
		super(CutListWindow, self).show()
		self.restoreSettings()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		self.page.GUI.filterBar.reel_combo.saveSettings()

		tabWidget = self.page.notePanel().parent().parent().parent().parent()
		splitter  = tabWidget.parent().parent()

		qsettings.setValue('splitter_geo', splitter.saveGeometry())
		qsettings.setValue('splitter_state', splitter.saveState())
		qsettings.setValue('tabWidget_geo', tabWidget.saveGeometry())
		#qsettings.setValue('tabWidget_state', tabWidget.saveState())
		qsettings.setValue('window_geo', self.saveGeometry())
		qsettings.setValue('window_state', self.saveState())
		qsettings.setValue('splitterSizes', splitter.sizes())
		#super(CutListWindow, self).closeEvent(event)
		sys.exit(0)

	@qshot.swallow
	def restoreSettings(self):
		#self.config_global.restore()
		tabWidget = self.page.notePanel().parent().parent().parent().parent()
		splitter  = tabWidget.parent().parent()
		qsettings = QtCore.QSettings(*self._app_id)
		if qsettings.value('window_geo'):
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
			page = self.currentPage()
			page.set_focus_searchfield()

		def open_dir(*x):
			page = self.currentPage()
			page.cmd_open_dir()

		def hotkey_pressed(key):
			# pass on to current page
			if hasattr(self.currentPage(), '_on_hotkey_pressed'):
				self.currentPage()._on_hotkey_pressed(key)

		def clear_grid_selection():
			self.currentPage().GRID.CONTROLLER.clearSelection(True)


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
			self.__debug('set_thumbnail_size %i'%sz)
			self.currentPage()._set_thumbnail_size(sz)

	def cmd_play(self, slectedOnly):
		self.page.cmd_play(slectedOnly)

	def currentPage(self):
		return self.page

def cutlistWindow(SPLASH=None):
	tm_build = time.time()
	#
	tm_build = time.time()
	gui = CutListWindow()
	import qshot.qt.darkscheme as scheme
	scheme.applyScheme(gui, applyNewStyleSheet_yesReally=True)
	#gui.show()
	QtGui.QApplication.processEvents() # ok
	tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	gui.page.load()
	gui.show()
	if SPLASH:
		SPLASH.hide()

	print '-'*80
	print 'Imports    ', TM_IMPORT
	print 'Built in   ', tm_build
	print 'Load in    ', round(time.time()-tm_load, 3)
	print 'Total      ', round(time.time()-TM_TOTAL, 3)
	return gui

if __name__=='__main__':
	app = QtGui.QApplication.instance() or QtGui.QApplication([]) # PySide huh?
	cutlistWindow()
	sys.exit(app.exec_())