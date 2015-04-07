from qshot.entities.shot.page.shot_page import *
import qshot.entities.cut.page.cut_menu as cut_menu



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

	def set_step(self, x):
		pass

	def load(self, *args, **kwargs):
		self.GRID.load()

	def get_info(self, length_key=''):
		return super(Page, self).get_info('length_edit')

	def build(self):
		super(Page, self).build()

		import qshot.qt.qthelpers as qth
		import qshot.qt.widgets.separator as sep

		self.sidebar_right_tabwidget
		from qshot.gui.pages.details_widgets import TagWidget, DictionaryCompleter
		tagWidget = TagWidget()
		tagWidget.setMaximumHeight(77)

		# tags completer
		import qshot.api.cache as api_cache
		project_id = 409 # self.DADDY.config_page['project']['id']
		tags = api_cache.Tags.get('Shot', project_id)

		tagWidget.setCompleter(
			DictionaryCompleter(tags, self.widget))
		tagWidget.minimumCompletionLength = 1

		rightSideBarLayout = self.sidebar_right_tabwidget.parent().layout()
		rightSideBarLayout.addWidget(sep.Separator())
		rightSideBarLayout.addWidget(QtGui.QLabel('Shot Tags'))
		rightSideBarLayout.addWidget(tagWidget)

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

		sep = sep.Separator(active=70)
		qth.createSpacer(lay, 10, 1, True)
		self.page_layout.grid_mainLayout.insertWidget(0, sep)
		self.page_layout.grid_mainLayout.insertWidget(0, buttBar)
		self.page_layout.grid_mainLayout.setMargin(0)
		self.page_layout.grid_mainLayout.setSpacing(5)

##	def _set_toolbar(self):
##		toolbar = super(Page, self)._set_toolbar()
##

##		return toolbar