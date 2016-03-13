# -*- coding: utf-8-*-
import sys
import qshot
from qshot.qt import Qt, QtGui, QtCore
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.configg.colors.dark_stylesheet as dark_stylesheet
import qshot.qt.widgets.stateful as stateful
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot.gui.widgets.searchField import SearchField, omniShotSearch
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
_MAINTAB_DOCUMENTMODE = True
TIP = CONFIG._set_tooltip

_DEBUG = False
_DEBUG_COLORS = False

import qshot.qt.color as c
_COLORS = {
    'colors': [c.blue, c.dodger_blue, c.beige, c.blue_medium, c.brown_ochre,
		       c.burnt_sienna, c.cadet, c.green_dark, c.orchid_dark],
	'color_index': 0
}
SPACE_ABOVE = 10
if _DEBUG:
	from qshot.qt.widgets.misc import RotatedLabel

SPACE_AROUND_SEARCHBOX = 10, 0, 5, 0

class _QtBase(object):
	def __init__(self, parent=None,
	             objectName='',
	             parentLayout=None,
	             margin=0, spacing=0):
		super(_QtBase, self).__init__(parent)
		if isinstance(parentLayout, basestring):
			raise TypeError('parentLayout - expected Qt layout; got string')
		if objectName and not isinstance(objectName, basestring):
			raise TypeError('objectName')
		self.DICT = self.__dict__
		self._parent = parent
		self._parentLayout = parentLayout
		if parentLayout:
			parentLayout.addWidget(self)

		self.setObjectName(objectName)
		if not objectName:
			objectName # breakpoint
		if _DEBUG:
			self.setContentsMargins(2,2,2,2)
		else:
			if hasattr(self, 'setMargin'):
				self.setMargin(0)
			if hasattr(self, 'setSpacing'):
				self.setSpacing(0)
			self.setContentsMargins(0,0,0,0)

	def __repr__(self):
		rep = super(_QtBase, self).__repr__()
		return "%s '%s' at %s>" % (rep.split(' ')[0],
		                           self.objectName(),
		                           hex(id(self)).upper().replace('X', 'x'))


class qHBoxLayout(_QtBase, QtGui.QHBoxLayout):
	pass

class qVBoxLayout(_QtBase, QtGui.QVBoxLayout):
	pass

class qWidget(_QtBase, QtGui.QWidget):
	def __init__(self, parent, *args, **kwargs):
		super(qWidget, self).__init__(parent, *args, **kwargs)
##		self.setMouseTracking(True)

##	def enterEvent(self,event):
##		self.setStyleSheet('border: solid 1px yellow')
##		QtGui.QToolTip.showText(QtGui.QCursor.pos(), self.objectName(), self)
##		super(qWidget, self).enterEvent(event)
##	def leaveEvent(self, event):
##		super(qWidget, self).leaveEvent(event)
##		#self.repaint()
##		self.setStyleSheet('')

##	def paintEvent(self, event):
##		if self.underMouse():
##			painter = QtGui.QPainter(self)
##			#painter.save()
##			r = self.rect()
##			rr = QtCore.QRect(r.x()-1, r.y()-1, r.width()-1, r.height()-1)
##			#painter.fillRect(r, QtGui.QColor('orange'))
##			#painter.drawRect(rr)
##			painter.drawText(r.x(), r.y(), self.parent().objectName())
##			#painter.restore()
##		else:
##			super(qWidget, self).paintEvent(event)

	def spacer(self, layout, width, height):
		spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
	                                   QtGui.QSizePolicy.Minimum)
		layout.addItem(spacerItem)
		return spacerItem



def makeWidget(class_, parent, name, parentLayout=None, tip=''):
	widget = class_(parent)
	widget.setObjectName(name)
	if parentLayout:
		parentLayout.addWidget(layout)
	if tip:
		TIP(widget, tip)
	return widget


class qTabWidget(_QtBase, QtGui.QTabWidget):
	pass
class qGroupBox(_QtBase, QtGui.QGroupBox):
	pass
class _StatefulSplitter(stateful.StatefulSplitter):
	def __enter__(self, *args): return self
	def __exit__(self, *args): return self

def WITH(x):
	return True

def __MAIN_CLASS_COMES_NOW():pass

class PageLayout(qWidget):
	__debug = register_logger(_LOGNAME+'.PageLayout').debug

	def __init__(self, parent, config_page, classes=None, page=None, MEGA=None):
		super(PageLayout, self).__init__(parent, '38938 PageLayout')
		self.__debug('')
		self.APP = MEGA
		if qshot.MEGA and not MEGA:
			raise RuntimeError('MEGA')
		if not qshot.MEGA and MEGA:
			raise RuntimeError('MEGA')

		if _DEBUG_COLORS:
			color = [int(x*255) for x in _COLORS['colors'][0]]
			self.setStyleSheet('background-color: rgb(%s)' \
				                % ','.join(map(str, color)))
			_COLORS['color_index'] = 1

		self.DICT = self.__dict__

		if not hasattr(self, '_classes'):
			if hasattr(self.__class__, '__classes__'):
				self._classes = self.__class__.__classes__.copy()
			else:
				self._classes = {}

		if classes:
			self._classes.update(classes)

		self.config_page = config_page
		self.page = page

		self.build()
		self._setup_subtabs()

	def __getitem__(self, key):
		return self.__dict__[key]


	def build(self):
		self.__debug('')
		self.mainPageLayout = qHBoxLayout(self, 'mainPageLayout')#.mainPageLayout


		if self.page.GUI.hasMainTabs():
			# this is parented later, but we need it BEFORE building grids, in order
			# to hook up signals
			self.centerTabWidget = ShitTab(self, self.config_page['name']+'/centerTabWidget')
			#self.centerTabWidget.setDocumentMode(True)
		if WITH(self.mainPageLayout):
			if _DEBUG:
				self.mainPageLayout.addWidget(RotatedLabel('mainPageLayout'))

			self.sidebar_widget = SidebarWidget(self, self.config_page,
			                                    self.config_page['name']+'/SidebarWidget')
			TIP(self.sidebar_widget, 'sidebar_widget #7182 - parent: mainPageLayout')
			if CONFIG.IS_MAYA:
				self.sidebar_widget.hide()

			if _DEBUG:
				x,y = _silly_frame(self, u'SidebarWidget',
                             self.mainPageLayout,
                             'vertical',
                             tip = 'fake nigger')
				y.addWidget(self.sidebar_widget)
			else:
				self.main_tabWidget = qWidget(self, objectName='main_tabWidget 23323')
				self.mainPageLayout.addWidget(self.sidebar_widget)

		self._add_main_tabwidget()

	def _add_splitter_main_vertical(self):
		self.splitter_main_vertical = \
		    _StatefulSplitter(self, self.config_page['name']+'/splitter_mainx',
		                      stretchFactor = [(0,1),(1,0)],
		                      initialSize = (None, 100),
		                      collapse = True)
		if _DEBUG:
			#fakeLayout = QtGui.QVBoxLayout()
			lab = QtGui.QLabel('splitter_main_vertical')
			lab.setMaximumHeight(20)
			lab.setStyleSheet('background-color:darkgrey; color:black')
			lab.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Fixed)
			#fakeLayout.a
			##self.mainContentLayout.addLayout(fakeLayout)
			self.mainContentLayout.addWidget(lab)
		else:
			self.splitter_main_vertical.setContentsMargins(0,0,0,0)
		self.mainContentLayout.addWidget(self.splitter_main_vertical)
		TIP(self.splitter_main_vertical, 'splitter_main_vertical #9341 parent:')


	def _add_splitter_main_vertical__leftSplitter(self):
		self.mainSplitter_leftWidget, self.mainSplitter_leftLayout = \
            _silly_frame(self, u'mainSplitter_left',
                         self.splitter_main_vertical, 'horizontal',
                         tip='mainSplitter_left #347 - child of splitter_main_vertical')


	def _add_splitter_main_vertical__rightSplitter(self):

		self.mainSplitter_rightWidget = Panel(self, 'mainSplitter_right', 'vertical',
		                                      'mainSplitter_right #384 parent: splitter_main_vertical',
		                                      self.APP)
		self.mainSplitter_rightLayout = self.mainSplitter_rightWidget.layout()
		self.splitter_main_vertical.addWidget(self.mainSplitter_rightWidget)
##		self.mainSplitter_rightWidget, self.mainSplitter_rightLayout = \
##            _silly_frame(self, u'mainSplitter_right',
##		                 self.splitter_main_vertical,
##		                 'vertical',
##		                 _debug = True,
##		                 tip = 'mainSplitter_right #384 parent: splitter_main_vertical')
		#self.mainSplitter_rightLayout.setContentsMargins(5,0,0,0) # ltrb
		# space above NotePanel
##		if self.page.GUI.hasMainTabs():
##			self.mainSplitter_rightLayout.addItem(QtGui.QSpacerItem(1, 30,
##		                                                 QtGui.QSizePolicy.Fixed,
##		                                                 QtGui.QSizePolicy.Fixed))


	def _add_main_tabwidget(self):
		self.__debug('')
		self.mainContentWidget, self.mainContentLayout = \
		    _silly_frame(self, 'mainContent',  self.mainPageLayout, 'vertical',
		                 tip='mainContentWidget #9210 - parent: mainPageLayout')

		if WITH(self.mainContentLayout):
			# space above grid and notes; not sidebar
			if not _DEBUG:
				self.mainContentLayout.setContentsMargins(10, 0, 0, 0)# ltrb

			self._add_splitter_main_vertical()
			if WITH(self.splitter_main_vertical):

				self._add_splitter_main_vertical__leftSplitter()
				self._add_splitter_main_vertical__rightSplitter()

				if WITH(self.mainSplitter_leftWidget):
					if WITH(self.mainSplitter_leftLayout):
						self.mainSplitter_leftLayout.setSpacing(10)
						self.mainSplitter_leftWidget.setLayout(self.mainSplitter_leftLayout)

						# splitter_center contains the upper grid and the lower subtabs
						self.centerSplitter = _StatefulSplitter(self,
					                                            self.config_page['name']+'/splitter_center',
					                                            initialSize = (None, 100),
					                                            stretchFactor = [(0,1),(1,0)])
						TIP(self.centerSplitter, 'centerSplitter')

						if WITH(self.centerSplitter):
							import qshot
							#if 'rv' in qshot.EXECUTABLE:
							#	self.centerSplitter.setOrientation(Qt.Horizontal)
							#else:
							self.centerSplitter.setOrientation(Qt.Vertical)

							self.mainSplitter_leftLayout.addWidget(self.centerSplitter)

							self.centerSplitter_topWidget, self.centerSplitter_topLayout = \
						        _silly_frame(self, u'centerSplitter_top', self.centerSplitter,
						                     tip = 'centerSplitter_top here')

							self.centerSplitter_bottomWidget, self.centerSplitter_bottomLayout = \
						        _silly_frame(self, u'centerSplitter_bottom', self.centerSplitter,
						                     tip = 'centerSplitter_bottom')

							self.spacer(self.mainSplitter_leftLayout, 1, 10)


	def _setup_subtabs(self, cls=None):
		self.__debug('')

		if cls is None and self._classes.get('subtabs'):
			cls = self._classes['subtabs']
		if cls is not None:
			self._subtabs_widget = cls(self)
			self._add_subtabs(self._subtabs_widget)
			TIP(self._subtabs_widget, 'centerSplitter_bottomLayout > %s 13412' % cls)

	def _add_subtabs(self, widget_instance):
		# adds the subtabs widget to the layout
		self.__debug('')
		self.centerSplitter_bottomLayout.addWidget(widget_instance)


##	def set_main_layout(self):
##		self.__debug('')
##		suppe = QtGui.QVBoxLayout(self.parent())
##		suppe.addWidget(QtGui.QPushButton('ahahaha'))
##		self._view_mainLayout = suppe

	def insert_grid(self, grid):
		self.grid_mainLayout = grid.views.setupLayout(self)
		if _DEBUG:
			self.grid_mainLayout.insertWidget(0, QtGui.QLabel('pageLayout.grid_mainLayout'))

		if self.page.GUI.hasMainTabs():
			TIP(self.centerTabWidget, 'centerTabWidget 0303-2')
			self.centerTabWidget.setDocumentMode(True)
			self.centerSplitter_topLayout.addWidget(self.centerTabWidget)

			gridWidget = makeWidget(QtGui.QWidget, self, 'gridWidget', tip='gridWidget')
			gridWidget.setLayout(self.grid_mainLayout)
			gridWidget.setStyleSheet('')
			self.centerTabWidget.addTab(gridWidget, self.config_page['page_type']+' List')

##			if self.config_page['page_type']=='Asset':
##				self.entity_details = AssetDetails(self)
##				self.centerTabWidget.addTab(self.entity_details.widget,
##			                    self.config_page['page_type']+' Details')
##				self.centerTabWidget.setTabIcon(1, qicons.shotgun.Asset.getQIcon())
##			else:
##				import qshot.gui.ui.shot_page_ui as shot_page_ui
##				self.entity_details = QtGui.QWidget()
##				form = shot_page_ui.Ui_Form()
##				form.setupUi(self.entity_details)
##
##				self.centerTabWidget.addTab(self.entity_details,
##					                self.config_page['page_type']+' Details')
##
##			#self.centerTabWidget.setTabsClosable(True)
##			#self.centerTabWidget.tabBar().tabButton(0, QtGui.QTabBar.RightSide).resize(0, 0)
			self.centerTabWidget.setTabIcon(0, qicons.gui.grid.getQIcon())
			#self.centerTabWidget.setTabIcon(2, qicons.shotgun.Shot.getQIcon())
			# space below tabBar
			if not _DEBUG:
				gridWidget.setContentsMargins(5,10,5,0)
		else:
			self.centerSplitter_topLayout.addLayout(self.grid_mainLayout)

	def insertToolbar(self, toolbar):
		if _DEBUG:
			self.grid_mainLayout.insertWidget(1, toolbar)
		else:
			self.grid_mainLayout.insertWidget(0, toolbar)

	def insertMainTab(self, widget, label, icon):
		self.centerTabWidget.addTab(widget, label)
		self.centerTabWidget.setTabIcon(1, icon)
		if 'maya' in sys.executable.lower():
			widget.hide()

	def set_sidebar_width(self, width):
		self.__debug('')
		self.sidebar_widget.setMinimumWidth(width)
		self.sidebar_widget.setMaximumWidth(width)


def _silly_frame(owner, name, parent, direction='vertical', tip='', _debug=_DEBUG):
	if direction=='vertical':
		arrow = u'→'
	else:
		arrow = u'↓'
	if _debug:
		widget = qGroupBox(owner, '2213 - '+name)
		widget.setTitle(name.split('.')[-1]+arrow)
		widget.setStyleSheet("""
		QGroupBox {
		    border: 2px solid gray;
		    margin-top: 1ex; /* leave space at the top for the title */
		}

		QGroupBox::title {
		    subcontrol-origin: margin;
		    subcontrol-position: top center; /* position at the top center */
		    padding: 0 3px;
		}""")
	else:
		widget = qWidget(owner)
		if not _debug:
			widget.setContentsMargins(0,0,0,0)

	if _DEBUG_COLORS:
		if _COLORS['color_index'] > len(_COLORS['colors'])-1:
			_COLORS['color_index'] = 0
		color = [int(x*255) for x in _COLORS['colors'][_COLORS['color_index']]]
		widget.setStyleSheet('background-color: rgb(%s)' \
			                % ','.join(map(str, color)))
		_COLORS['color_index'] += 1

	parent.addWidget(widget)

	if direction=='vertical':
		layout = qVBoxLayout(None, name)
	else:
		layout = qHBoxLayout(None, name)

	widget.setLayout(layout)
	widget.setObjectName(name) # 2.5 oct 30
	if _debug:
		layout.setContentsMargins(10,10,10,10)
	else:
		layout.setContentsMargins(0,0,0,0)
	#print widget,widget.objectName(), layout, layout.objectName()
	if tip:
		TIP(widget, tip)
	return widget, layout

class ShitTab(stateful.StatefulTabWidget):
	def __init__(self, parent, _WIDGETNAMEX):
		super(ShitTab, self).__init__(parent, _WIDGETNAMEX)
		self.setDocumentMode(True)

class AssetDetails(object): # is this in use?
	def __init__(self, parent):
		self.widget = QtGui.QScrollArea(parent)

		import qshot.gui.ui.asset_page_ui as asset_page_ui
		self.gui = asset_page_ui.Ui_ScrollArea()
		self.gui.setupUi(self.widget)

	def load(self, data):
		import qshot.gui.scratch as scratch
		scratch.AssetDetails__load(self, data)


class SidebarWidget(qWidget):
	__debug = register_logger(_LOGNAME+'.SidebarWidget').debug

	def __init__(self, parent, config_page, objectName=''):
		self.__debug('')
		super(SidebarWidget, self).__init__(parent, objectName=objectName)
		self.setObjectName('SidebarWidget')
		self.config_page = config_page

		self.setMinimumWidth(config_page['sidebar_width'])
		self.setMaximumWidth(config_page['sidebar_width'])

		self.sidebarWidgetMainLayout = qVBoxLayout(self, 'SidebarWidget.main_layout')

		if _DEBUG:
			if _DEBUG_COLORS:
				color = [int(x*255) for x in _COLORS['colors'][_COLORS['color_index']]]
				self.setStyleSheet('background-color: rgb(%s)' \
				                   % ','.join(map(str, color)))
				_COLORS['color_index'] += 1

		if WITH(self.sidebarWidgetMainLayout):
			self.setLayout(self.sidebarWidgetMainLayout)
			# removed a shitbunch from here - tab stuff, i think

		self.sidebar_tab, self._sidebar_layout = \
		    _silly_frame(self, 'sidebar_tab', self.sidebarWidgetMainLayout)
		#self._sidebar_layout.setContentsMargins(0, 0, 10, 0) # ltrb

		#sidebar_tab = qWidget(tooltip='9287 sidebar_tab')
		#self.sidebar_tab = sidebar_tab


# sidebar tab
##							sidebar_tab.setContentsMargins(5, 5, 0, 0)
##							sidebar_groupbox.addTab(sidebar_tab, 'Filter')
##							if CONFIG.DEMO:
##								sidebar_groupbox.addTab(qWidget(), 'Browse')
##								sidebar_groupbox.addTab(qWidget(), 'PlayLists')
			#self._sidebar_layout = QtGui.QVBoxLayout()
			#self._sidebar_layout.setContentsMargins(0, 0, 10, 0) # ltrb
			#if _DEBUG:
			#	self._sidebar_layout.addWidget(QtGui.QLabel('_sidebar_layout'))

			#sidebar_tab.setLayout(self._sidebar_layout)
	# sidebar tab
	##							self.sidebarWidgetMainLayout.addWidget(sidebar_groupbox)
			#self.sidebarWidgetMainLayout.addWidget(sidebar_tab)

		# search lineEdit
		self.search_frame, self.search_layout = \
		    _silly_frame(self, 'search_frame', self._sidebar_layout, 'horizontal')
		# add a little space under search line to line up with grid
		#self.search_layout.setContentsMargins(20, 0, 40, 0) # ltrb
		qHbox = self.search_layout

		# spacer that controls the padding of the search icon button
		spacer(self.search_layout, 5, 35)

		if WITH(self.search_layout):
			#self._sidebar_layout.addLayout(qHbox)
			if not _DEBUG:
				self.search_layout.setContentsMargins(*SPACE_AROUND_SEARCHBOX) # searchField area


			# HACK $$af212: The search lineEdit and button are built by
			# page_layout.SideBarWidget, but then they're connected to the sidebar by
			# entity_page._build_sidebar()
			self.searchButton_UGLY = SearchIconButton(self)

			TIP(self, 'SearchIconButton:af212')
			self.search_layout.addWidget(self.searchButton_UGLY)
			spacer(self.search_layout, 1, 15)

			self._buildSearchField(config_page)
			self.search_layout.addWidget(self.search_lineedit_UGLY)


	def _buildSearchField(self, config_page):
		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		cnf = CONFIG2.default_page_config
		prj = config_page['projectname']
		if config_page['page_type'] == 'Shot'\
		   and CONFIG.OMINIBAR_SHOTSEARCH:
			self.search_lineedit_UGLY = omniShotSearch(self, config_page['projectname'])
		else:
			self.search_lineedit_UGLY = SearchField(self)

		# deprecating delay
		if CONFIG.TEXT_SEARCH_DELAY is not None:
			delay = cnf['textsearch_delay']
			self.search_lineedit_UGLY.setDelay(
				    delay.get(prj, delay['default']))

		minLength = cnf['textsearch_minimumLength']
		self.search_lineedit_UGLY.setMinimumLength(
	            minLength.get(prj, minLength['default']))

		TIP(self.search_lineedit_UGLY, 'SearchField:af213')
		self.search_lineedit_UGLY.setPlaceholderText('Search (Control-F)')

		if not self.config_page['has_text_search']:
			self.search_lineedit_UGLY.setDisabled(True)



class Panel(qWidget):
	def __init__(self, parent, objectName, direction, tip, MEGA):
		super(Panel, self).__init__(parent)
		self.APP = MEGA
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		if qshot.MEGA and not MEGA:
			raise RuntimeError('MEGA')
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self._stuff = {}
		self.setObjectName(objectName)
		if direction == 'vertical':
			layout = self._stuff['_mainLayout'] = qVBoxLayout(self, objectName)
		else:
			layout = self._stuff['_mainLayout']  = qHBoxLayout(self, name)
		self.setLayout(self._stuff['_mainLayout'])

		if _DEBUG:
			self.setStyleSheet('border: 1px solid yellow;')
			self.setToolTip(tip)
			layout.setContentsMargins(5,5,5,5)

			arrow = u'→' if direction=='vertical' else u'↓'
			label = self._stuff['_debugLabel'] = QtGui.QLabel(arrow+objectName, self)
			#label.setStyleSheet('color:pink; border: 0px solid transparent;')
			if direction=='vertical':
				label.setMaximumHeight(20)
			else:
				label.setMaximumWidth(20)
			layout.addWidget(label)
		else:
			self.setContentsMargins(0,0,0,0)
			layout.setContentsMargins(0,0,0,0)

	def insertTabWidget(self, config, HACK_SHIT_daddy_Page=None,
	                    tabPosition=QtGui.QTabWidget.North):
		import qshot.gui.pages.entity_tabs as entity_tabs
		self.tabWidget = entity_tabs.SidebarRight(self, config,
		                                          HACK_SHIT_daddy_Page, MEGA=self.APP)
##		                                          {'config_page': self.config_page,
##		                                           'projectname': self.config_page['projectname'],
##		                                           'page_type':   self.config_page['page_type'],
##		                                           'app_id':      self.config_global['app_id'],
##		                                           'config_global': self.config_global},
##		                                          self)
		self.tabWidget.setTabPosition(tabPosition)
		return self.tabWidget

	def _uglyHack_injectSplitter(self, pageLayout, objectName):
		"""
		Unbelievably ugly hack: Creating the splitter for right side panel here.
		This makes no sense, but thew hole pageLayout class just gives me nose bleeds,
		so leave as is for now"""
		import qshot.qt.widgets.stateful as stateful
		self._splitter = \
		    stateful.StatefulSplitter(pageLayout, objectName,
		                              initialSize = (None, 100),
		                              stretchFactor = [(0,1),(1,0)])

		#rightSplitter = pageLayout.mainSplitter_right_horSplitter
		self._splitter.addWidget(self.tabWidget)
		pageLayout.mainSplitter_rightLayout.addWidget(self._splitter)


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
		self.menu = UrlMenu(self)
		self.setMenu(self.menu)
		self.setStyleSheet("""
                QPushButton::menu-indicator {
		            image: url(:ice.png);
                    subcontrol-origin: padding;
                    subcontrol-position: right bottom;
                    left: 116px;
                }""")


class UrlMenu(QtGui.QMenu):
	copyLink_all = QtCore.Signal()
	copyLink_selected = QtCore.Signal()
	pasteLink = QtCore.Signal()
	def __init__(self, parent):
		super(UrlMenu, self).__init__(parent)
		import qshot.qt.qthelpers as qth
		qth.makeAction(self, 'Copy Link (all)',  lambda: self.copyLink_all.emit())
		qth.makeAction(self, 'Copy Link (selected)',  lambda: self.copyLink_selected.emit())
		qth.makeAction(self, 'Paste Link', lambda: self.pasteLink.emit())



if __name__=='__main__':
	def demo():
		if qshot.QGRID1:
			from qshot.qgrid._dependencies.window3 import MainWindow

		class SubTabs(QtGui.QTabWidget):
			def __init__(self, parent):
				super(SubTabs, self).__init__(parent)
				self.addTab(QtGui.QWidget(), 'x1')
				self.addTab(QtGui.QWidget(), 'y2')
				self.addTab(QtGui.QWidget(), 'z3')

		class Demo(MainWindow):
			_app_id = ('x', 'y')
			def __init__(self, parent=None):
				super(Demo, self).__init__(parent)
				self.resize(250, 900)

			def setupUi(self, parent):
				widget = PageLayout(None, 'test',
				                    classes={'subtabs': SubTabs}, widget_name='WidgetName')
				self.setCentralWidget(widget)

		Demo.launch(dark=True)


	demo()


	# TODO: launch only works w qmainwindow
	#from qshot.qgrid._dependencies.window2 import launch
	#launch(PageLayout, None, 'test', None)
