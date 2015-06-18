# -*- coding: utf-8-*-
import sys
from qshot.qt import Qt, QtGui, QtCore
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.stateful as stateful
import qshot._config as CONFIG
import qshot.configg.gui as CONFIG2
from qshot.gui.widgets.searchField import SearchField
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

TIP = CONFIG._set_tooltip

_DEBUG = False
_DEBUG_COLORS = False

import qshot.qt.color as c
_COLORS = {
    'colors': [c.blue, c.dodger_blue, c.beige, c.blue_medium, c.brown_ochre,
		       c.burnt_sienna, c.cadet, c.green_dark, c.orchid_dark],
	'color_index': 0
}
_MAIN_AREA_TABS = False
_MAINTAB_DOCUMENTMODE = False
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
		if objectName and not isinstance(objectName, basestring):
			raise TypeError('objectName')
		self.DICT = self.__dict__
		self._parent = parent
		self._parentLayout = parentLayout
		if parentLayout:
			parentLayout.addWidget(self)
		if objectName:
			self.setObjectName(objectName)
		else:
			self
		if hasattr(self, 'setMargin'):
			self.setMargin(0)
		if hasattr(self, 'setSpacing'):
			self.setSpacing(0)
		self.setContentsMargins(0,0,0,0)

class qHBoxLayout(_QtBase, QtGui.QHBoxLayout):
	pass

class qVBoxLayout(_QtBase, QtGui.QVBoxLayout):
	pass

class qWidget(_QtBase, QtGui.QWidget):
##	def __init__(self, parent, *args, **kwargs):
##		QtGui.QWidget.__init__(self, parent)
##		_QtBase.__init__(self, parent, *args, **kwargs)
##
##		self.setMouseTracking(True)
##
##	def enterEvent(self,event):
##		self.setStyleSheet('border: solid 1px #20538D')
##		super(qWidget, self).enterEvent(event)
##	def leaveEvent(self, event):
##		super(qWidget, self).leaveEvent(event)
##		#self.repaint()
##		self.setStyleSheet('')

##	def paintEvent(self, event):
##		if self.underMouse():
##			painter = QtGui.QPainter(self)
##			painter.save()
##			r = self.rect()
##			rr = QtCore.QRect(r.x()-1, r.y()-1, r.width()-1, r.height()-1)
##			#painter.fillRect(r, QtGui.QColor('orange'))
##			painter.drawRect(rr)
##			painter.drawText(0,0, self.parent().objectName())
##			painter.restore()
##		else:
##			super(qWidget, self).paintEvent(event)

	def spacer(self, layout, width, height):
		spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
	                                   QtGui.QSizePolicy.Minimum)
		layout.addItem(spacerItem)
		return spacerItem



def makeWidget(class_, parent, name, parentLayout=None):
	widget = class_(parent)
	widget.setObjectName(name)
	if parentLayout:
		parentLayout.addWidget(layout)
	return widget


class qTabWidget(_QtBase, QtGui.QTabWidget):
	pass
##	def __init__(self, parent, *args, **kwargs):
##		super(qTabWidget, self).__init__(parent, *args, **kwargs)
##		self.setTabBar(qTabBar(self))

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

	def __init__(self, parent, config_page, classes=None):
		super(PageLayout, self).__init__(parent, '38938 PageLayout')
		self.__debug('')

		if _DEBUG and _DEBUG_COLORS:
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

		self.build()
		self._setup_subtabs()

	def __getitem__(self, key):
		return self.__dict__[key]


	def build(self):
		self.__debug('')
		self.main_layoutX = qHBoxLayout(self, 'main_layoutX')#.main_layoutX

		if (self.config_page['main_area_tabs_for_fucks_sake']\
		   and not self.config_page['is_subtab'])\
		   or (self.config_page['page_type']=='Asset'
		       and self.config_page['projectname']=='hakkebakke'):
			# this is parented later, but we need it BEFORE building grids, in order
			# to hook up signals
			self.shitTab = ShitTab(self, self.config_page['name']+'/shitTab')

		if WITH(self.main_layoutX):
			if _DEBUG:
				self.main_layoutX.addWidget(RotatedLabel('main_layoutX'))

			self.sidebar_widget = SidebarWidget(self, self.config_page)
			TIP(self.sidebar_widget, 'sidebar_widget 23123')
			if CONFIG.IS_MAYA:
				self.sidebar_widget.hide()

			# 2.3.8: Removed references to SidebarWidget widgets from PageLayout
			# (_sidebar_layout, sidebar_tab,search_lineedit_UGLY etc)
			self.main_layoutX.addWidget(self.sidebar_widget)

		self._add_main_tabwidget()


	def _add_main_tabwidget(self):
		self.__debug('')
		# self.main_tabWidget
		silly = _silly_frame(self, 'content-9210',
		                     self.main_layoutX,
		                     'vertical')
		self.kakkakak_widget = silly[0]
		self.kakkakak = silly[1]
		TIP(self.kakkakak_widget, 'content-9210')

		if WITH(self.kakkakak):
			if _MAIN_AREA_TABS:
				# make a tab around whole page area, including botton and right panels
				self.main_tabWidget = makeWidget(QtGui.QTabWidget, self,
				                                 'main_tabWidget-3434',
				                                 self.kakkakak)
			else:
				self.main_tabWidget = qWidget(self, 'main_tabWidget-3435',
				                              self.kakkakak)
			self.kakkakak.addWidget(self.main_tabWidget)

			# space above grid and notes; not sidebar
			self.kakkakak.setContentsMargins(10, 0, 0, 0)# ltrb

			if WITH(self.main_tabWidget):
				if _MAIN_AREA_TABS:
					self.main_tabWidget.setDocumentMode(_MAINTAB_DOCUMENTMODE)

				# self.splitter_main_vertical
				self.splitter_main_vertical = \
				    _StatefulSplitter(self, self.config_page['name']+'/splitter_mainx',
				                      stretchFactor = [(0,1),(1,0)],
				                      initialSize = (None, 100),
				                      collapse = True)
				self.splitter_main_vertical.setContentsMargins(0,0,0,0)

				if WITH(self.splitter_main_vertical):
					self._widget_left, self._layout_left = \
					    _silly_frame(self, u'splitterLeftArea',
					                 self.splitter_main_vertical,
					                 'horizontal')


					self._widget_right, self._layout_right = \
					    _silly_frame(self, u'splitterRightArea',
					                     self.splitter_main_vertical,
					                     'vertical')

					if self.config_page['main_area_tabs_for_fucks_sake']:
						self._layout_right.addItem(QtGui.QSpacerItem(1, 30,
						                                             QtGui.QSizePolicy.Fixed,
						                                             QtGui.QSizePolicy.Fixed))

					if _MAIN_AREA_TABS:
						self.main_tabWidget.addTab(self.splitter_main_vertical, "Stuff")
					else:
						lay = QtGui.QHBoxLayout()
						lay.setObjectName('main_tabWidget-horizontalLayout')
						self.main_tabWidget.setLayout(lay)
						lay.addWidget(self.splitter_main_vertical)

					if WITH(self._widget_left):
						if WITH(self._layout_left):
							self._layout_left.setSpacing(10)
							self._widget_left.setLayout(self._layout_left)

							# splitter_center contains the upper grid and the lower subtabs
							self._splitter_center = _StatefulSplitter(self,
							            self.config_page['name']+'/splitter_center',
										initialSize = (None, 100),
							            stretchFactor = [(0,1),(1,0)])
							TIP(self._widget_right, '_layout_left > _splitter_center 2341')

							if WITH(self._splitter_center):
								import qshot
								if 'rv' in qshot.EXECUTABLE:
									self._splitter_center.setOrientation(Qt.Horizontal)
								else:
									self._splitter_center.setOrientation(Qt.Vertical)

								self._layout_left.addWidget(self._splitter_center)

								silly1 = _silly_frame(self,
								    u'_splitter_center__top_frame', self._splitter_center)
								silly2 = _silly_frame(self,
								    u'_splitter_center__bottom_frame', self._splitter_center)

								self._splitter_center__top_frame = silly1[0]
								self._splitter_center__top_layout = silly1[1]

								self._splitter_center__bottom_frame = silly2[0]
								self._splitter_center__bottom_layout = silly2[1]

								TIP(self._splitter_center__top_frame, '_splitter_center > _splitter_center__top_frame 2341')
								TIP(self._splitter_center__bottom_frame, '_splitter_center > _splitter_center__bottom_frame 2341')

								self.spacer(self._layout_left, 1, 10)


	def _setup_subtabs(self, cls=None):
		self.__debug('')

		if cls is None and self._classes.get('subtabs'):
			cls = self._classes['subtabs']
		if cls is not None:
			self._subtabs_widget = cls(self)
			self._add_subtabs(self._subtabs_widget)
			TIP(self._subtabs_widget, '_splitter_center__bottom_layout > %s 13412' % cls)

	def _add_subtabs(self, widget_instance):
		# adds the subtabs widget to the layout
		self.__debug('')
		self._splitter_center__bottom_layout.addWidget(widget_instance)


##	def set_main_layout(self):
##		self.__debug('')
##		suppe = QtGui.QVBoxLayout(self.parent())
##		suppe.addWidget(QtGui.QPushButton('ahahaha'))
##		self._view_mainLayout = suppe

	def insert_grid(self, grid):
		self.grid_mainLayout = grid.views.setupLayout(self)
		if self.config_page['main_area_tabs_for_fucks_sake']\
		   and not self.config_page['is_subtab']:
			TIP(self.shitTab, 'shitTab 0303-2')
			self.shitTab.setDocumentMode(True)
			if _DEBUG:
				self._splitter_center__top_layout.addWidget(QtGui.QLabel('_splitter_center__top_layout/shitTab'))
			self._splitter_center__top_layout.addWidget(self.shitTab)

			gridWidget = makeWidget(QtGui.QWidget, self, 'gridWidget-9301')
			gridWidget.setLayout(self.grid_mainLayout)
			self.shitTab.addTab(gridWidget, self.config_page['page_type']+' List')

##			if self.config_page['page_type']=='Asset':
##				self.entity_details = AssetDetails(self)
##				self.shitTab.addTab(self.entity_details.widget,
##			                    self.config_page['page_type']+' Details')
##				self.shitTab.setTabIcon(1, qicons.shotgun.Asset.getQIcon())
##			else:
##				import qshot.gui.ui.shot_page_ui as shot_page_ui
##				self.entity_details = QtGui.QWidget()
##				form = shot_page_ui.Ui_Form()
##				form.setupUi(self.entity_details)
##
##				self.shitTab.addTab(self.entity_details,
##					                self.config_page['page_type']+' Details')
##
##			#self.shitTab.setTabsClosable(True)
##			#self.shitTab.tabBar().tabButton(0, QtGui.QTabBar.RightSide).resize(0, 0)
			self.shitTab.setTabIcon(0, qicons.gui.grid.getQIcon())
			#self.shitTab.setTabIcon(2, qicons.shotgun.Shot.getQIcon())
			# space below tabBar
			gridWidget.setContentsMargins(5,10,5,0)
		else:
			self._splitter_center__top_layout.addLayout(self.grid_mainLayout)

	def insertMainTab(self, widget, label, icon):
		self.shitTab.addTab(widget, label)
		self.shitTab.setTabIcon(1, icon)
		if 'maya' in sys.executable.lower():
			widget.hide()


##	def __add_views(self, parent):
##		self.__debug('')
##		self.views_parent_frame = QtGui.QFrame(parent)
##		self.views_parent_frame.setStyleSheet('background-color=blue')
##		TIP(self._subtabs_widget, '_splitter_center__bottom_layout > %s 13412' % cls)
##
##		#self.parent._add_view()
##		self.view_mainLayout = self.view_controller.views.setupLayout(frame)
##
##		if _DEBUG:
##			self.view_mainLayout.insertWidget(0, QtGui.QLabel('controller.views.mainLayout'))

	def set_sidebar_width(self, width):
		self.__debug('')
		self.sidebar_widget.setMinimumWidth(width)
		self.sidebar_widget.setMaximumWidth(width)


def _silly_frame(owner, name, parent, direction='vertical'):
	if direction=='vertical':
		arrow = u'→'
	else:
		arrow = u'↓'
	if _DEBUG:
		widget = qGroupBox(owner, name)
		widget.setTitle(name.split('.')[-1]+arrow)
	else:
		widget = qWidget(owner, name)
		widget.setContentsMargins(0,0,0,0)

	if _DEBUG and _DEBUG_COLORS:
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
	layout.setContentsMargins(0,0,0,0)
	#print widget,widget.objectName(), layout, layout.objectName()
	return widget, layout

class ShitTab(stateful.StatefulTabWidget):
	def __init__(self, parent, _WIDGETNAMEX):
		super(ShitTab, self).__init__(parent, _WIDGETNAMEX)
		self.setStyleSheet(CONFIG2.scheme.TABWIDGET_STYLESHIT2)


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

	def __init__(self, parent, config_page):
		self.__debug('')
		super(SidebarWidget, self).__init__(parent, 'SidebarWidget')
		self.config_page = config_page

		self.setMinimumWidth(config_page['sidebar_width'])
		self.setMaximumWidth(config_page['sidebar_width'])

		self.main_layout = qVBoxLayout(self, 'SidebarWidget.main_layout')

		if _DEBUG:
			self.main_layout.addWidget(QtGui.QLabel('SidebarWidget.main_layout'))
			color = [int(x*255) for x in _COLORS['colors'][_COLORS['color_index']]]
			if _DEBUG_COLORS:
				self.setStyleSheet('background-color: rgb(%s)' \
				                   % ','.join(map(str, color)))
				_COLORS['color_index'] += 1

		if WITH(self.main_layout):
			self.setLayout(self.main_layout)
##			if main_area_tabs:
##				self.main_layout.setContentsMargins(10, 3, 0, 10) # ltrb
##			else:
##				self.main_layout.setContentsMargins(10, 10, 0, 10) # ltrb


# sidebar tab
##					sidebar_groupbox = qTabWidget()
##					#sidebar_groupbox.setTabPosition(QtGui.QTabWidget.East)
##					sidebar_groupbox.setDocumentMode(True)
##					if WITH(sidebar_groupbox):
##						sidebar_groupbox.setContentsMargins(0, 0, 0, 0)
##						#sidebar_groupbox.setFlat(True)



		self.sidebar_tab, self._sidebar_layout = \
		    _silly_frame(self, 'sidebar_layout', self.main_layout)
		#self._sidebar_layout.setContentsMargins(0, 0, 10, 0) # ltrb

		#sidebar_tab = qWidget(tooltip='9287 sidebar_tab')
		#self.sidebar_tab = sidebar_tab

##		#if WITH(sidebar_tab):
### sidebar tab
####							sidebar_tab.setContentsMargins(5, 5, 0, 0)
####							sidebar_groupbox.addTab(sidebar_tab, 'Filter')
####							if CONFIG.DEMO:
####								sidebar_groupbox.addTab(qWidget(), 'Browse')
####								sidebar_groupbox.addTab(qWidget(), 'PlayLists')
##			#self._sidebar_layout = QtGui.QVBoxLayout()
##			#self._sidebar_layout.setContentsMargins(0, 0, 10, 0) # ltrb
##			#if _DEBUG:
##			#	self._sidebar_layout.addWidget(QtGui.QLabel('_sidebar_layout'))
##
##			#sidebar_tab.setLayout(self._sidebar_layout)
##	# sidebar tab
##	##							self.main_layout.addWidget(sidebar_groupbox)
##			#self.main_layout.addWidget(sidebar_tab)

		# search lineEdit
		self.search_frame, self.search_layout = \
		    _silly_frame(self, 'search_layout', self._sidebar_layout, 'horizontal')
		# add a little space under search line to line up with grid
		#self.search_layout.setContentsMargins(20, 0, 40, 0) # ltrb
		qHbox = self.search_layout

		# spacer that controls the padding of the search icon button
		if _MAIN_AREA_TABS:
			self.spacer(self.search_layout, 10, 55)
		else:
			self.spacer(self.search_layout, 5, 35)

		if WITH(qHbox):
			#self._sidebar_layout.addLayout(qHbox)
			qHbox.setContentsMargins(*SPACE_AROUND_SEARCHBOX) # searchField area


			# HACK $$af212: The search lineEdit and button are built by
			# page_layout.SideBarWidget, but then they're connected to the sidebar by
			# entity_page._build_sidebar()
			self.searchButton_UGLY = SearchIconButton(self)

			TIP(self, 'SearchIconButton:af212')
			qHbox.addWidget(self.searchButton_UGLY)

			if not _MAIN_AREA_TABS:
				#	self.spacer(qHbox, 1, 1)
				#else:
				self.spacer(qHbox, 1, 15)

			self._buildSearchField(config_page)

			qHbox.addWidget(self.search_lineedit_UGLY)

			if CONFIG.DEMO:
				self._buildBookmarkButtonDemo()


	def _buildSearchField(self, config_page):
		# HACK $$af213: The search lineEdit and button are built by
		# page_layout.SideBarWidget, but then they're connected to the sidebar by
		# entity_page._build_sidebar()
		cnf = CONFIG2.default_page_config
		prj = config_page['projectname']

		self.search_lineedit_UGLY = SearchField(self)
		TIP(self.search_lineedit_UGLY, 'kw131')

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


	def _buildBookmarkButtonDemo(self):
		bookmarks_button = QtGui.QPushButton('')
		TIP(bookmarks_button, 'debug:2092')

		bookmarks_button.setMaximumWidth(16)
		bookmarks_button.setMaximumHeight(16)
		bookmarks_button.setFlat(True)
		bookmarks_button.setIcon(qicons.view.bookmark.getQIcon())
		qHbox.addWidget(bookmarks_button)

		menu = QtGui.QMenu()
		qth.makeAction(menu, 'Save Filters...')
		qth.makeAction(menu, 'Edit Saved Filters...')
		menu.addSeparator()
		qth.makeAction(menu, 'My Tasks')
		qth.makeAction(menu, 'My happy filter')
		qth.makeAction(menu, 'Some shit I saved')

		bookmarks_button.setMenu(menu)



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

				#subtabs = SubTabs()
				#widget._splitter_center__bottom_frame.addWidget(subtabs)
				#widget.setLayout(widget.mainLayout)

		Demo.launch(dark=True)


	demo()


	# TODO: launch only works w qmainwindow
	#from qshot.qgrid._dependencies.window2 import launch
	#launch(PageLayout, None, 'test', None)
