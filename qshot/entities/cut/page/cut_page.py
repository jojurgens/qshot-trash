import time
TM_TOTAL = time.time()
from qshot.entities.shot.page.shot_page import *
import qshot.entities.cut.page.cut_menu as cut_menu
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.separator as sep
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
		super(Page, self).__init__(	*args, **kwargs)

	def set_step(self, x):
		pass

	def load(self, *args, **kwargs):
		self.GRID.load()

	def get_info(self, length_key=''):
		return super(Page, self).get_info('length_edit')

	def build(self):
		super(Page, self).build()

		#self.sidebar_right_tabwidget
		from qshot.gui.pages.details_widgets import TagWidget, DictionaryCompleter
		tagWidget = TagEditPanel(self.widget, self.config_page, 'Shot Tags')
		#tagWidget.setMaximumHeight(77)

##		# tags completer
##		import qshot.api.cache as api_cache
##		project_id = 409 # self.DADDY.config_page['project']['id']
##		tags = api_cache.Tags.get('Shot', project_id)
##
##		tagWidget.setCompleter(
##			DictionaryCompleter(tags, self.widget))
##		tagWidget.minimumCompletionLength = 1

		injectWidget_notePanel(self, tagWidget)
##		rightSideBarLayout = self.sidebar_right_tabwidget.parent().layout()
##		rightSideBarLayout.addWidget(sep.Separator())
##		rightSideBarLayout.addWidget(QtGui.QLabel('Shot Tags'))
##		rightSideBarLayout.addWidget(tagWidget)

		buttBar = QtGui.QWidget()
		buttBar.setContentsMargins(0,0,0,0)
		lay = QtGui.QHBoxLayout()
		lay.setContentsMargins(0,0,0,0)
		buttBar.setLayout(lay)
		#buttBar.setStyleSheet('background-color:rgb(50,50,50)')

		lay.addWidget(QtGui.QLabel('Select Reel: '))
		self.reel_combo = QtGui.QComboBox()
		lay.addWidget(self.reel_combo)

		searchLine = QtGui.QLineEdit()
		searchLine.setPlaceholderText('Search...')
		searchLine.setMaximumWidth(180)
		lay.addWidget(searchLine)

		lay.addWidget(QtGui.QLabel('Filter This'))
		lay.addWidget(QtGui.QComboBox())
		lay.addWidget(QtGui.QLabel('Filter That'))
		lay.addWidget(QtGui.QComboBox())
		lay.addWidget(QtGui.QLabel('Ding Dong Daddy'))
		lay.addWidget(QtGui.QComboBox())

		self.page_layout.grid_mainLayout.insertWidget(0, sep.Separator(active=70))
		self.page_layout.grid_mainLayout.insertWidget(0, buttBar)
		self.page_layout.grid_mainLayout.setMargin(0)
		self.page_layout.grid_mainLayout.setSpacing(5)

##	def _set_toolbar(self):
##		toolbar = super(Page, self)._set_toolbar()
##

##		return toolbar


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

