# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------
import qshot
qshot.NO_SPLASHSCREEN = True
from qshot.qt import QtGui, QtCore, set_windows_app_id

if __name__=='__main__':
	APP = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_conform.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

import time
TM_TOTAL = time.time()
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
from qshot.entities.shot.page.shot_page import *
import qshot.entities.shot.page.shot_page as shot_page
import qshot.entities.cut.page.cut_menu as cut_menu
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.separator as sep
import qshot.apps.conform.load_edl as load_edl
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.entities.cut.page.cut_toolbar as cut_toolbar
#from qshot.gui.pages.details_widgets import TagWidget, DictionaryCompleter
TM_IMPORT = round(time.time()-TM_TOTAL, 3)


_LOGNAME = get_logname(__file__)

class Page(shot_page.Page):
	page_type = 'Cut'

	_config_overrides = {
		'classes': {
		    'GridContextMenuX': cut_menu.ViewContextMenu,
		    'GridContextMenuX_module': cut_menu
		    },
		'config': {
		    'auto_load123': True,
		    'viewLayout_box': True,
		    'viewLayout_card': True,
		    'has_toolbar': True,
		    'has_sidebar': True,
		    'has_details': False,
		    'has_subtabs': True,
		    'config overrides hello': __file__,
		    'sidebar_width': 280,
		    'gridConfig': {
		        'thumbnailRatio': 1.77777777
		    }
		}
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn
	def __init__(self, *args, **kwargs):
		self._orig_data = None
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

	def load(self, filters=None, caller=''):
		projectname, edl = self.filterBar.reel_combo.currentEdl()
		if not edl:
			self.clear()
			return
		data = load_edl.load(projectname, edl, load_tasks=True)

		self.GRID._afterLoad(data,
				                  caller='CutPage.load',
				                  emit_selection_changed=False)
		self._orig_data = self.ENTITY_LIST2

	def reloadGrid(self, *args, **kwargs):
		self.load()

	def get_info(self, length_key=''):
		return super(Page, self).get_info('length_edit')

	def build(self, *args, **kwargs):
		super(Page, self).build(*args, **kwargs)

##		tagWidget = TagEditPanel(self.widget, self.config_page, 'Shot Tags', MEGA=self.APP)
##		injectWidget_rightSidebar(self, tagWidget)

		self.filterBar = cut_toolbar.FilterWidget(self.widget, self.APP)
		self.filterBar.filters_changed.connect(self.filterData)
		self.filterBar.loadEdl.connect(self.load)

		layout = self.page_layout.grid_mainLayout
		layout.insertWidget(0, sep.Separator())
		layout.insertWidget(0, self.filterBar)
		layout.setMargin(0)
		layout.setSpacing(5)


import fnmatch
def filterData(page, text, **swallow):
	ok, errors, not_fin = False,False,False
	if not page._orig_data:
		return
	from qshot.api.shot import shot_searchstring
	if not any([ok, errors, not_fin, text]):
		return page._orig_data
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

	if any([ok, errors, not_fin]):
		data = filtered1 or page._orig_data
		filtered2 = []
		for d in data:
			comp_task = [t for t in d['tasks'] if t['step']=='comp']
			if not_fin:
				if comp_task and comp_task[0]['status'] != 'fin':
					filtered2.append(d)
			else:
				filtered2.append(d)
		return filtered2
	return filtered1





class TagEditPanel(QtGui.QWidget):
	from qshot.gui.tagEditor2 import TagEditor as _TagWidget
	from qshot.gui.tagEditor2 import TagCompleter as _DictionaryCompleter
	def __init__(self, parent, config_page, label='', fixedHeight=70, MEGA=None):
		super(TagEditPanel, self).__init__(parent)
		self.APP = MEGA
		lay = QtGui.QVBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)
		if fixedHeight:
			self.setFixedHeight(fixedHeight)
		if label:
			self.label = QtGui.QLabel('Shot Tags')
			lay.addWidget(self.label)
##		self.setTitle('Shot Tags')

		tagWidget = self._TagWidget(self)
		lay.addWidget(tagWidget)

		# tags completer
		import qshot.api.cache as api_cache
		project_id = 409 # self.DADDY.config_page['project']['id']
		tags = api_cache.Tags.get('Shot', project_id)

		tagWidget.setCompleter(
			self._DictionaryCompleter(tags, self, MEGA, 'Shot'))
		# words, parent, APP, entity_type
		tagWidget.minimumCompletionLength = 1
		self.widget = tagWidget

# not in use
def injectWidget_rightSidebar(page, widget, tab=None, insert=None, separator=True):
	rightSideBarLayout = page.sidebar_right_tabwidget.parent().layout()
	if separator:
		rightSideBarLayout.addWidget(sep.Separator())
	rightSideBarLayout.addWidget(widget)
	return rightSideBarLayout

def injectWidget_notePanel(page, widget, separator=True):
	layout = page.note_widget.layout()
	if separator:
		layout.addWidget(sep.Separator())
	layout.addWidget(widget)
	return layout

#import qshot.qt.window2 as qt_window
class CutListWindow(QtGui.QMainWindow):
	# hacks for making GuiConfig work
	project = None
	_unMaximisedSize = None


	def __init__(self, app):
		super(CutListWindow, self).__init__(None)#app_id = qshot.__id__)
		self.APP = app
		tm = time.time()
		self.config_global = main_config.Config(self, APP=app)
		self.build()
		self.setWindowTitle('Qshot Conform')
		self.setWindowIcon(qicons.qshot.cut.QIcon)
		set_windows_app_id('CutListWindow')

		self._actions = {}
		self._actions['playSelected'] = QtGui.QAction(self)
		self._actions['playSelected'].setShortcut("Space")
		self._actions['playSelected'].triggered.connect(
		    lambda: self.page.cmd_play(slectedOnly=True))
		self._actions['playAll'] = QtGui.QAction(self)
		self._actions['playAll'].setShortcut("Ctrl+Space")
		self._actions['playAll'].triggered.connect(
		    lambda: self.page.cmd_play(slectedOnly=False))
		self.addAction(self._actions['playSelected'])
		self.addAction(self._actions['playAll'])


	def build(self):
		from qshot._config._default_projects import default_projects

		tm = TM = time.time()
		self.page = Page(None,
		                 projectname='hakkebakke',
		                 project=default_projects['hakkebakke'],
		                 MEGA = self.APP,
		                 config_global = self.config_global)
		scheme.applyScheme(self.page.widget)
		self.page.build()
		#page.widget.show()
		self.setCentralWidget(self.page.widget)
		#self.show()
		#self.page.load()

	def show(self):
		try:
			self.restoreGeometry(self.config_global.main_window['geometry'])
			self.restoreState(self.config_global.main_window['state'], 1)
		except:
			print 'Restoring window geometry failed'
		self.page.sidebar_right_tabwidget.parent().setMaximumWidth(300)
		super(CutListWindow, self).show()
		self.page.sidebar_right_tabwidget.parent().setMaximumWidth(2300)
		#self.page.sidebar_right_tabwidget.setMaximumWidth(1300)

	def closeEvent(self, event):
		self.config_global.save()
		#super(CutListWindow, self).closeEvent(event)
		sys.exit(0)

	def restoreDefaults(self):
		self.config_global.restore()

	def current_page(self):
		return self.page
	currentPage = current_page


def standaloneCutlist():
	tm_build = time.time()
	#
	tm_build = time.time()

	app = ConformApp(app=None, widget=None, projectname='', errorlogger='')
	gui = CutListWindow(app=app)
	app.window = gui
	#gui.show()
	QtGui.QApplication.processEvents()
	tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	gui.page.load()
	gui.show()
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
##		                      'WHAT': what,
##		                      'seqs': seqs,
##		                      'shots': shots}
##		super(BatchGuiApp, self).__init__(app, widget)
##		self.__dict__.update(self._initial_args)
##		del(self._initial_args)
##		#isinstance(self, _qshot_core.Application)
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
	#app = QtGui.QApplication([])
	#app.processEvents()
	gui = standaloneCutlist()
	sys.exit(APP.exec_())
