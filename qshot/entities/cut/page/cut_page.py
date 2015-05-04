# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------
import qshot
from qshot.qt import QtGui, QtCore

if __name__=='__main__':
	qshot.NO_SPLASHSCREEN = True
	APP = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_conform.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

import time
TM_TOTAL = time.time()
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
from qshot.gui.pages.details_widgets import TagWidget, DictionaryCompleter
TM_IMPORT = round(time.time()-TM_TOTAL, 3)

_LOGNAME = get_logname(__file__)
NOTEWIDGET = False
DEFAULT_STEP = ('date','comp')[qshot.EXECUTABLE=='hiero']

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
		self.currentEdl = ''
		self.projectname = ''
		super(Page, self).__init__(	*args, **kwargs)

	def set_step(self, x):
		pass

	def filterData(self, filters):
		import qshot.entities.cut.page.cut_page as kuk
		reload(kuk)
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
				self.GRID._on_data_loaded(data,
								          caller='CutPage.filterData',
								          emit_selection_changed=False)
				self._orig_data = self.ENTITY_LIST2
		if any([x for x in filters.values()]):
			filtered = kuk.filterData(self, **filters)
			if filtered is not False:
				self.GRID._on_data_loaded(filtered,
								          caller = 'filterData',
								          emit_selection_changed = False)

	def load(self, filters=None, _caller=''):
		if not self.currentEdl:
			self.clear()
			return
		reload(load_edl)
		data = load_edl.load(self.projectname,
		                     self.currentEdl,
		                     load_tasks = True,
		                     step = self.currentStep())
		self.GRID._on_data_loaded(data,
				                  caller = 'CutPage.load',
				                  emit_selection_changed = False)
		self._orig_data = self.ENTITY_LIST2

	def get_info(self, length_key=''):
		return super(Page, self).get_info('length_edit')

	def build(self):
		super(Page, self).build()

		tagWidget = TagEditPanel(self.widget, self.config_page, 'Shot Tags')
		injectWidget_notePanel(self, tagWidget)
		tagWidget.hide()

		self.filterBar = cut_toolbar.FilterWidget(self.widget, self._app_id)
		self.filterBar.filters_changed.connect(self.filterData)

		layout = self.page_layout.grid_mainLayout
		layout.insertWidget(0, sep.Separator(active=70))
		layout.insertWidget(0, self.filterBar)
		layout.setMargin(0)
		layout.setSpacing(5)

		filters = self.filterBar.getFilters()
		self.filterData(filters)
		if not NOTEWIDGET:
			self.note_widget.hide()
			
		self.page_layout.grid_mainLayout.addWidget(QtGui.QPushButton('sdjskjdkskdksjd'))

	def currentStep(self):
		# implement version menu later
		return 'date'

	def _command_delegator(self, what, args):
		if what == 'hiero:build_reel':# 2.37 CutPage
			import qshot.programs.hiero.build_reel as build_reel
			reload(build_reel)
			from qshot import Path
			Path(self.currentEdl).stem.replace('knutsen_','').replace('Knutsen_','')
			build_reel.build_reel(self.currentEdl, self.ENTITY_LIST2)
		else:
			super(Page, self)._command_delegator(what, args)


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

		tagWidget = self._TagWidget()
		lay.addWidget(tagWidget)

		# tags completer
		import qshot.api.cache as api_cache
		project_id = 409 # self.DADDY.config_page['project']['id']
		tags = api_cache.Tags.get('Shot', project_id)

		tagWidget.setCompleter(
			self._DictionaryCompleter(tags, self))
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

