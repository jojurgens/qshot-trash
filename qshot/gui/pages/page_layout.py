# -*- coding: utf-8-*-
"""
The `entity_page_gui.py` and `page_layout.py` scripts build the whole page
layout, with sidebars and panels below and to the right. They are an
absolute horror, with stupid hacks piled on top of each other over a
period of 10 years or more. Rewriting it would be an absolute nightmare,
so we probably never will - unless we change the whole layout to using ui files
(which would be a hundred times easier to deal with). Sorry about this.
"""

__all__ = ['PageLayout', 'SearchIconButton', 'SidebarParentWidget']

import sys
from qshot import TYPE_CHECKING

import qshot
from qshot import loggers as loggers
import qshot.config as CONFIG
from qshot.qt import Qt, QtGui
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2

from qshot.qt.widgets.stateful import StatefulSplitter
from qshot.qt.widgets.stateful2 import StatefulSplitter as StatefulSplitter2
from qshot.qt.widgets.stateful2 import StatefulTabWidget
from qshot.qsix import map2
if TYPE_CHECKING:
	import qshot.core.application
	import qshot.application
	import 	qshot.gui.pages.entity_page_gui

_NEW_SPLITTER = True
_DEBUG_LABEL = False
_DEBUG_COLORS = False
_DEMO = False

# This decides space between PageSet tab and contents - usually the sidebar
# (with the search box being the first visible widget) and whatev

_TOP_SPACE = 0 #100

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
	                         % ','.join(map2(str, color)))
		_COLORS['color_index'] += 1
else:
	_debugColor = lambda x: x

if _DEBUG_LABEL:
	from qshot.qt.widgets.misc import RotatedLabel


_GUI_DEFAULTS = {
    'mainSplitter': (None, 300), # grid/notes
    'centerSplitter': (None, None), # grid/subtabs
    'searchBoxSpace': (10, 0, 21, 0)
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
			raise qshot.exc.ArgumentError("direction")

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
	_log = loggers.getLogger(__name__+'.PageLayout')

	def __init__(self,
	             parent,	                         # type: qshot.gui.pages._stuff.EntityPage_mainWidget
	             APPX,                               # type: qshot.core.application.Application | qshot.application.QshotApp
	             classes = None,                     # type: dict | None
	             objectName2018 = '',
	             projectname = '',
	             page_type = '',
	             has_text_search = False,
	             sidebar_width = None,               # type: int | None
	             hasMainTabs = False,
	              mainTabs2023 = None                # type: list[tuple(str, dict)] | None
	             ):
		assert isinstance(hasMainTabs, bool), TypeError('hasMainTabs')
		super(PageLayout, self).__init__(parent, 'PageLayout')
		self._log.debug('Build PageLayout')

		self.appx = qshot.core.connect_to_app2(self, APPX, 'PageLayout')
		qshot.qt.setStrictObjectName(self, objectName2018)
		_debugColor(self)

		self.DICT = self.__dict__
		self._config = {
		    'projectname': projectname,
		    'page_type': page_type,
		    'has_text_search': has_text_search,
		    'sidebar_width': sidebar_width,
		    'hasMainTabs': hasMainTabs,
		    'mainTabs2023': mainTabs2023
		}

		if not hasattr(self, '_classes'):
			if hasattr(self.__class__, '__classes__'):
				self._classes = self.__class__.__classes__.copy()
			else:
				self._classes = {}
		if classes:
			self._classes.update(classes)

		self._buildPageLayout()

	def __getitem__(self, key):
		return self.__dict__[key]

	def _buildPageLayout(self):
		self._log.debug('')
		# Doing some butt ugy refactor of this horrible mainTabs/tabDetails poop

		if self._config['hasMainTabs'] or self._config['mainTabs2023']:
			# Add the shotlist/shot deatils tabwidget.
			# This is parented later, but we need it BEFORE building grids,
			# in order to hook up signals (how silly)
			qshot._debughelpers.DETAIL_PANEL = 'Build centerTabWidget'
			self.centerTabWidget = \
			    StatefulTabWidget(self, self.appx,
								  self.objectName() + '/centerTabWidget',
								  parentSplitter = None)
			self.centerTabWidget.setDocumentMode(True)

		with qtw2.HBoxLayout(self, objectName='mainPageLayout') as self.mainPageLayout:
			if _DEBUG_LABEL:
				self.mainPageLayout.addWidget(RotatedLabel('mainPageLayout'))
			self.sidebarParent = SidebarParentWidget(self, self._config['page_type'],
			                                         self._config['projectname'],
			                                         self._config['has_text_search'],
			                                         self._config['sidebar_width'],
			                                         self.objectName() + '/SidebarParentWidget')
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
		self._addMainTabwidget()

		# We have some floating widget that covers up the SearchField in the sidebar.
		# Stll haven't found it, so just try to raise the SidebarParentWidget to avoid this problem
		self.sidebarParent.raise_()

	def _addSplitter_mainVertical(self):
		if _NEW_SPLITTER:
			self.mainSplitter = StatefulSplitter2(self, self.appx,
												  self.objectName()+'/mainSplitter',
												  stretchFactor = [(0, 1), (1, 0)],
												  initialSize = _GUI_DEFAULTS['mainSplitter'],
												  #collapse = True
												  )
		else:
			self.mainSplitter = StatefulSplitter(self, self.objectName()+'/mainSplitter',
												 stretchFactor = [(0,1),(1,0)],
												 initialSize = _GUI_DEFAULTS['mainSplitter'],
												 collapse = True)
		_debugColor(self.mainSplitter)

		if _DEBUG_LABEL:
			_debugLabel(self.mainContentLayout, 'mainSplitter', 'vertical')
		else:
			self.mainSplitter.setContentsMargins(0,0,0,0)
		self.mainContentLayout.addWidget(self.mainSplitter)

	def _addSplitter_mainVertical_leftSplitter(self):
		self.mainSplitter_contentLeft, self.mainSplitter_contentLeftLayout = \
            _box(self, u'mainSplitter_contentLeft',
		         self.mainSplitter, 'horizontal')

	def _addSplitter_mainVertical_rightSplitter(self):
		self.mainSplitter_contentRight = \
		    _MainSplitterRight(self, APPX=None, objectName='mainSplitter_contentRight',
		                       direction='vertical')
		self.mainSplitter_contentRightLayout = self.mainSplitter_contentRight.layout()
		self.mainSplitter.addWidget(self.mainSplitter_contentRight)

	def _addMainTabwidget(self):
		self._log.debug('')
		self.mainContentWidget, self.mainContentLayout = \
		    _box(self, 'mainContent',  self.mainPageLayout, 'horizontal')

		if WITH(self.mainContentLayout):
			# space above grid and notes; not sidebar
			if not _DEBUG_LABEL:
				self.mainContentLayout.setContentsMargins(10, 0, 0, 0)# ltrb

			self._addSplitter_mainVertical()

			if WITH(self.mainSplitter):
				self._addSplitter_mainVertical_leftSplitter()
				if getattr(qshot, 'RV_REVIEW', None):
					from qshot.apps.review import review_ui
					widget = self.reviewWidget = QtGui.QWidget()
					widget.ui = review_ui.Ui_Form()
					widget.ui.setupUi(widget)
					self.mainSplitter.addWidget(widget)
				self._addSplitter_mainVertical_rightSplitter()

				if WITH(self.mainSplitter_contentLeft):
					if WITH(self.mainSplitter_contentLeftLayout):
						self.mainSplitter_contentLeftLayout.setSpacing(10)
						self.mainSplitter_contentLeft.setLayout(self.mainSplitter_contentLeftLayout)

						# centerSplitter contains the upper grid and the lower subtabs
						if _NEW_SPLITTER:
							self.centerSplitter = \
								StatefulSplitter2(self, self.appx,
												  self.objectName()+'/centerSplitter',
												  stretchFactor = [(0,1),(1,0)],
												  initialSize = _GUI_DEFAULTS['centerSplitter'],
												  #collapse = True,
												  orientation = Qt.Vertical
												  )
						else:
							self.centerSplitter = \
								StatefulSplitter(self, self.objectName()+'/centerSplitter',
												 initialSize = _GUI_DEFAULTS['centerSplitter'],
												 stretchFactor = [(0,1),(1,0)])

						if WITH(self.centerSplitter):
							if _DEBUG_LABEL:
								_debugLabel(self.mainSplitter_contentLeftLayout,
											'centerSplitter', 'horizontal')
							self.mainSplitter_contentLeftLayout.addWidget(self.centerSplitter)

							self.centerSplitter_topContentWidget, self.centerSplitter_topContentLayout = \
						        _box(self, u'centerSplitter_topContent',
							         self.centerSplitter)

							self.centerSplitter_bottomContentWidget, self.centerSplitter_bottomContentLayout = \
						        _box(self, u'centerSplitter_bottomContent',
							         self.centerSplitter)

							_spacer(self.mainSplitter_contentLeftLayout, 1, 10)

	def insertGrid(self, grid):
		self.grid_mainLayout = grid.viewManager.setupLayout(self)
		if _DEBUG_LABEL:
			self.grid_mainLayout.insertWidget(0, QtGui.QLabel('pageLayout.grid_mainLayout'))

		if self._config['mainTabs2023']:
			qshot._debughelpers.DETAIL_PANEL = 'Insert main tab'
			firstTab = self._config['mainTabs2023'][0]
			self.centerSplitter_topContentLayout.addWidget(self.centerTabWidget)

			gridWidget = _Widget(self, 'gridWidget')
			gridWidget.setLayout(self.grid_mainLayout)
			self.centerTabWidget.addTab(gridWidget, firstTab['label'])
			self.centerTabWidget.setTabIcon(0, firstTab['icon'])
			# space below tabBar
			if not _DEBUG_LABEL:
				# space below tabBar
				gridWidget.setContentsMargins(5, 10, 5, 0)

		elif self._config['hasMainTabs']:
			# old poop style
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
			self.grid_mainLayout.insertWidget(1, b)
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
		#if _DEMO:
		#	tabWidget = qtw2.PushButton(self, 'SUBTABS', minimumHeight=400)
		self.centerSplitter_bottomContentLayout.addWidget(tabWidget)

	def insertSidePanel(self, panel):
		self.mainSplitter_contentRightLayout.setContentsMargins(5,0,0,0) # ltrb

		# There used to be a splitter here, but not quite sure what it was meant for
		# No, wait, something goes wrong without it!
		# or maybe not...

		# ho hey
		"""
		if _NEW_SPLITTER:
			rightSplitter = StatefulSplitter2(self, self.appx,
											  self.objectName()+'/splitter_center',
											  initialSize = (None, 100),
											  collapse = True)
		else:
			rightSplitter = StatefulSplitter(lay, self.objectName()+'/splitter_center',
											 initialSize = (None, 100))
		self.mainSplitter_right_horSplitter = rightSplitter

		if _DEBUG_LABEL or _SPLITTER_LABELS:
			_debugLabel(self.mainSplitter_contentRightLayout,
						'splitter_center', 'vertical')

		rightSplitter.addWidget(panel)
		self.mainSplitter_contentRightLayout.addWidget(panel)
		"""
		self.mainSplitter_contentRightLayout.addWidget(panel)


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
		widget.setToolTip(tip)
	return widget, layout


def _debugLabel(parentLayout, text, direction='horizontal'):
	arrow = u'→' if direction=='vertical' else u'↓'
	if direction=='horizontal':
		lab = QtGui.QLabel(text+arrow)
		lab.setMaximumHeight(20)
		lab.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
		parentLayout.addWidget(lab)
	else:
		lab = RotatedLabel(text)
		parentLayout.addWidget(lab)
		#lab.setStyleSheet('background-color:yellow; color:blue')
	return lab


class SidebarParentWidget(_Widget):
	_log = loggers.getLogger(__name__+'.SidebarParentWidget')

	def __init__(self, parent, page_type, projectname, has_text_search, sidebar_width, objectName):
		self._log.debug('')
		super(SidebarParentWidget, self).__init__(parent, objectName=objectName)
		qshot.qt.setStrictObjectName(self, objectName)

		self.setMinimumWidth(sidebar_width)
		self.setMaximumWidth(sidebar_width)

		self.sidebarWidgetMainLayout = \
		    qtw2.VBoxLayout(self, objectName='SidebarParentWidget.main_layout')
		self.setLayout(self.sidebarWidgetMainLayout)
		_debugColor(self)

		self.sidebar_tab, self._sidebar_layout = \
		    _box(self, 'sidebar_tab', self.sidebarWidgetMainLayout)
		if _DEBUG_LABEL:
			self.sidebar_tab.setMaximumWidth(250)
		self.sidebar_tab.setContentsMargins(0,0,0,0)
		self._sidebar_layout.setContentsMargins(0,0,0,0)

		self.search_frame, self.search_layout = \
            _box(self, 'search_frame', self._sidebar_layout, 'horizontal')

		if WITH(self.search_layout):
			if not _DEBUG_LABEL:
				self.search_layout.setContentsMargins(
				    *_GUI_DEFAULTS['searchBoxSpace']) # search lineEdit area

			# HACK $$af212: The search lineEdit and button are built by
			# page_layout.SidebarParentWidget, but then they're connected to the sidebar by
			# EntityPage_Gui._buildSideBar()
			b = qtw2.PushButton(parent,
								maximumSize = (16, 16),
								flat = True,
								parentLayout = self.search_layout,
								objectName = self.objectName()+'/SearchButton',
								icon = qicons.actions.search.QIcon)
			self.searchButton_UGLY = b
			_spacer(self.search_layout, 6, 1)

			self._buildSearchField(page_type, projectname, has_text_search)
			self.search_layout.addWidget(self.search_lineedit_UGLY)

		self.sidebar_tab.setContentsMargins(0, _TOP_SPACE, 0, 0) # ltrb


	def _buildSearchField(self, page_type, projectname, has_text_search):
		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SidebarParentWidget, but then they're connected to the sidebar by
		# EntityPage_Gui._buildSideBar()
		prj = projectname
		##if page_type in ('Shot', 'Asset') and omnibar_shotsearch:
		##	from qshot.qt.omnibar import entitybar
		##	w = entitybar.buildEntityBar(self, page_type, projectname,
		##	                             showSearchIcon=False)
		##	self.search_lineedit_UGLY = w
		##else:
		from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
		self.search_lineedit_UGLY = FunkyLineEdit(self)

		self.search_lineedit_UGLY.setPlaceholderText('Search (Control-F)')
		self.search_lineedit_UGLY.setObjectName(self.objectName()+'/search_lineedit_UGLY')

		if not has_text_search:
			self.search_lineedit_UGLY.hide()



class _MainSplitterRight(_Widget):
	def __init__(self, parent, APPX, objectName, direction):
		super(_MainSplitterRight, self).__init__(parent, objectName)
		#self.appx = qshot.core.connect_to_app2(self, APPX, '_MainSplitterRight')

		self._stuff = {}
		self.setObjectName(objectName)

		if direction == 'vertical':
			layout = qtw2.VBoxLayout(self, objectName=objectName+'/_mainLayout')
		else:
			layout = qtw2.HBoxLayout(self, objectName=objectName+'/_mainLayout')
		self.setLayout(layout)

		if _DEBUG_LABEL:
			self.setStyleSheet('border: 1px solid darkblue;')
			layout.setContentsMargins(5,5,5,5)
			_debugLabel(layout, objectName, direction)
		else:
			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)
		self._stuff['_mainLayout'] = layout


def _spacer(layout, width, height):
	spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
                                   QtGui.QSizePolicy.Minimum)
	layout.addItem(spacerItem)
	return spacerItem


def _demo():
	import qshot.application
	app = qshot.application.QshotApp(id_2018=['qshot-demo','PageLayoutDemo'])

	qapp = QtGui.QApplication([])

	class StatusBar(QtGui.QStatusBar):
		pass

	class Demo(QtGui.QMainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.setupUi()
			self.resize(250, 900)
			self.setMouseTracking(True)

		def setupUi(self):
			self.pageLayout = PageLayout(None, app,
										 objectName2018 = 'PageLayoutDemo',
										 sidebar_width = 200,
										 projectname = 'ViggoVaskerTissen',
										 page_type = 'Shot',
										 has_text_search = True,
										 hasMainTabs=True)
			self.setCentralWidget(self.pageLayout)

	class FakeGrid(QtGui.QWidget):
		def setupLayout(self, parent):
			self.mainLayout = QtGui.QVBoxLayout()
			self.mainLayout.setContentsMargins(0, 0, 0, 0) # left top right bottom
			self.mainLayout.setSpacing(6)
			self.mainLayout.addWidget(QtGui.QPushButton('Grid ToolBar/View'))
			return self.mainLayout
	fakeGrid = FakeGrid()
	fakeGrid.viewManager = fakeGrid

	window = Demo()

	#menuBar = QtGui.QMenuBar(window)
	#from qshot.gui.pages.entity_page_gui import PageDebugMenu
	#debugMenu = PageDebugMenu(window, window)
	#menuBar.addAction(debugMenu.menuAction())
	#window.setMenuBar(menuBar)

	pageLayout = window.pageLayout
	pageLayout.insertGrid(fakeGrid)
	pageLayout.insertToolbar(None)

	def _makeTabWidget(name, splitter):
		tabw = StatefulTabWidget(window, app, name, splitter)
		tabw.addTab(qtw2.PushButton('Tab 1', objectName='demoButton1'),#, minimumSize=(333,333)),
					'  Tab 1  ')
		tabw.addTab(qtw2.PushButton('Tab 2', objectName='demoButton2'),#, minimumSize=(333,333)),
					'  Tab 2  ')
		tabw.addTab(qtw2.PushButton('Tab 3', objectName='demoButton3'),#, minimumSize=(333,333)),
					'  Tab 3  ')
		return tabw

	bottomTabs = _makeTabWidget('bottomTabs', pageLayout.centerSplitter)
	pageLayout.insertSubTabs(bottomTabs)

	sideTabs = _makeTabWidget('sideTabs', pageLayout.mainSplitter)
	sideTabs.setTabPosition(QtGui.QTabWidget.East)
	pageLayout.insertSidePanel(sideTabs)

	pageLayout.insertDetailsTab(QtGui.QPushButton('StrutseVagina'),
								'Details tab', None)

	qth.addWidgetToolTips(window)

	from  qshot.qt.style import applyQshotStyle
	applyQshotStyle()

	window.show()
	#qapp.installEventFilter(widget)
	qapp.exec_()


if __name__=='__main__':
	_DEMO = True
	_DEBUG_LABEL = False # kind'a broken
	_DEBUG_COLORS = False
	from qshot.qt.widgets.misc import RotatedLabel
	_demo()