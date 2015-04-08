import time
TM_TOTAL = time.time()

from qshot.entities.shot.page.shot_page import *
import qshot.entities.cut.page.cut_menu as cut_menu
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.separator as sep
import qshot.apps.conform.load_edl as load_edl
from qshot.qt.widgets.lineEdit import ClearableLineEdit
TM_IMPORT = round(time.time()-TM_TOTAL, 3)


_LOGNAME = get_logname(__file__)

class Page(Page):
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
		import qshot.entities.cut.page.cut_page as kuk
		reload(kuk)
		filtered = kuk.filterData(self, **filters)
		if filtered is not False:
			self.GRID._on_data_loaded(filtered,
				                      caller='filterData',
				                      emit_selection_changed=False)

	def load(self, data=None):
		data = load_edl.load('x', None)
		self.GRID._on_data_loaded(data,
		                          caller='CutPage.load',
		                          emit_selection_changed=False)
		self._orig_data = self.ENTITY_LIST2

	def get_info(self, length_key=''):
		return super(Page, self).get_info('length_edit')

	def build(self):
		super(Page, self).build()

		from qshot.gui.pages.details_widgets import TagWidget, DictionaryCompleter
		tagWidget = TagEditPanel(self.widget, self.config_page, 'Shot Tags')
		injectWidget_notePanel(self, tagWidget)

		self.filterBar = FilterWidget(self.widget)
		self.filterBar.filters_changed.connect(self.filterData)

		layout = self.page_layout.grid_mainLayout
		layout.insertWidget(0, sep.Separator(active=70))
		layout.insertWidget(0, self.filterBar)
		layout.setMargin(0)
		layout.setSpacing(5)

import fnmatch
from qshot.api.scratch import expand_shotname
def filterData(page, ok, errors, not_fin, text):
	if not any([ok, errors, not_fin, text]):
		return page._orig_data
	filtered1 = []
 	shotname = expand_shotname(text)
	if text:
		for d in page._orig_data:
			if all([x.isdigit() for x in text]):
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
			if not_fin:
				if comp_task and comp_task[0]['status'] != 'fin':
					filtered2.append(d)
			else:
				filtered2.append(d)
		return filtered2
	return filtered1




class FilterWidget(QtGui.QWidget):
	filters_changed = QtCore.Signal(dict)
	def __init__(self, parent):
		super(FilterWidget, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		lay = QtGui.QHBoxLayout()
		lay.setContentsMargins(0,0,0,0)
		self.setLayout(lay)
		#self.filterBar.setStyleSheet('background-color:rgb(50,50,50)')

		lay.addWidget(QtGui.QLabel('Select Reel: '))
		self.reel_combo = QtGui.QComboBox()
		lay.addWidget(self.reel_combo)

		self.searchLine = ClearableLineEdit()
		self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('Search...')
		self.searchLine.setMaximumWidth(180)
		def addadadad(text):
			if text not in ('q0','q00','s0','s00'):
				self.emitChanged()
		self.searchLine.textEditedDelayed.connect(self.emitChanged)
		lay.addWidget(self.searchLine)

		self.cb_all       = QtGui.QRadioButton('All ')
		self.cb_ok        = QtGui.QRadioButton('Ok ')
		self.cb_errors    = QtGui.QRadioButton('Errors ')
		self.cb_not_fin   = QtGui.QRadioButton('Not Final ')
		self.cb_all.setChecked(True)
		#self.cb_head_tail = QtGui.QCheckBox('Head/Tail ')

		for cb in (self.cb_all, self.cb_ok, self.cb_errors, self.cb_not_fin):#, self.cb_head_tail):
			lay.addWidget(cb)
			#cb.setChecked(True)
			cb.setFocusPolicy(Qt.NoFocus)
			cb.clicked.connect(self.emitChanged)

		lay.addWidget(QtGui.QLabel('Filter This'))
		lay.addWidget(QtGui.QComboBox())
		lay.addWidget(QtGui.QLabel('Filter That'))
		lay.addWidget(QtGui.QComboBox())
		lay.addWidget(QtGui.QLabel('Ding Dong Daddy'))
		lay.addWidget(QtGui.QComboBox())

	def emitChanged(self, *x):
		filters = {
		    'ok':      self.cb_ok.isChecked(),
		    'errors':  self.cb_errors.isChecked(),
		    'not_fin': self.cb_not_fin.isChecked(),
		    'text':     self.searchLine.text()
		}
		self.filters_changed.emit(filters)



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

from qshot.lib.dicts import sdict
ARGS = {'app_id': ('qScripts', 'qShot_2.4'),
        'project': {'code': 'solan2',
                    'hello238': 938983,
                    'id': 409,
                    'name': 'Solan og Ludvig 2',
                    'project_type': 'Feature',
                    'status': 'ip',
                    'technique': 'Stop Motion',
                    'type': 'Feature Film'},
        'projectname': 'solan2',
        'select_initial_entity': None,
        'config_global': sdict(**{'_parent': None,
                                  '_saved_settings': {'doc_version': '2.4', 'last_version_used': '2.4'},
                                  'app_id_REFACTOR_2015': ('qshot', '2.3.1b'),
                                  'doc_version': '2.4',
                                  'initial_page': 'Cut',
                                  #'initial_project': {'code': 'solan2',
                                  #'last_version_used': '2.4',
                                  #'main_window': {'geometry': None, 'state': None},
                                  #'mainwindow_instance': None,
                                  'pages': {'Shot': {}},
                                  'playback': {'audio_offset': 0,
                                               'format': 'proxy',
                                               'fullscreen': False,
                                               'handle_length': {'default': (2, 2),
                                                                 'knutsen': {'default': (2, 2),
                                                                             'layout': (2, 2)},
                                                                 'solan': {'default': (6, 6)},
                                                                 'solan2': {'animatic': (0, 0),
                                                                            'default': (10, 10)}},
                                               'matte': (None, None),
                                               'play_audio': True,
                                               'playback_range': {},
                                               'quicktime': {'auto_load': False,
                                                             'auto_play': True,
                                                             'loop': False,
                                                             'play_audio': True,
                                                             'play_with_quicktime': True,
                                                             'play_with_rv': False},
                                               'quicktime_in_rv': True,
                                               'rvpush': 'set',
                                               'session_beta': True,
                                               'take_version': '1k'},
                                  #'task_display': {'show_assigned_omit': False,
                                  'widgets': {}})}

def standaloneCutlist():
	import qshot.qt.darkscheme as scheme
	tm = TM = time.time()
	page = Page(None, **ARGS)
	scheme.applyScheme(page.widget)
	page.build()
	page.widget.show()
	tm_build = round(time.time()-TM_TOTAL, 3)
	QtGui.QApplication.processEvents()
	tm_load = round(time.time()-tm, 3)
	tm = time.time()
	page.load()

	print '-'*80
	print 'Imports    ', TM_IMPORT
	print 'Built in   ', tm_load
	print 'Total build', tm_build
	print 'Load in    ', round(time.time()-tm, 3)
	print 'Total      ', round(time.time()-TM_TOTAL, 3)
	return page

if __name__=='__main__':
	app = QtGui.QApplication([])
	standaloneCutlist()
	app.exec_()

