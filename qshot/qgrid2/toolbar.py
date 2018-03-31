__all__ = ['ViewButtonsController']

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as QCONFIG
import qshot.configg.gui as config_gui
import qshot.config2.color as colorconf

import menus as qgrid_menus

WIDTH = 193
WIDTH_W_SLIDER = 298
utf = str
INDIVIDUAL_BUTTONS = True
TIP = QCONFIG._set_tooltip

class ViewButtonsController(QtCore.QObject):
	signal_setView = QtCore.pyqtSignal(str)
	signal_setThumbSize = QtCore.pyqtSignal(int)
	signal_viewSliderPressed = QtCore.pyqtSignal()

	def __init__(self, parent, APPX, viewController, gridViews):
		super(ViewButtonsController, self).__init__(parent)
		self.APP_HACK = qshot.core.connect_to_app2(self, APPX, 'ViewButtonsController')

		self.menuButton = ViewMenuButton(parent)
		self.menuRow = self.menuButton._menu.viewButtonRow
		self.buttonWidget = self.view_buttons = ViewButtonRow(parent)
		self.buttons = self.buttonWidget.buttons
		self.menu = self.menuButton._menu

		self._setupButtons(viewController)

		slider1 = self.buttonWidget.viewSlider_thumbnails
		slider2 = self.buttonWidget.viewSlider_thumbnails
		slider1.valueChanged.connect(lambda x: self.signal_setThumbSize.emit(x))
		slider2.valueChanged.connect(lambda x: self.signal_setThumbSize.emit(x))
		slider1.viewSlider_mousePressed.connect(lambda: self.signal_viewSliderPressed.emit())
		slider2.viewSlider_mousePressed.connect(lambda: self.signal_viewSliderPressed.emit())

		# ugly hack: Call controller from here, to hook up the signals etc
		viewController._setupViewButtons(self)

		if gridViews is None or len(gridViews)==1:
			self.buttons['setView_grid'].hide()
			self.buttons['setView_cards'].hide()
			self.buttons['setviewLayout_box'].hide()
			self.menuButton.hide()

	def _setupButtons(self, viewController):
		for butts in [self.buttonWidget.buttons, self.menuRow.buttons]:
			for name, what in [('setView_grid', 'gridView'),
		                       ('setviewLayout_box', 'boxView'),
		                       ('setView_cards', 'cardView')]:
				butts[name].clicked[bool].connect(
			        lambda x, w=what: self.on_something_clicked(w))

			# signal_reload_grid is emitted from toolbar
			butts['reload'].clicked[bool].connect(lambda x: \
		                                          self.parent().signal_reload_grid.emit())
			# column vis menu
			menu = qgrid_menus.ColumnsMenu(self.buttonWidget,
			                               self.APP_HACK,
			                               viewController.COLUMNS)
			def gagag(X):
				viewController.gridView.showHideColumn(X)
			menu.sig_showHideColumn.connect(gagag)
			butts['setColumnVisibility'].setMenu(menu)

			# groupingMenu
			menu = qgrid_menus.GroupingMenu(self.buttonWidget,
										    self.APP_HACK,
			                         	    viewController.COLUMNS, '',
			                          	    viewController.gridView)
			butts['setGrouping'].setMenu(menu)

			menu.sig_setGrouping.connect(    lambda colName: viewController.setGroupingNEW(colName))
			menu.sig_setTaskGrouping.connect(lambda step, what: viewController.setTaskGrouping(step, what))
			menu.sig_setGroupingOff.connect( lambda *x: viewController.setGroupingNEW('turnOffMotherFucker'))
			menu.sig_expandGroups.connect(   lambda *x: viewController.gridView.expandGroups(*x))
			menu.sig_collapseGroups.connect( lambda *x: viewController.gridView.collapseGroups(*x))


	def on_something_clicked(self, what):
		print 'CLICKED', what
		self.signal_setView.emit(what)

		for butts in [self.buttonWidget.buttons, self.menuRow.buttons]:
			for name in ['setView_grid', 'setviewLayout_box','setView_cards']:
				butts[name].blockSignals(True)
		for butts in [self.buttonWidget.buttons, self.menuRow.buttons]:
			JAMMEN_FAEN_DA = {'gridView':'setView_grid', 'boxView':'setviewLayout_box','cardView':'setView_cards'}
			butts[JAMMEN_FAEN_DA[what]].setChecked(True)

		for butts in [self.buttonWidget.buttons, self.menuRow.buttons]:
			for name in ['setView_grid', 'setviewLayout_box','setView_cards']:
				butts[name].blockSignals(False)
		self.buttonWidget.viewSlider_thumbnails.setVisible(what in ('boxView','cardView'))
		self.menuRow.viewSlider_thumbnails.setVisible(what in ('boxView','cardView'))

	def on_first_show(self):
		self.menuButton.setActive(self.menuRow.isVisible())



class ViewButtonRow(QtGui.QFrame):
	def __init__(self, parent, config=None, direction='', sliderBelow=False):#, page_type, config):
		super(ViewButtonRow, self).__init__(parent)
		self.DICT = self.__dict__
		self.config = config
		self.sliderBelow = sliderBelow

		if sliderBelow:
			vertLayout = QtGui.QVBoxLayout()
			self.setLayout(vertLayout)

			self.mainLayout = QtGui.QHBoxLayout()
			self._addItems(direction)
			vertLayout.addLayout(self.mainLayout)
			vertLayout.addWidget(self.viewSlider_thumbnails)

			self.setContentsMargins(0,0,0,0)
			vertLayout.setMargin(0)
			self.mainLayout.setMargin(0)
		else:
			self.firstLayout = QtGui.QHBoxLayout(self)
			self.setLayout(self.firstLayout)

			self.shitWidget = QtGui.QWidget(self)
			self.firstLayout.addWidget(self.shitWidget)

			self.mainLayout = QtGui.QHBoxLayout(self.shitWidget)
			self.shitWidget.setLayout(self.mainLayout)

			self.setContentsMargins(0,0,0,0) # ltrb
			self.firstLayout.setContentsMargins(0,0,0,0)
			self.shitWidget.setContentsMargins(0,0,0,0)
			self.mainLayout.setContentsMargins(0,0,0,0)

			self._addItems(direction)
			if self.buttons['setView_grid'].isChecked():
				self.hideSlider()


	def showSlider(self):
		if self.sliderBelow:
			self.viewSlider_thumbnails.setEnabled(True)
		else:
			self.viewSlider_thumbnails.show()


	def hideSlider(self):
		if self.sliderBelow:
			self.viewSlider_thumbnails.setEnabled(False)
		else:
			self.viewSlider_thumbnails.hide()


	def _addItems(self, direction):
		self.buttons = add_view_buttons(self, self.mainLayout, self.config, direction)

		self.buttons['setView_grid'].clicked[bool].connect(
			lambda x: self.hideSlider())
		self.buttons['setView_cards'].clicked[bool].connect(
			lambda x: self.showSlider())
		self.buttons['setviewLayout_box'].clicked[bool].connect(
			lambda x: self.showSlider())

##		self.buttons['link'].setMenu(UrlMenu(self))


	def _addSlider(self):
		class ViewSlider(QtGui.QSlider):
			viewSlider_mousePressed = QtCore.Signal()
			def __init__(self, parent):
				super(ViewSlider, self).__init__(parent)
				self.setMinimumWidth(40)
				self.setMaximumWidth(100)
				self.setMinimum(20)
				self.setMaximum(512)
				self.setPageStep(1)
				self.setValue(200)
				self.setOrientation(QtCore.Qt.Horizontal)

			def mousePressEvent(self, event):
				super(ViewSlider, self).mousePressEvent(event)
				self.viewSlider_mousePressed.emit()

		slider = ViewSlider(self)
		return slider


	def setViewState(self, state, blockSignals=True):
		button = {'gridView': self.buttons['setView_grid'],
				  'boxView': self.buttons['setviewLayout_box'],
				  'cardView': self.buttons['setView_cards']}[state]
		button.blockSignals(blockSignals)
		button.setChecked(True)
		if state != 'gridView':
			self.showSlider()
		button.blockSignals(False)


	def set_viewButtons_visibility(self, state):
		for k in ('setView_grid', 'setView_cards', 'setviewLayout_box'):
			self.buttons[k].setVisible(state)

	def show(self):
		if getattr(self, 'ALWAYS_HIDE_HACK', False):
			return
		super(ViewButtonRow, self).show()

	def setVisible(self, state):
		if getattr(self, 'ALWAYS_HIDE_HACK', False):
			return
		super(ViewButtonRow, self).setVisible(state)



FLAT = False
ICON_SIZE = 'small'
class ViewButton(QtGui.QPushButton):
	def __init__(self, parent, icon, doc, flat=FLAT, size=ICON_SIZE):
		super(ViewButton, self).__init__(parent)
		self.DICT = self.__dict__
		self._flat = flat
		#self.setStyleSheet(config_gui.look['stylesheets']['buttonMenu_noIndicator'])
		self.setStyleSheet(colorconf.stylesheet.buttonMenu_noIndicator)
		if flat:
			self.setMouseTracking(True)
		if size=='large':
			if flat:
				self.setMaximumSize(QtCore.QSize(20, 20))
			else:
				self.setMaximumSize(QtCore.QSize(25, 25))
			self.setIconSize(QtCore.QSize(16, 16))
		else:
			if 'grouping' in icon or 'columnVisibility' in icon:
				self.setMaximumSize(QtCore.QSize(20, 25))
				self.setIconSize(QtCore.QSize(18, 10))
			elif flat:
				self.setMaximumSize(QtCore.QSize(20, 25))
				self.setIconSize(QtCore.QSize(10, 10))
			else:
				self.setMaximumSize(QtCore.QSize(15, 25))
				self.setIconSize(QtCore.QSize(10, 10))
		self.setFlat(flat)

		self.setFocusPolicy(QtCore.Qt.NoFocus)
		self.setCheckable(False)
		self.setToolTip(doc)
		self.setStatusTip(doc)
		set_view_icon(self, icon)


##	def enterEvent(self, e):
##		super(ViewButton, self).enterEvent(e)
##		if self._flat:
##			self.setFlat(False)
##
##	def leaveEvent(self, e):
##		super(ViewButton, self).leaveEvent(e)
##		if self._flat:
##			self.setFlat(True)
##
##	def setChecked(self, state):
##		super(ViewButton, self).setChecked(state)




class ViewMenuButton(QtGui.QPushButton):
	def __init__(self, parent):#, viewButtonRow):
		super(ViewMenuButton, self).__init__(parent)
		self.DICT = self.__dict__
		TIP(self, 'ViewMenuButton:ef021')
		self._hasButtonRow = False
		self._menu = ViewWidgetMenu(parent)
		self.setStyleSheet('color:rgb(175,175,175)')
		self.setMaximumHeight(25)
		self.setFlat(True)
		self.setActive(True)


	def setActive(self, state):
		if state is False:
			self.setFlat(True)
			self.setIcon(QtGui.QIcon())
			self.setText("View:")
			self.setMaximumWidth(35)
			self.setMenu(None)
			self._hasButtonRow = False
		elif state is True:

			self.setMenu(self._menu)
			self.setFlat(False)
			set_view_icon(self, 'columns-darkbg.png')
			self.setText("")
			self.setMaximumWidth(45)
			self._hasButtonRow = True


	def onRowHide(self):
		if not self._hasButtonRow:
			self._menu._widget.setMinimumWidth(180)
			v = self._viewButtonRow
			lay = self._menu._layout
			if INDIVIDUAL_BUTTONS:
				lay.addWidget(v.buttons['reload'])
				lay.addWidget(v.buttons['setGrouping'])
				lay.addWidget(v.buttons['setColumnVisibility'])
				lay.addWidget(v.buttons['setView_cards'])
				lay.addWidget(v.buttons['setviewLayout_box'])
				lay.addWidget(v.buttons['setView_grid'])
				lay.addWidget(v.viewSlider_thumbnails)
			else:
				lay.addWidget(v.shitWidget)
				v.viewLabel.hide()

			self._hasButtonRow = True
			self.show()


	def onRowShow(self):
		if self._hasButtonRow:
			self._hasButtonRow = False
			self._viewButtonRow.firstLayout.addLayout(
				self._viewButtonRow.mainLayout)
			self.hide()

	def show(self):
		if getattr(self, 'ALWAYS_HIDE_HACK', False):
			return
		super(ViewMenuButton, self).show()

	def setVisible(self, state):
		if getattr(self, 'ALWAYS_HIDE_HACK', False):
			return
		super(ViewMenuButton, self).setVisible(state)



class ViewWidgetMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(ViewWidgetMenu, self).__init__(parent)
		self.DICT = self.__dict__

		self.viewButtonRow = ViewButtonRow(self, direction='rightToLeft',
				                           sliderBelow=True)
		self.viewButtonRow.setContentsMargins(10,5,10,5) # ltrb
		#self.viewButtonRow.setContentsMargins(0,0,0,0) # ltrb

		widgetAction = QtGui.QWidgetAction(self)
		widgetAction.setDefaultWidget(self.viewButtonRow)
		self.addAction(widgetAction)



def set_view_icon(button, icon_on, icon_disabled='', size=ICON_SIZE):
	icondir = qshot.ROOT + '/qgrid/icons/' + ('10/','16/')[size=='large']
	icon = qicons.Icon(icondir+icon_on)
	if qshot.SCHEME=='light':
		image = icon.getQImage()
		image.invertPixels(QtGui.QImage.InvertRgb)
		pixmap = QtGui.QPixmap(image)
		icon = QtGui.QIcon()
		icon.addPixmap(pixmap)
	else:
		icon = icon.getQIcon(disabled = (icondir+icon_disabled))
	button.setIcon(icon)


def add_view_buttons(slef, layout,config_page, direction=''):
	slef.viewSlider_thumbnails = slef._addSlider()
	layout.addWidget(slef.viewSlider_thumbnails)
	qth.createSpacer(slef.mainLayout, 1, 10, False)

	buttonLayout = QtGui.QHBoxLayout()
	buttonLayout.setSpacing(0)
	layout.addLayout(buttonLayout)

	buttons = {}
	widgets = [
		('setView_grid',       'columns-darkbg.png',         'Show grid view',                     False, buttonLayout, True),
		('setviewLayout_box',  'thumbnails-darkbg.png',      'Show thumbnails view',               False, buttonLayout, True),
		('setView_cards',      'cards_darkbg.png',           'Show card view (Thumbnail/Info boxes))', False, buttonLayout, True),
		('setColumnVisibility','columnVisibility-darkbg-arrow.png','Set columns visibility',       True, layout, False),
		('setGrouping',        'grouping-darkbg-arrow.png',  'Set grouping',                       True, layout, False),
##		('link',               'link-darkbg-arrow.png',                 'link@#32334',                             True, layout, False),
		('reload',             'reload.png',                 'Reload',                             True, layout, False)]
	#if direction=='rightToLeft':
	#widgets.reverse()

	for objectName, icon, doc, flat, parentLayout, checkable in widgets:
		butt = ViewButton(slef, icon, doc, flat=flat)
		butt.setCheckable(checkable)
		buttons[objectName] = butt
		parentLayout.addWidget(butt)

##	buttons['setviewLayout_box'].setStyleSheet((
##		                   'border-left: 1px solid transparent; '
##	                       'border-right: 1px solid transparent; '
##	                       'border-radius: 0px;'))
	buttons['setView_grid'].setChecked(True)

	buttonGroup = QtGui.QButtonGroup(slef)
	for i, butt in enumerate(
		['setView_grid', 'setviewLayout_box', 'setView_cards']):
		buttonGroup.addButton(buttons[butt])
		radius = (
			'border-top-left-radius: 4px;border-bottom-left-radius: 4px;',
			'',
			'border-top-right-radius: 4px;border-bottom-right-radius: 4px;')[i]
		buttons[butt].setStyleSheet(colorconf.stylesheet.viewButtons % radius)

	return buttons

# qss fail
##	cssRadius = (
##	    'border-top-left-radius: 4px;border-bottom-left-radius: 4px;',
##	    '',
##	    'border-top-right-radius: 4px;border-bottom-right-radius: 4px;')
##	for i, butt in enumerate(['setView_grid', 'setviewLayout_box', 'setView_cards']):
##		buttonGroup.addButton(buttons[butt])
##		style = buttons[butt].styleSheet()
##		buttons[butt].setStyleSheet(cssRadius[i])


def _advancedGroupingButtons(toolbar, app, grid):
	app = app or toolbar.appx

	def tryToGetMultiGroupingToWork(button, level, code):
		button.setText('%s: %s' % (level+1, code))
		toolbar.view_controller._setMultiGrouping(level, code)
	#columns = config_columns.ColumnConfig()
	toolbar.groupingButtons = []
	for i in range(3):
		groupButt = QtGui.QPushButton('Group %i' % (i+1))
		menu = qgrid_menus.GroupingMenu(toolbar, app, grid.COLUMNS,
                                        view = grid.viewManager.gridView)
		menu.sig_setGrouping.connect(
            lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))
		groupButt.setMenu(menu)
		toolbar.addWidget(groupButt)
		toolbar.groupingButtons.append(groupButt)

	import qshot.qt.qtwidgets as qtwidgets
	def clearPriority():
		grid.setGroupingNEW('turnOffMotherFucker')
		for i,w in enumerate(toolbar.groupingButtons):
			w.setText('Group %i' % (i+1))

	removeGrouping = \
            qtwidgets.FlatHoverButt2(toolbar, text='x',
                                     parentLayout = toolbar,
                                     fixedSize = (20,20),
                                     clicked=clearPriority)
	toolbar.add_spacer(1,1,True)


"""


class MultiGroupingButtons(QtGui.QWidget):
	def __init__(self, parent):
		super(MultiGroupingButtons, self).__init__(parent)
		lay = QtGui.QHBoxLayout(self)
		self.setLayout(lay)

		def tryToGetMultiGroupingToWork(button, level, code):
			button.setText('%s: %s' % (level+1, code))
			self.view_controller.setMultiGrouping(level, code)
		#columns = config_columns.ColumnConfig()
		self.groupingButtons = []
		for i in range(3):
			groupButt = QtGui.QPushButton('Group %i' % (i+1), self)
			menu = qgrid_menus.GroupingMenu(parent,
			                                parent.APP,
			                                parent.view_controller.COLUMNS,
		                                    view = parent.view_controller.viewManager.gridView)
			menu.sig_setGrouping.connect(
		        lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))
			groupButt.setMenu(menu)
			lay.addWidget(groupButt)
			self.groupingButtons.append(groupButt)

		import qshot.qt.qtwidgets as qtwidgets
		def clearPriority():
			self.view_controller.setGroupingNEW('turnOffMotherFucker')
			for i,w in enumerate(self.groupingButtons):
				w.setText('Group %i' % (i+1))

		removeGrouping = \
	        qtwidgets.FlatHoverButt2(self, text='x',
	                                 parentLayout = self,
	                                 fixedSize = (20,20),
	                                 clicked=clearPriority)
		self.add_spacer(1,1,True)
"""