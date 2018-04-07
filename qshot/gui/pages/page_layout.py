# -*- coding: utf-8-*-
__all__ = ['PageLayout', 'SearchIconButton', 'SidebarParentWidget']


import sys
import qshot
from qshot.loggers import get_logname, register_logger
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot.qt import Qt, QtGui, QtCore
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
from qshot.qt.widgets.stateful import StatefulSplitter
from qshot.qt.widgets.stateful2 import StatefulTabWidget
from qshot.gui.widgets.searchField import SearchField, omniShotSearch

_LOGNAME = get_logname(__file__)
DEPRECATE_SUBTAB_METHODS = True
_DEBUG_LABEL = False
_DEBUG_COLORS = False
_DEMO = False

if _DEBUG_COLORS:
	from qshot.qt.color import namedColors as nc
	_COLORS = {
		'colors': [nc.lavender, nc.khaki, nc.mint, nc.yellow_light, nc.blue_light,
				   nc.powder_blue, nc.cadet, nc.green_dark, nc.orchid_dark],
		'color_index': 0
	}
	def _debugColor(widget):
		if _COLORS['color_index'] > len(_COLORS['colors'])-1:
			_COLORS['color_index'] = 0
		color = [int(x*255) for x in _COLORS['colors'][_COLORS['color_index']]]
		widget.setStyleSheet('background-color: rgb(%s)' \
	                         % ','.join(map(str, color)))
		_COLORS['color_index'] += 1
else:
	_debugColor = lambda x: x

if _DEBUG_LABEL:
	from qshot.qt.widgets.misc import RotatedLabel


_GUI_DEFAULTS = {
    'mainSplitter': (None, 300), # grid/notes
    'centerSplitter': (None, None), # grid/subtabs
    'searchBoxSpace': (10, 0, 5, 0)
}

def WITH(x):
	return True


class _Widget(QtGui.QWidget):
	def __init__(self, parent,
	             objectName = '',
	             parentLayout = None,
	             margin = 0,
	             spacing = 0,
	             direction = ''):
		QtGui.QWidget.__init__(self, parent)
		assert objectName

		layout = None
		if direction in ('vertical', Qt.Vertical):
			layout = qtw.qVBoxLayout(self, objectName+'/VBoxLayout',
			                         margin=margin, spacing=spacing)
		elif direction in ('horizontal', Qt.Horizontal):
			layout =  qtw.qHBoxLayout(self, objectName+'/HBoxLayout',
			                          margin=margin, spacing=spacing)
		elif direction:
			raise qshot.ArgumentError("direction")

		if layout:
			self.setLayout(layout)
		if parentLayout is not None:
			parentLayout.addWidget(self)

	def __enter__(self):
		return self
	def __exit__(self, *x):
		pass


class PageLayout(_Widget):
	"""
	Builds the layout and default widgets in a Qshot page. This class has always
	been amazingly messy, but we're trying to clean it up. We *could* just use
	a ui file, but that would make future changes to support QDockWidgets hard
	to achieve.

	Note that if you set `page_layout._DEBUG_LABEL` to ``True```, ``PageLayout``
	adds groupBoxes around most widgets, which makes it easier to figure out
	what goes where.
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

		self.buildPageLayout()
		if not DEPRECATE_SUBTAB_METHODS:
			self._setup_subtabs()

	def __getitem__(self, key):
		return self.__dict__[key]


	def buildPageLayout(self):
		self.__debug('')

		if self._config['hasMainTabs']:
			# this is parented later, but we need it BEFORE building grids, in order
			# to hook up signals
			self.centerTabWidget = \
			    StatefulTabWidget(self, self.appx, self.objectName2018+'/centerTabWidget')
			self.centerTabWidget.setDocumentMode(True)

		with qtw2.HBoxLayout(self, 'mainPageLayout') as self.mainPageLayout:
			if _DEBUG_LABEL:
				self.mainPageLayout.addWidget(RotatedLabel('mainPageLayout'))
			self.sidebarParent = SidebarParentWidget(self, self._config['page_type'],
			                                         self._config['projectname'],
			                                         self._config['has_text_search'],
			                                         self._config['sidebar_width'],
			                                         self.objectName2018+'/SidebarParentWidget')
			_debugColor(self.sidebarParent)

			if _DEBUG_LABEL:
				x,y = _box(self, u'sidebarParent', self.mainPageLayout,
				           'vertical', tip = 'sidebarParent #3fga')
				y.addWidget(self.sidebarParent)
				x.setMaximumWidth(300)
			else:
				self.main_tabWidget = _Widget(self, objectName='main_tabWidget 23323')
				self.mainPageLayout.addWidget(self.sidebarParent)
				_debugColor(self.main_tabWidget)

		self._add_main_tabwidget()


	def _add_splitter_main_vertical(self):
		self.mainSplitter = StatefulSplitter(self, self.objectName2018+'/mainSplitter',
		                                     stretchFactor = [(0,1),(1,0)],
		                                     initialSize = _GUI_DEFAULTS['mainSplitter'],
		                                     collapse = True)
		_debugColor(self.mainSplitter)

		if _DEBUG_LABEL:
			_debugLabel(self.mainContentLayout, 'mainSplitter', 'vertical')
		else:
			self.mainSplitter.setContentsMargins(0,0,0,0)
		self.mainContentLayout.addWidget(self.mainSplitter)


	def _add_splitter_main_vertical__leftSplitter(self):
		self.mainSplitter_contentLeft, self.mainSplitter_contentLeftLayout = \
            _box(self, u'mainSplitter_contentLeft',
		         self.mainSplitter, 'horizontal')


	def _add_splitter_main_vertical__rightSplitter(self):
		self.mainSplitter_contentRight = \
		    _MainSplitterRight(self, APPX=None, objectName='mainSplitter_contentRight',
		                       direction='vertical')
		self.mainSplitter_contentRightLayout = self.mainSplitter_contentRight.layout()
		self.mainSplitter.addWidget(self.mainSplitter_contentRight)


	def _add_main_tabwidget(self):
		self.__debug('')
		self.mainContentWidget, self.mainContentLayout = \
		    _box(self, 'mainContent',  self.mainPageLayout, 'vertical')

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
						    StatefulSplitter(self,self.objectName2018+'/centerSplitter',
						                     initialSize = _GUI_DEFAULTS['centerSplitter'],
						                     stretchFactor = [(0,1),(1,0)])

						if WITH(self.centerSplitter):
							import qshot
							self.centerSplitter.setOrientation(Qt.Vertical)

							self.mainSplitter_contentLeftLayout.addWidget(self.centerSplitter)

							self.centerSplitter_topContentWidget, self.centerSplitter_topContentLayout = \
						        _box(self, u'centerSplitter_topContent',
							         self.centerSplitter)

							self.centerSplitter_bottomContentWidget, self.centerSplitter_bottomContentLayout = \
						        _box(self, u'centerSplitter_bottomContent',
							         self.centerSplitter)

							_spacer(self.mainSplitter_contentLeftLayout, 1, 10)


	if not DEPRECATE_SUBTAB_METHODS:
		def _setup_subtabs(self, cls=None):
			self.__debug('')
			if cls is None and self._classes.get('subtabs'):
				cls = self._classes['subtabs']
			if cls is not None:
				self._subtabs_widget = cls(self)
				self._add_subtabs(self._subtabs_widget)

		def _add_subtabs(self, widget_instance):
			# adds the subtabs widget to the layout
			self.__debug('')
			self.centerSplitter_bottomContentLayout.addWidget(widget_instance)

	def insertGrid(self, grid):
		if _DEMO:
##			self.grid_mainLayout = qtw2.VBoxLayout()
			with qtw2.VBoxLayout(parentLayout=self.centerSplitter_topContentLayout)\
			     as self.grid_mainLayout:
				b = qtw2.PushButton(self, 'GRID', minimumWidth=400, minimumHeight=200)
				if self._config['hasMainTabs']:
					self.centerSplitter_topContentLayout.addWidget(self.centerTabWidget)
					self.centerTabWidget.addTab(b, self._config['page_type']+' List')
		else:
			self.grid_mainLayout = grid.views.setupLayout(self)
			if _DEBUG_LABEL:
				self.grid_mainLayout.insertWidget(0, QtGui.QLabel('pageLayout.grid_mainLayout'))


			if self._config['hasMainTabs']:
				#self.centerTabWidget.setDocumentMode(True)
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
		if _DEMO:
			b = qtw2.PushButton(self, 'TOOLBAR', minimumWidth=400, fixedHeight=40)
			self.grid_mainLayout.insertWidget(0, b)
		elif _DEBUG_LABEL:
			self.grid_mainLayout.insertWidget(1, toolbar)
		else:
			self.grid_mainLayout.insertWidget(0, toolbar)

	def insertDetailsTab(self, widget, label, icon):
		self.centerTabWidget.addTab(widget, label)
		if icon:
			self.centerTabWidget.setTabIcon(1, icon)
		if 'maya' in sys.executable.lower():
			widget.hide()

	def insertSubTabs(self, tabWidget):
		if _DEMO:
			tabWidget = qtw2.PushButton(self, 'SUBTABS', minimumHeight=400)
		self.centerSplitter_bottomContentLayout.addWidget(tabWidget)

	def insertSidePanel(self, panel):
		if _DEMO:
			panel = qtw2.PushButton(self, 'SUBTABS', minimumWidth=400)
		lay = self
		lay.mainSplitter_contentRightLayout.setContentsMargins(5,0,0,0) # ltrb

		from qshot.qt.widgets.stateful import StatefulSplitter
		rightSplitter = StatefulSplitter(lay, lay.objectName()+'/splitter_center',
	                                     initialSize = (None, 100))
		lay.mainSplitter_right_horSplitter = rightSplitter

		rightSplitter.addWidget(panel)
		lay.mainSplitter_contentRightLayout.addWidget(rightSplitter)



def _box(parent, objectName, parentLayout, direction='vertical', tip='', _debug=_DEBUG_LABEL):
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
		layout = (QtGui.QHBoxLayout(widget) if direction == 'horizontal'
		          else QtGui.QVBoxLayout(widget))
		layout.setContentsMargins(10,10,10,10)
		widget.setLayout(layout)
		return widget, layout
	else:
		widget = _Widget(parent, objectName, parentLayout,
		                 margin=0, direction=direction)

	_debugColor(widget)

	layout = widget.layout()
	if tip:
		qshot.RAISE_HELL('tip')
	return widget, layout


def _debugLabel(parentLayout, text, direction='horizontal'):
	if not _DEBUG_LABEL:
		return
	arrow = u'→' if direction=='vertical' else u'↓'
	if direction=='vertical':
		lab = QtGui.QLabel(text+arrow)
		lab.setMaximumHeight(20)
		lab.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		parentLayout.addWidget(lab)
	else:
		lab = RotatedLabel(text)
		parentLayout.addWidget(lab)
		lab.setStyleSheet('background-color:darkgrey; color:black')
	return lab


class SidebarParentWidget(_Widget):
	__debug = register_logger(_LOGNAME+'.SidebarParentWidget').debug

	def __init__(self, parent, page_type, projectname, has_text_search, sidebar_width, objectName):
		self.__debug('')
		super(SidebarParentWidget, self).__init__(parent, objectName=objectName)
		self.setObjectName('SidebarParentWidget')

		self.setMinimumWidth(sidebar_width)
		self.setMaximumWidth(sidebar_width)

		self.sidebarWidgetMainLayout = qtw2.VBoxLayout(self, 'SidebarParentWidget.main_layout')
		_debugColor(self)

		if WITH(self.sidebarWidgetMainLayout):
			self.setLayout(self.sidebarWidgetMainLayout)
			# removed a shitbunch from here - tab stuff, i think

		self.sidebar_tab, self._sidebar_layout = \
		    _box(self, 'sidebar_tab', self.sidebarWidgetMainLayout)
		if _DEBUG_LABEL:
			self.sidebar_tab.setMaximumWidth(250)

		# search lineEdit
		self.search_frame, self.search_layout = \
            _box(self, 'search_frame', self._sidebar_layout, 'horizontal')

		# add a little space under search line to line up with grid
		## self.search_layout.setContentsMargins(20, 0, 40, 0) # ltrb

		# _spacer that controls the padding of the search icon button
		_spacer(self.search_layout, 5, 35)

		if WITH(self.search_layout):
			if not _DEBUG_LABEL:
				self.search_layout.setContentsMargins(*_GUI_DEFAULTS['searchBoxSpace']) # searchField area

			# HACK $$af212: The search lineEdit and button are built by
			# page_layout.SidebarParentWidget, but then they're connected to the sidebar by
			# entity_page._build_sidebar()
			self.searchButton_UGLY = SearchIconButton(self)

			self.search_layout.addWidget(self.searchButton_UGLY)
			_spacer(self.search_layout, 1, 15)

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

		# deprecating auto search with delay - fow now, anyway
		##if CONFIG.debug2.text_search_delay is not None:
		##	delay = cnf['textsearch_delay']
		##	self.search_lineedit_UGLY.setDelay(
		##	    delay.get(prj, delay['default']))
		##	minLength = cnf['textsearch_minimumLength']
		##	self.search_lineedit_UGLY.setMinimumLength(
		##	    minLength.get(prj, minLength['default']))

		self.search_lineedit_UGLY.setPlaceholderText('Search (Control-F)')

		if not has_text_search:
			self.search_lineedit_UGLY.setDisabled(True)



class _MainSplitterRight(_Widget):
	def __init__(self, parent, APPX, objectName, direction):
		super(_MainSplitterRight, self).__init__(parent, objectName)
		#self.appx = qshot.core.connect_to_app2(self, APPX, '_MainSplitterRight')

		self._stuff = {}
		self.setObjectName(objectName)
		if direction == 'vertical':
			layout = self._stuff['_mainLayout'] = qtw2.VBoxLayout(self, objectName)
		else:
			layout = self._stuff['_mainLayout']  = qtw2.HBoxLayout(self, objectName)
		self.setLayout(self._stuff['_mainLayout'])

		if _DEBUG_LABEL:
			self.setStyleSheet('border: 1px solid darkblue;')
			layout.setContentsMargins(5,5,5,5)
			_debugLabel(layout, objectName, direction)
		else:
			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)


class SearchIconButton(QtGui.QPushButton):
	class _UrlMenu(QtGui.QMenu):
		copyLink_all = QtCore.Signal()
		copyLink_selected = QtCore.Signal()
		pasteLink = QtCore.Signal()
		def __init__(self, parent):
			super(SearchIconButton._UrlMenu, self).__init__(parent)
			qth.makeAction(self, 'Copy Link (all)',  lambda: self.copyLink_all.emit())
			qth.makeAction(self, 'Copy Link (selected)',  lambda: self.copyLink_selected.emit())
			qth.makeAction(self, 'Paste Link', lambda: self.pasteLink.emit())

	def __init__(self, parent):
		super(SearchIconButton, self).__init__(parent)
		self.setMaximumWidth(16)
		self.setMaximumHeight(16)
		self.setFlat(True)
		self.setIcon(qicons.actions.search.getQIcon())
		self.menu = self._UrlMenu(self)
		self.setMenu(self.menu)
		self.setStyleSheet("""
                QPushButton::menu-indicator {
		            image: url(:ice.png);
                    subcontrol-origin: padding;
                    subcontrol-position: right bottom;
                    left: 116px;
                }""")




def _spacer(layout, width, height):
	spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
                                   QtGui.QSizePolicy.Minimum)
	layout.addItem(spacerItem)
	return spacerItem


def _demo():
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
			self.pageLayout = PageLayout(None, App(),
			                             objectName2018 = 'PageLayoutDemo',
			                             sidebar_width = 200,
			                             projectname = 'ViggoVaskerTissen',
			                             page_type = 'Shot',
			                             has_text_search = True,
			                             hasMainTabs=True)
			self.setCentralWidget(self.pageLayout)

	qapp = QtGui.QApplication([])
	widget = Demo()
	pageLayout = widget.pageLayout
	pageLayout.insertGrid(None)
	pageLayout.insertToolbar(None)
	pageLayout.insertSubTabs(None)
	pageLayout.insertSidePanel(None)
	pageLayout.insertDetailsTab(QtGui.QPushButton('sldklskdlskd'), 'lklskdslkdlskd', None)
	qth.addWidgetToolTips(widget)
	widget.show()
	pageLayout.mainSplitter_contentLeft
	qapp.exec_()


if __name__=='__main__':
	_DEMO = True
	_demo()