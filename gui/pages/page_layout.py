from qshot.qt import Qt, QtCore, QtGui
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.settings

SIDEBAR_WIDTH = 280
LABELS = False



class _QtContext(object):
	def __init__(self, parent=None, layout=None):
		super(_QtContext, self).__init__(parent)
		self._parent = parent
		self._parentLayout = layout
		if hasattr(self, 'setMargin'):
			self.setMargin(0)
		if hasattr(self, 'setSpacing'):
			self.setSpacing(0)
		self.setContentsMargins(0,0,0,0)

class qHBoxLayout(_QtContext, QtGui.QHBoxLayout):
	pass
class qVBoxLayout(_QtContext, QtGui.QVBoxLayout):
	pass
class qWidget(_QtContext, QtGui.QWidget):
	pass
class qTabWidget(_QtContext, QtGui.QTabWidget):
	pass
class qGroupBox(_QtContext, QtGui.QGroupBox):
	pass
class _StatefulSplitter(qshot.gui.settings.StatefulSplitter):
	def __enter__(self, *args): return self
	def __exit__(self, *args): return self

def WITH(x):
	return True


class TabWidget_menu_mixin(object):

	def _clickAreaRect( self ):
		rect = self.rect()
		return QtCore.QRect(rect.width() - 20, rect.y(), rect.width(), rect.height())

	def paintEvent( self, event):
		painter = QtGui.QPainter()
		painter.begin(self)

		self._icon = QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\gui\panel_menu.png")

		clickArea = self._clickAreaRect()
		painter.drawPixmap(clickArea.x(), clickArea.y()+4, self._icon)
		painter.end()

		super(self.__class__, self).paintEvent(event)

	def mouseReleaseEvent(self, event):
		if self._clickAreaRect().contains(event.pos()):
			print event.pos()
			self.showMenu(event.pos())
			event.accept()
		else:
			event.ignore()

	def showMenu(self, position):
		menu = QtGui.QMenu(self)
		menu.addAction('Move panel to right')
		menu.addAction('Tear off panel')
		menu.addSeparator()
		menu.addAction('Move Versions tab to right')
		menu.addAction('Tear off Versions tab')

		quitAction = menu.addAction("Quit")

		action = menu.exec_(self.mapToGlobal(position))
		if action == quitAction:
			QtGui.QApplication.quit()

class FitteTab(qshot.gui.settings.StatefulTabWidget, TabWidget_menu_mixin):
	_name_ = 'FitteTab'
	_WIDGET_NAME = 'FitteTab'
	def __init__(self, parent=None, layout=None):
		super(FitteTab, self).__init__(parent)
		self.setContentsMargins(0,0,0,0)
		#self.setSpacing(0)



class PageLayout(QtGui.QWidget):
	#_WIDGET_NAME = 'ShotPageLayout'

	_cls_main_tabwidget = FitteTab

	def _setup_subtabs(self, cls=None):
		if cls is None and self._classes.get('subtabs'):
			cls = self._classes['subtabs']
		if cls is not None:
			self._subtabs_widget = cls(self)
			self._add_subtabs(self._subtabs_widget)

	def _add_subtabs(self, widget_instance):
		# adds the subtabs widget to the layout
			self._splitter_center__bottom_frame.addWidget(widget_instance)


	def __init__(self, parent, widget_name, sidebar=None, classes=None):
		super(PageLayout, self).__init__(parent)

		if not hasattr(self, '_classes'):
			if hasattr(self.__class__, '__classes__'):
				self._classes = self.__class__.__classes__.copy()
			else:
				self._classes = {}

		if classes:
			self._classes.update(classes)

		self._WIDGET_NAME = widget_name

		self.build()
		self._setup_subtabs()


	def build(self):

		self.main_layoutX = qHBoxLayout(self)#.main_layoutX

		if WITH(self.main_layoutX):
			if LABELS:
				self.main_layoutX.addWidget(RotatedLabel('main_layoutX'))

			sidebar_widget = qWidget(self)
			if WITH(sidebar_widget):
				self.main_layoutX.addWidget(sidebar_widget)
				sidebar_widget.setMinimumWidth(SIDEBAR_WIDTH)
				sidebar_widget.setMaximumWidth(SIDEBAR_WIDTH)

				# sidebar_widget_layout
				sidebar_widget_layout = qVBoxLayout(sidebar_widget)
				if WITH(sidebar_widget_layout):
					sidebar_widget.setLayout(sidebar_widget_layout)
					sidebar_widget_layout.setContentsMargins(10, 10, 0, 10) # ltrb

					#self.spacer(sidebar_widget_layout, 1, 20)
					if LABELS:
						sidebar_widget_layout.addWidget(QtGui.QLabel('sidebar_widget'))


##					from qshot.qt.widgets.separator import Separator
##					sep = sidebar_widget_layout.addItem(Separator())

					sidebar_groupbox = qTabWidget()
					#sidebar_groupbox.setTabPosition(QtGui.QTabWidget.East)
					sidebar_groupbox.setDocumentMode(True)
					if WITH(sidebar_groupbox):
						sidebar_groupbox.setContentsMargins(0, 0, 0, 0)
						#sidebar_groupbox.setFlat(True)

						sidebar_tab = qWidget()

						if WITH(sidebar_tab):
							sidebar_tab.setContentsMargins(5, 5, 0, 0)
							sidebar_groupbox.addTab(sidebar_tab, 'Filter')
							sidebar_groupbox.addTab(qWidget(), 'Browse')
							sidebar_groupbox.addTab(qWidget(), 'PlayLists')
							self._sidebar_layout = QtGui.QVBoxLayout()
							self._sidebar_layout.setContentsMargins(0, 10, 10, 0) # ltrb
							if LABELS:
								self._sidebar_layout.addWidget(QtGui.QLabel('_sidebar_layout'))

							sidebar_tab.setLayout(self._sidebar_layout)
							sidebar_widget_layout.addWidget(sidebar_groupbox)

							# search lineEdit
							qHbox = qHBoxLayout()
							if WITH(qHbox):
								self._sidebar_layout.addLayout(qHbox)
								qHbox.setContentsMargins(0, 0, 0, 0) # ltrb


								save_search = QtGui.QPushButton('')
								save_search.setMaximumWidth(16)
								save_search.setMaximumHeight(16)
								save_search.setIcon(qicons.actions.save_grey.getQIcon())
								qHbox.addWidget(save_search)

								menu = QtGui.QMenu()
								qth.makeAction(menu, 'Save Filters...')
								qth.makeAction(menu, 'Edit Saved Filters...')
								menu.addSeparator()
								qth.makeAction(menu, 'My Tasks')
								qth.makeAction(menu, 'My happy filter')
								qth.makeAction(menu, 'Some shit I saved')

								save_search.setMenu(menu)


								self.spacer(qHbox, 7, 1)
								qHbox.addWidget(QtGui.QLineEdit())

		self._add_main_tabwidget()
		self._add_main_tabwidget_tabs()

	def _add_main_tabwidget(self):
		# self.main_tabWidget
		kakakak = qHBoxLayout()
		if WITH(kakakak):
			kakakak.setContentsMargins(0, 10, 0, 0) # ltrb
			self.main_layoutX.addLayout(kakakak)
			self.main_tabWidget = FitteTab(self)
			if WITH(self.main_tabWidget):
				kakakak.addWidget(self.main_tabWidget)
				self.main_tabWidget.setDocumentMode(True)

				# self._splitter_mainx
				self._splitter_mainx = _StatefulSplitter(self,
				                    self._WIDGET_NAME+'/splitter_mainx')
				if WITH(self._splitter_mainx):
					self.main_layoutX.addWidget(self._splitter_mainx)

					# self._widget_left
					self._widget_left = qWidget()
					if WITH(self._widget_left):
						# self._layout_left
						self._layout_left = qHBoxLayout()
						if WITH(self._layout_left):
							self._layout_left.setSpacing(10)
							self._widget_left.setLayout(self._layout_left)
							if LABELS:
								self._layout_left.addWidget(RotatedLabel('splitter_mainx>widget_left>layout_left'))

							# self._splitter_center
							self._splitter_center = _StatefulSplitter(self,
							            self._WIDGET_NAME+'/splitter_center')

							if WITH(self._splitter_center):
								self._splitter_center.setOrientation(Qt.Vertical)
								self._layout_left.addWidget(self._splitter_center)

								frame, layout = self._silly_frame(
								    'ShotPageLayout._splitter_center__top_frame', self._splitter_center)
								self._splitter_center__top_frame = layout

								frame, layout = self._silly_frame(
								    'ShotPageLayout._splitter_center__bottom_frame', self._splitter_center)
								self._splitter_center__bottom_frame = layout

								#self._layout_left.setSpacing(29)

								#self.views = self.add_views(parent.widget)
								#self._splitter_center.addWidget(self.views)
								#self._splitter_center = self._splitter_center
								self.spacer(self._layout_left, 1, 10)
##
##								import qshot.gui.pages.entity_tabs as entity_tabs
##								self.sub_tabs = entity_tabs.EntityTabWidget(
##									parent.widget, self.projectname, self._app_id, self.globalGridConfig)
##								self._splitter_center.addWidget(self.sub_tabs)

##							self.sidebar_right = QtGui.QPushButton('self.parent.add_sidebar_right()')
##							#self.layout_center.addWidget(self.sidebar_right)
##							self._layout_left.addWidget(self.sidebar_right)
####
							self._splitter_mainx.addWidget(self._widget_left)
##
	def _add_main_tabwidget_tabs(self):
		self.main_tabWidget.addTab(self._splitter_mainx, 'Shots')
		self.main_tabWidget.addTab(QtGui.QWidget(), 'Takes')
		self.main_tabWidget.addTab(QtGui.QWidget(), 'Versions')
		self.main_tabWidget.addTab(QtGui.QWidget(), 'Elements')
		self.main_tabWidget.addTab(QtGui.QWidget(), 'Tasks')

##	def _add_subtabwidget_tabs(self):
##		self.sub_tabs = QtGui.QTabWidget(self)
##		self.sub_tabs.addTab(QtGui.QWidget(), 'a')
##		self.sub_tabs.addTab(QtGui.QWidget(), 'b')
##		self.sub_tabs.addTab(QtGui.QWidget(), 'c')
##
##		return self.sub_tabs


	def spacer(self, layout, width, height):
		spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
	                                   QtGui.QSizePolicy.Minimum)
		layout.addItem(spacerItem)
		return spacerItem


	def _silly_frame(self, name, splitter):
		frame = QtGui.QFrame(self)
		splitter.addWidget(frame)
		layout = QtGui.QVBoxLayout(self)
		if LABELS:
			layout.addWidget(QtGui.QLabel(name))
		frame.setLayout(layout)
		return frame, layout

	def set_main_layout(self):
		suppe = QtGui.QVBoxLayout(self.parent())
		suppe.addWidget(QtGui.QPushButton('ahahaha'))
		self._view_mainLayout = suppe

	def __add_views(self, parent):
		frame = QtGui.QFrame(parent)
		frame.setStyleSheet('background-color=blue')
		#parent.addWidget(frame)

		#self.parent._add_view()
		self.view_mainLayout = self.view_controller.views.setupLayout(frame)

		if LABELS:
			self.view_mainLayout.insertWidget(0, QtGui.QLabel('controller.views.mainLayout'))



##class PageLayoutWithView(PageLayout):
##	def set_main_layout(self, controller_layout):
##		self._view_mainLayout = controller_layout
##		self._splitter_center__top_frame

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
				                    classes={'subtabs': SubTabs})
				self.setCentralWidget(widget)

				#subtabs = SubTabs()
				#widget._splitter_center__bottom_frame.addWidget(subtabs)
				#widget.setLayout(widget.mainLayout)

		Demo.launch(dark=True)


	demo()


	# TODO: launch only works w qmainwindow
	#from qshot.qgrid._dependencies.window2 import launch
	#launch(PageLayout, None, 'test', None)
