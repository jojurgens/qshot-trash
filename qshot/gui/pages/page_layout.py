# -*- coding: utf-8-*-
__all__ = ['PageLayout', 'SearchIconButton', 'SidebarParentWidget', 'spacer']


import sys
import qshot
from qshot.qt import Qt, QtGui, QtCore
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.widgets.stateful as stfl
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot.gui.widgets.searchField import SearchField, omniShotSearch
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
_MAINTAB_DOCUMENTMODE = True
TIP = CONFIG._set_tooltip

_DEBUG_LABEL = False
_DEBUG_COLORS = False
#_DEBUG_BORDER = True
if _DEBUG_LABEL:
	from qshot.qt.widgets.misc import RotatedLabel

from qshot.qt.color import namedColors as nc
_COLORS = {
    'colors': [nc.blue, nc.dodger_blue, nc.beige, nc.blue_medium, nc.brown_ochre,
               nc.burnt_sienna, nc.cadet, nc.green_dark, nc.orchid_dark],
	'color_index': 0
}
def _debugColor(widget):
	if _DEBUG_COLORS:
		if _COLORS['color_index'] > len(_COLORS['colors'])-1:
			_COLORS['color_index'] = 0
		color = [int(x*255) for x in _COLORS['colors'][_COLORS['color_index']]]
		widget.setStyleSheet('background-color: rgb(%s)' \
		                     % ','.join(map(str, color)))
		_COLORS['color_index'] += 1

SPACE_ABOVE = 10
SPACE_AROUND_SEARCHBOX = 10, 0, 5, 0

_GUI_DEFAULTS = {
    'mainSplitter': (None, 300), # grid/notes
    'centerSplitter': (None, None), # grid/subtabs
    'searchBoxSpace': (10, 0, 5, 0)
}

def WITH(x):
	return True

class _Widget(qtw.qWidget):
	_instances = []
	def __init__(self, *args, **kwargs):
		super(_Widget, self).__init__(*args, **kwargs)
##		if _DEBUG_BORDER:
##			self._instances.append(self)
##
##	if _DEBUG_BORDER:
##		def enterEvent(self, event):
##			print 'enter _Widget', self.objectName()
##			for spl in self._instances:
##				spl.setStyleSheet('border: 1px solid transparent;')
##
##			self.setStyleSheet('border: 1px solid green; background-color: rgb(157, 97, 53);')
##			for c in self.children():
##				if hasattr(c, 'setStyleSheet'):
##					c.setStyleSheet('border: transparent;')
##			super(_Widget, self).enterEvent(event)
##
##		def leaveEvent(self, event):
##			print 'leave _Widget', self.objectName()
##			self.setStyleSheet('border: 1px solid transparent;')
##			super(_Widget, self).leaveEvent(event)

class PageLayout(_Widget):
	"""
	Builds the layout and default widgets in a Qshot page. This is probably the
	messiest class in all of Qshot, but it's too much work to refactor, so leave
	it as is for now.

	Note that if you set `page_layout._DEBUG_LABEL` to `True`, this class adds
	groupBoxes around most widgets, which makes it easier to figure out what goes where.
	"""
	__debug = register_logger(_LOGNAME+'.PageLayout').debug

	def __init__(self, parent, APPX,
	             classes = None,
	             objectName2018 = '',
	             projectname = 'ViggoVaskerTissen',
	             page_type = '',
	             has_text_search = False,
	             sidebar_width = None,
	             hasMainTabs=False):
		assert isinstance(hasMainTabs, bool), TypeError('hasMainTabs')
		super(PageLayout, self).__init__(parent, 'PageLayout')
		self.__debug('')

		self.appx = qshot.core.connect_to_app2(self, APPX, 'PageLayout')
		QtGui.setObjectName2018(self, objectName2018)
		_debugColor(self)

		self.DICT = self.__dict__
		self._config = {#'name': parentName,
		                'projectname': projectname,
		                'page_type': page_type,
		                'has_text_search': has_text_search,
		                'sidebar_width': sidebar_width,
		                'hasMainTabs': hasMainTabs}

		if not hasattr(self, '_classes'):
			if hasattr(self.__class__, '__classes__'):
				self._classes = self.__class__.__classes__.copy()
			else:
				self._classes = {}
		if classes:
			self._classes.update(classes)

		self.build()
		self._setup_subtabs()

	def __getitem__(self, key):
		return self.__dict__[key]


	def build(self):
		self.__debug('')
		self.mainPageLayout = qtw.qHBoxLayout(self, 'mainPageLayout')

		if self._config['hasMainTabs']:
			# this is parented later, but we need it BEFORE building grids, in order
			# to hook up signals
			self.centerTabWidget = \
			    stfl.StatefulTabWidget(self, self.objectName2018+'/centerTabWidget')
			self.centerTabWidget.setDocumentMode(True)

		if WITH(self.mainPageLayout):
			if _DEBUG_LABEL:
				self.mainPageLayout.addWidget(RotatedLabel('mainPageLayout'))

			self.sidebarParent = SidebarParentWidget(self, self._config['page_type'],
			                                         self._config['projectname'],
			                                         self._config['has_text_search'],
			                                         self._config['sidebar_width'],
			                                         self.objectName2018+'/SidebarParentWidget')
			TIP(self.sidebarParent, 'sidebarParent #7182')
			_debugColor(self.sidebarParent)

			if _DEBUG_LABEL:
				x,y = _silly_frame(self, u'sidebarParent', self.mainPageLayout,
				                   'vertical', tip = 'sidebarParent #3fga')
				y.addWidget(self.sidebarParent)
				x.setMaximumWidth(300)
			else:
				self.main_tabWidget = _Widget(self, objectName='main_tabWidget 23323')
				self.mainPageLayout.addWidget(self.sidebarParent)
				_debugColor(self.main_tabWidget)

		self._add_main_tabwidget()

	def _add_splitter_main_vertical(self):
		self.mainSplitter = \
		    stfl.StatefulSplitter(self, self.objectName2018+'/mainSplitter',
		                          stretchFactor = [(0,1),(1,0)],
		                          initialSize = _GUI_DEFAULTS['mainSplitter'],
		                          collapse = True)
		_debugColor(self.mainSplitter)

		if _DEBUG_LABEL:
			_debugLabel(self.mainContentLayout, 'mainSplitter', 'vertical')
			TIP(self.mainSplitter, 'mainSplitter #92k')
		else:
			self.mainSplitter.setContentsMargins(0,0,0,0)
		self.mainContentLayout.addWidget(self.mainSplitter)


	def _add_splitter_main_vertical__leftSplitter(self):
		self.mainSplitter_contentLeft, self.mainSplitter_contentLeftLayout = \
            _silly_frame(self, u'mainSplitter_contentLeft',
                         self.mainSplitter, 'horizontal',
                         tip='mainSplitter_contentLeft #df23')


	def _add_splitter_main_vertical__rightSplitter(self):
		self.mainSplitter_contentRight = \
		    _MainSplitterRight(self, 'mainSplitter_contentRight', 'vertical',
		                       'mainSplitter_contentRight #384 parent: mainSplitter',
		                       self.appx)
		self.mainSplitter_contentRightLayout = self.mainSplitter_contentRight.layout()
		self.mainSplitter.addWidget(self.mainSplitter_contentRight)


	def _add_main_tabwidget(self):
		self.__debug('')
		self.mainContentWidget, self.mainContentLayout = \
		    _silly_frame(self, 'mainContent',  self.mainPageLayout, 'vertical',
		                 tip='mainContentWidget #9210')

		if WITH(self.mainContentLayout):
			# space above grid and notes; not sidebar
			if not _DEBUG_LABEL:
				self.mainContentLayout.setContentsMargins(10, 0, 0, 0)# ltrb

			self._add_splitter_main_vertical()

			if WITH(self.mainSplitter):
				self._add_splitter_main_vertical__leftSplitter()
				self._add_splitter_main_vertical__rightSplitter()

				if WITH(self.mainSplitter_contentLeft):
					if WITH(self.mainSplitter_contentLeftLayout):
						self.mainSplitter_contentLeftLayout.setSpacing(10)
						self.mainSplitter_contentLeft.setLayout(self.mainSplitter_contentLeftLayout)

						# centerSplitter contains the upper grid and the lower subtabs
						self.centerSplitter = \
						    stfl.StatefulSplitter(self,
						                          self.objectName2018+'/centerSplitter',
						                          initialSize = _GUI_DEFAULTS['centerSplitter'],
						                          stretchFactor = [(0,1),(1,0)])
						TIP(self.centerSplitter, self.centerSplitter.objectName() +' #292s')

						if WITH(self.centerSplitter):
							import qshot
							self.centerSplitter.setOrientation(Qt.Vertical)

							self.mainSplitter_contentLeftLayout.addWidget(self.centerSplitter)

							self.centerSplitter_topContentWidget, self.centerSplitter_topContentLayout = \
						        _silly_frame(self, u'centerSplitter_topContent',
							                 self.centerSplitter,
						                     tip = 'centerSplitter_topContent #2wr')

							self.centerSplitter_bottomContentWidget, self.centerSplitter_bottomContentLayout = \
						        _silly_frame(self, u'centerSplitter_bottomContent',
							                 self.centerSplitter,
						                     tip = 'centerSplitter_bottomContent #5f1')

							self.spacer(self.mainSplitter_contentLeftLayout, 1, 10)

			"""
				if WITH(self.mainSplitter_contentLeft):
					if WITH(self.mainSplitter_contentLeftLayout):
						self.mainSplitter_contentLeftLayout.setSpacing(10)
						self.mainSplitter_contentLeft.setLayout(self.mainSplitter_contentLeftLayout)

						# centerSplitter contains the upper grid and the lower subtabs
##						self.centerSplitter = \
##						    stfl.StatefulSplitter(self,
##						                          self._config['name']+'/centerSplitter',
##						                          initialSize = (None, 100),
##						                          stretchFactor = [(0,1),(1,0)])
##						TIP(self.centerSplitter, self.centerSplitter.objectName() +' #292s')

						self.centerSplitter, self.centerSplitter_layout = \
							_silly_frame(self, u'centerSplitter',
										 self.mainSplitter_contentLeftLayout, 'vertical',
										 tip='centerSplitter #2edw3')

						if WITH(self.centerSplitter):
							import qshot
##							self.centerSplitter.setOrientation(Qt.Vertical)
##
##							self.mainSplitter_contentLeftLayout.addWidget(self.centerSplitter)

							self.centerSplitter_topContentWidget, self.centerSplitter_topContentLayout = \
						        _silly_frame(self, u'centerSplitter_topContent',
							                 parentLayout = self.centerSplitter_layout,
						                     tip = 'centerSplitter_topContent #2wr')

							self.centerSplitter_bottomContentWidget, self.centerSplitter_bottomContentLayout = \
						        _silly_frame(self, u'centerSplitter_bottomContent',
							                 parentLayout = self.centerSplitter_layout,
						                     tip = 'centerSplitter_bottomContent #5f1')

							self.spacer(self.mainSplitter_contentLeftLayout, 1, 10)
			"""

	def _setup_subtabs(self, cls=None):
		self.__debug('')
		if cls is None and self._classes.get('subtabs'):
			cls = self._classes['subtabs']
		if cls is not None:
			self._subtabs_widget = cls(self)
			self._add_subtabs(self._subtabs_widget)
			TIP(self._subtabs_widget, 'centerSplitter_bottomContentLayout > %s #13412' % cls)

	def _add_subtabs(self, widget_instance):
		# adds the subtabs widget to the layout
		self.__debug('')
		self.centerSplitter_bottomContentLayout.addWidget(widget_instance)

	def insert_grid(self, grid):
		self.grid_mainLayout = grid.views.setupLayout(self)
		if _DEBUG_LABEL:
			self.grid_mainLayout.insertWidget(0, QtGui.QLabel('pageLayout.grid_mainLayout'))

		if self._config['hasMainTabs']:
			TIP(self.centerTabWidget, 'centerTabWidget #0303-2')
			self.centerTabWidget.setDocumentMode(True)
			self.centerSplitter_topContentLayout.addWidget(self.centerTabWidget)

			gridWidget = _Widget(self, 'gridWidget')
			gridWidget.setLayout(self.grid_mainLayout)
			self.centerTabWidget.addTab(gridWidget, self._config['page_type']+' List')
			self.centerTabWidget.setTabIcon(0, qicons.gui.grid.getQIcon())
			#self.centerTabWidget.setTabIcon(2, qicons.shotgun.Shot.getQIcon())
			# space below tabBar
			if not _DEBUG_LABEL:
				gridWidget.setContentsMargins(5,10,5,0)
		else:
			self.centerSplitter_topContentLayout.addLayout(self.grid_mainLayout)

	def insertToolbar(self, toolbar):
		if _DEBUG_LABEL:
			self.grid_mainLayout.insertWidget(1, toolbar)
		else:
			self.grid_mainLayout.insertWidget(0, toolbar)

	def insertMainTab(self, widget, label, icon):
		self.centerTabWidget.addTab(widget, label)
		self.centerTabWidget.setTabIcon(1, icon)
		if 'maya' in sys.executable.lower():
			widget.hide()


def _silly_frame(parent, objectName, parentLayout, direction='vertical', tip='', _debug=_DEBUG_LABEL):
	if _debug:
		arrow = u'→' if direction=='vertical' else u'↓'
		widget = QtGui.QGroupBox(parent)
		widget.setObjectName(objectName)
		widget.setTitle(objectName+arrow)
		widget.setStyleSheet("""
		    QGroupBox {border: 2px solid gray;
		               margin-top: 1ex; /* leave space at the top for the title */}
		    QGroupBox::title {subcontrol-origin: margin;
		                      subcontrol-position: top center; /* position at the top center */
		                      padding: 0 3px;}""")
		if parentLayout is not None:
			parentLayout.addWidget(widget)
		layout = (QtGui.QHBoxLayout(widget) if direction == 'horizontal' \
		          else QtGui.QVBoxLayout(widget))
		layout.setContentsMargins(10,10,10,10)
		widget.setLayout(layout)
		return widget, layout
	else:
		widget = _Widget(parent, objectName, parentLayout,
		                     margin=0, direction=direction)

	_debugColor(widget)

	layout = widget.layout()
	TIP(widget, tip)
	return widget, layout


def _debugLabel(parentLayout, text, direction='horizontal'):
	if not _DEBUG_LABEL:
		return
	arrow = u'→' if direction=='vertical' else u'↓'
	if direction=='vertical':
		lab = QtGui.QLabel(text+arrow)
		lab.setMaximumHeight(20)
		#lab.setStyleSheet('background-color:darkgrey; color:black')
		lab.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		parentLayout.addWidget(lab)
	else:
		lab = RotatedLabel(text)
		parentLayout.addWidget(lab)
		lab.setStyleSheet('background-color:darkgrey; color:black')
	return lab


class _AssetDetails(object): # is this in use?
	def __init__(self, parent):
		self.widget = QtGui.QScrollArea(parent)

		import qshot.gui.ui.asset_page_ui as asset_page_ui
		self.gui = asset_page_ui.Ui_ScrollArea()
		self.gui.setupUi(self.widget)

	def load(self, data):
		import qshot.gui.scratch as scratch
		scratch._AssetDetails__load(self, data)


class SidebarParentWidget(_Widget):
	__debug = register_logger(_LOGNAME+'.SidebarParentWidget').debug

	def __init__(self, parent, page_type, projectname, has_text_search, sidebar_width, objectName):
		self.__debug('')
		super(SidebarParentWidget, self).__init__(parent, objectName=objectName)
		self.setObjectName('SidebarParentWidget')

		self.setMinimumWidth(sidebar_width)
		self.setMaximumWidth(sidebar_width)

		self.sidebarWidgetMainLayout = qtw.qVBoxLayout(self, 'SidebarParentWidget.main_layout')
		_debugColor(self)

		if WITH(self.sidebarWidgetMainLayout):
			self.setLayout(self.sidebarWidgetMainLayout)
			# removed a shitbunch from here - tab stuff, i think

		x = _silly_frame(self, 'sidebar_tab', self.sidebarWidgetMainLayout,
                         tip = 'sidebar_tab #93js')
		self.sidebar_tab, self._sidebar_layout = x
		if _DEBUG_LABEL:
			self.sidebar_tab.setMaximumWidth(250)

		# search lineEdit
		self.search_frame, self.search_layout = \
            _silly_frame(self, 'search_frame', self._sidebar_layout, 'horizontal',
                         tip = 'search_frame #034j')

		# add a little space under search line to line up with grid
		#self.search_layout.setContentsMargins(20, 0, 40, 0) # ltrb
		qHbox = self.search_layout

		# spacer that controls the padding of the search icon button
		spacer(self.search_layout, 5, 35)

		if WITH(self.search_layout):
			#self._sidebar_layout.addLayout(qHbox)
			if not _DEBUG_LABEL:
				self.search_layout.setContentsMargins(*SPACE_AROUND_SEARCHBOX) # searchField area

			# HACK $$af212: The search lineEdit and button are built by
			# page_layout.SidebarParentWidget, but then they're connected to the sidebar by
			# entity_page._build_sidebar()
			self.searchButton_UGLY = SearchIconButton(self)

			TIP(self, 'SearchIconButton #af212')
			self.search_layout.addWidget(self.searchButton_UGLY)
			spacer(self.search_layout, 1, 15)

			self._buildSearchField(page_type, projectname, has_text_search)
			self.search_layout.addWidget(self.search_lineedit_UGLY)


	def _buildSearchField(self, page_type, projectname, has_text_search):
		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SidebarParentWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		cnf = CONFIG2.default_page_config
		prj = projectname
		if page_type == 'Shot'\
           and CONFIG.debug2.omnibar_shotsearch:
			self.search_lineedit_UGLY = omniShotSearch(self, projectname)
		else:
			self.search_lineedit_UGLY = SearchField(self)

		# deprecating auto search with delay - fow noe, anyway
		##if CONFIG.debug2.text_search_delay is not None:
		##	delay = cnf['textsearch_delay']
		##	self.search_lineedit_UGLY.setDelay(
		##	    delay.get(prj, delay['default']))
	##
		##	minLength = cnf['textsearch_minimumLength']
		##	self.search_lineedit_UGLY.setMinimumLength(
		##	    minLength.get(prj, minLength['default']))

		TIP(self.search_lineedit_UGLY, 'SearchField #af213')
		self.search_lineedit_UGLY.setPlaceholderText('Search (Control-F)')

		if not has_text_search:
			self.search_lineedit_UGLY.setDisabled(True)



class _MainSplitterRight(_Widget):
	def __init__(self, parent, objectName, direction, tip, APPX):
		super(_MainSplitterRight, self).__init__(parent, objectName)
		self.appx = qshot.core.connect_to_app2(self, APPX, '_MainSplitterRight')

		self._stuff = {}
		self.setObjectName(objectName)
		if direction == 'vertical':
			layout = self._stuff['_mainLayout'] = qtw.qVBoxLayout(self, objectName)
		else:
			layout = self._stuff['_mainLayout']  = qtw.qHBoxLayout(self, name)
		self.setLayout(self._stuff['_mainLayout'])

		if _DEBUG_LABEL:
			self.setStyleSheet('border: 1px solid darkblue;')
			self.setToolTip(tip)
			layout.setContentsMargins(5,5,5,5)

			_debugLabel(layout, objectName, direction)
##			arrow = u'→' if direction=='vertical' else u'↓'
##			label = self._stuff['_DEBUG_LABEL'] = QtGui.QLabel(arrow+objectName, self)
##
##			if direction=='vertical':
##				label.setMaximumHeight(20)
##			else:
##				label.setMaximumWidth(20)
##			layout.addWidget(label)
		else:
			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)

	def insertTabWidget(self, config, HACK_SHIT_daddy_Page=None,
	                    tabPosition=QtGui.QTabWidget.North):
		import qshot.gui.pages.entity_tabs as entity_tabs
		self.tabWidget = entity_tabs.SidebarRight(self, self.appx, config,
		                                          HACK_SHIT_daddy_Page)
		self.tabWidget.setTabPosition(tabPosition)
		return self.tabWidget

##	def _uglyHack_injectSplitter(self, pageLayout, objectName):
##		"""
##		Unbelievably ugly hack: Creating the splitter for right side panel here.
##		This makes no sense, but the whole pageLayout class just gives me nose bleeds,
##		so leave as is for now"""
##		self._splitter = \
##		    stfl.StatefulSplitter(pageLayout, objectName,
##		                              initialSize = (None, 100),
##		                              stretchFactor = [(0,1),(1,0)])
##
##		self._splitter.addWidget(self.tabWidget)
##		pageLayout.mainSplitter_contentRightLayout.addWidget(self._splitter)


def spacer(layout, width, height):
	spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
                                   QtGui.QSizePolicy.Minimum)
	layout.addItem(spacerItem)
	return spacerItem



class SearchIconButton(QtGui.QPushButton):


	def __init__(self, parent):
		super(SearchIconButton, self).__init__(parent)
		self.setMaximumWidth(16)
		self.setMaximumHeight(16)
		self.setFlat(True)
		self.setIcon(qicons.actions.search.getQIcon())
		self.menu = _UrlMenu(self)
		self.setMenu(self.menu)
		self.setStyleSheet("""
                QPushButton::menu-indicator {
		            image: url(:ice.png);
                    subcontrol-origin: padding;
                    subcontrol-position: right bottom;
                    left: 116px;
                }""")

class _UrlMenu(QtGui.QMenu):
	copyLink_all = QtCore.Signal()
	copyLink_selected = QtCore.Signal()
	pasteLink = QtCore.Signal()
	def __init__(self, parent):
		super(_UrlMenu, self).__init__(parent)
		qth.makeAction(self, 'Copy Link (all)',  lambda: self.copyLink_all.emit())
		qth.makeAction(self, 'Copy Link (selected)',  lambda: self.copyLink_selected.emit())
		qth.makeAction(self, 'Paste Link', lambda: self.pasteLink.emit())


if __name__=='__main__':
	import qshot.application
	class App(qshot.application.QshotApp):
		__id__ = ['qScripts','PageLayoutDemo']

	class SubTabs(QtGui.QTabWidget):
		def __init__(self, parent):
			super(SubTabs, self).__init__(parent)
			self.addTab(QtGui.QWidget(), 'x1')
			self.addTab(QtGui.QWidget(), 'y2')
			self.addTab(QtGui.QWidget(), 'z3')

	class Demo(QtGui.QMainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.setupUi()
			self.resize(250, 900)

		def setupUi(self):
			widget = PageLayout(None, App(),
			                    parentName = 'PageLayoutDemo',
			                    sidebar_width = 200,
			                    projectname = 'ViggoVaskerTissen',
			                    page_type = 'Shot',
			                    has_text_search = True,
			                    hasMainTabs=False)
			self.setCentralWidget(widget)

	qapp = QtGui.QApplication([])
	widget = Demo()
	widget.show()
	qapp.exec_()