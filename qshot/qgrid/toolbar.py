import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as QCONFIG
import qshot.configg.gui as config_gui
import qshot.qgrid.menus

WIDTH = 193
WIDTH_W_SLIDER = 298
utf = str
INDIVIDUAL_BUTTONS = True

class ViewButtonsController(QtCore.QObject):
	signal_setView = QtCore.pyqtSignal(str)
	signal_setThumbSize = QtCore.pyqtSignal(int)

	def __init__(self, parent, viewController):
		super(ViewButtonsController, self).__init__(parent)

		self.menuButton = ViewMenuButton(parent)
		self.menuRow = self.menuButton._menu.viewButtonRow
		self.buttonWidget = self.view_buttons = ViewButtonRow(parent)
		self.buttons = self.buttonWidget.buttons
		self.menu = self.menuButton._menu

		if QCONFIG.VIEWBUTTONS:
			for butts in [self.buttonWidget.buttons, self.menuRow.buttons]:
				for name, what in [('setView_grid', 'gridView'),
								   ('setviewLayout_box', 'boxView'),
								   ('setView_cards', 'cardView')]:
					#butts[name].clicked[bool].connect(
					#               lambda x, w=what: self.signal_setView.emit(w))
					butts[name].clicked[bool].connect(
						lambda x, w=what: self.on_something_clicked(w))

				# signal_reload_grid is emitted from toolbar
				butts['reload'].clicked[bool].connect(lambda x: \
								                      self.parent().signal_reload_grid.emit())
##				signal = self.parent().signal_reload_grid
##				butts['reload'].clicked[bool].connect(
##				    lambda x: self.on_something_clicked('reload', signal=signal))

				# column vis menu
				menu = qshot.qgrid.menus.ColumnsMenu(self.buttonWidget,
								                     viewController.COLUMNS)
				def gagag(X):
					viewController.gridView.showHideColumn(X)
				menu.sig_showHideColumn.connect(gagag)
				butts['setColumnVisibility'].setMenu(menu)

####				def gagag(X):
####					viewController.gridView.showHideColumn(X)
##				callback = viewController.gridView.showHideColumn
##				menu.sig_showHideColumn.connect(
##				    lambda col: self.on_something_clicked('showHideColumn', callback, col))
##				butts['setColumnVisibility'].setMenu(menu)

				# groupingMenu
				menu = qshot.qgrid.menus.GroupingMenu(self.buttonWidget,
								                      viewController.COLUMNS, '', viewController.gridView)
				butts['setGrouping'].setMenu(menu)

				menu.sig_setGrouping.connect(   lambda *x: viewController.setGroupingNEW())
				menu.sig_setGroupingOff.connect(lambda *x: viewController.gridView.setGroupingOff(*x))
				menu.sig_expandGroups.connect(  lambda *x: viewController.gridView.expandGroups(*x))
				menu.sig_collapseGroups.connect(lambda *x: viewController.gridView.collapseGroups(*x))

			self.buttonWidget.viewSlider_thumbnails.valueChanged.connect(
				lambda x: self.signal_setThumbSize.emit(x))
			self.menuRow.viewSlider_thumbnails.valueChanged.connect(
				lambda x: self.signal_setThumbSize.emit(x))

			# ugly hack: Call controller from here, to hook up the signals etc
			viewController.setupViewButtons2(self)

		else:
			viewController.setupViewButtons(parent,
						                    button_grid       = self.buttons['setView_grid'],
						                    button_thumbnails = self.buttons['setviewLayout_box'],
						                    button_cards      = self.buttons['setView_cards'],
						                    button_visibility = self.buttons['setColumnVisibility'],
						                    button_grouping   = self.buttons['setGrouping'],
						                    thumbSlider       = self.buttonWidget.viewSlider_thumbnails)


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



class ViewButtonRow(QtGui.QFrame):
	def __init__(self, parent, config=None,
		         GROUPING_FIX_THIS=False,
		         direction='',
		         sliderBelow=False):#, page_type, config):
		super(ViewButtonRow, self).__init__(parent)
		self.DICT = self.__dict__
		self.config = config
		self.sliderBelow = sliderBelow
		self.GROUPING_FIX_THIS = GROUPING_FIX_THIS

		if sliderBelow:
			vertLayout = QtGui.QVBoxLayout()
			self.setLayout(vertLayout)

			self.mainLayout = QtGui.QHBoxLayout()
			self.add_items(direction)
			vertLayout.addLayout(self.mainLayout)
			vertLayout.addWidget(self.viewSlider_thumbnails)

			self.setContentsMargins(0,0,0,0)
			vertLayout.setMargin(0)
			self.mainLayout.setMargin(0)
		else:
			self.firstLayout = QtGui.QHBoxLayout(self)
			self.setLayout(self.firstLayout)

			self.shitWidget = QtGui.QWidget()
			self.firstLayout.addWidget(self.shitWidget)

			self.mainLayout = QtGui.QHBoxLayout()
			self.shitWidget.setLayout(self.mainLayout)
			self.GROUPING_FIX_THIS = GROUPING_FIX_THIS

			self.setContentsMargins(0,0,0,0) # ltrb
			self.firstLayout.setContentsMargins(0,0,0,0)
			self.shitWidget.setContentsMargins(0,0,0,0)
			self.mainLayout.setContentsMargins(0,0,0,0)

			self.add_items(direction)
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


	def add_items(self, direction):
		self.buttons = add_view_buttons(self, self.mainLayout,
				                        self.config, self.GROUPING_FIX_THIS,
				                        direction)

		self.buttons['setView_grid'].clicked[bool].connect(
			lambda x: self.hideSlider())
		self.buttons['setView_cards'].clicked[bool].connect(
			lambda x: self.showSlider())
		self.buttons['setviewLayout_box'].clicked[bool].connect(
			lambda x: self.showSlider())


	def _addSlider(self):
		slider = QtGui.QSlider(self)
		slider.setMinimumWidth(40)
		slider.setMaximumWidth(100)
		slider.setMinimum(20)
		slider.setMaximum(720)
		slider.setPageStep(1)
		slider.setValue(200)
		slider.setOrientation(QtCore.Qt.Horizontal)
		return slider

	def set_view_state(self, state, blockSignals=True):
		button = {'gridView': self.buttons['setView_grid'],
				  'boxView': self.buttons['setviewLayout_box'],
				  'cardView': self.buttons['setView_cards']}[state]
		button.blockSignals(blockSignals)
		button.setChecked(True)
		button.blockSignals(False)


	def set_viewButtons_visibility(self, state):
		for k in ('setView_grid', 'setView_cards', 'setviewLayout_box'):
			self.buttons[k].setVisible(state)



FLAT = False
ICON_SIZE = 'small'
class ViewButton(QtGui.QPushButton):
	def __init__(self, parent, icon, doc, flat=FLAT, size=ICON_SIZE):
		super(ViewButton, self).__init__(parent)
		self.DICT = self.__dict__
		self._flat = flat
		self.setStyleSheet(config_gui.look['stylesheets']['buttonMenu_noIndicator'])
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


	def enterEvent(self, e):
		super(ViewButton, self).enterEvent(e)
		if self._flat:
			self.setFlat(False)

	def leaveEvent(self, e):
		super(ViewButton, self).leaveEvent(e)
		if self._flat:
			self.setFlat(True)



class ViewMenuButton(QtGui.QPushButton):
	def __init__(self, parent):#, viewButtonRow):
		super(ViewMenuButton, self).__init__(parent)
		self.DICT = self.__dict__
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
	icondir = qshot.rootdir + '/qgrid/icons/' + ('10/','16/')[size=='large']
	icon = qicons.Icon(icondir+icon_on)
	if config_gui.SCHEME=='light':
		image = icon.getQImage()
		image.invertPixels(QtGui.QImage.InvertRgb)
		pixmap = QtGui.QPixmap(image)
		icon = QtGui.QIcon()
		icon.addPixmap(pixmap)
	else:
		icon = icon.getQIcon(disabled = (icondir+icon_disabled))
	button.setIcon(icon)


def add_view_buttons(slef, layout,config_page, GROUPING_FIX_THIS, direction=''):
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
		('reload',             'reload.png',                 'Reload',                             True, layout, False)]
	#if direction=='rightToLeft':
	#widgets.reverse()

	for objectName, icon, doc, flat, parentLayout, checkable in widgets:
		butt = ViewButton(slef, icon, doc, flat=flat)
		butt.setCheckable(checkable)
		buttons[objectName] = butt
		parentLayout.addWidget(butt)

		if not GROUPING_FIX_THIS and objectName=='setGrouping':
			butt.hide()

	buttons['setviewLayout_box'].setStyleSheet((
		'border-left: 1px solid transparent; '
		'border-right: 1px solid transparent; '
		'border-radius: 0px;'))
	buttons['setView_grid'].setChecked(True)

	buttong = QtGui.QButtonGroup(slef)
	for i, butt in enumerate(
		['setView_grid', 'setviewLayout_box', 'setView_cards']):
		buttong.addButton(buttons[butt])
		radius = (
			'border-top-left-radius: 4px;border-bottom-left-radius: 4px;',
			'',
			'border-top-right-radius: 4px;border-bottom-right-radius: 4px;')[i]
		buttons[butt].setStyleSheet(config_gui.look['stylesheets']['viewButtons'] % radius)

	return buttons

