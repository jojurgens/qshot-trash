import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as QCONFIG
import qshot.configg.gui as config_gui

WIDTH = 193
WIDTH_W_SLIDER = 298
utf = str
INDIVIDUAL_BUTTONS = True

class ViewButtonsController(QtCore.QObject):
	def __init__(self, parent, viewController):
		super(ViewButtonsController, self).__init__(parent)

		self.menuButton = ViewMenuButton(parent)
		self.menuButton.setVisible(QCONFIG.ALPHA)
		self.buttonWidget = self.view_buttons = ViewButtonRow(parent)
		self.buttons = self.buttonWidget.buttons
		self.menu = self.menuButton._menu

		#BUTTONS = self.buttonWidget.buttons # oh dear
		viewController.setupViewButtons(parent,
	        button_grid       = self.buttons['setView_grid'],
	        button_thumbnails = self.buttons['setviewLayout_box'],
	        button_cards      = self.buttons['setView_cards'],
	        button_visibility = self.buttons['setColumnVisibility'],
	        button_grouping   = self.buttons['setGrouping'],
	        thumbSlider       = self.buttonWidget.viewSlider_thumbnails)


class ViewButtonRow(QtGui.QFrame):
	hidden = QtCore.pyqtSignal()
	shown  = QtCore.pyqtSignal()

	def __init__(self, parent, config=None, GROUPING_FIX_THIS=False, direction=''):#, page_type, config):
		super(ViewButtonRow, self).__init__(parent)
		self.config = config
		#self.setStyleSheet('background-color:pink')

		self.firstLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.firstLayout)

		#self.firstLayout.addLayout(self.mainLayout)
		self.shitWidget = QtGui.QWidget()
		self.firstLayout.addWidget(self.shitWidget)

		self.mainLayout = QtGui.QHBoxLayout()
		self.shitWidget.setLayout(self.mainLayout)
		self.GROUPING_FIX_THIS = GROUPING_FIX_THIS

		#self.setMinimumWidth(WIDTH)
		self.setContentsMargins(0,0,0,0) # ltrb
		self.firstLayout.setContentsMargins(0,0,0,0)
		self.shitWidget.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)

		self.add_items(direction)

##	if QCONFIG.VIEWBUTTONS==1:
##		def hideEvent(self, event):
##			#self.setMinimumWidth(self.width())
##			super(ViewButtonRow, self).hideEvent(event)
##			self.hidden.emit()
##
##		def showEvent(self, event):
##			super(ViewButtonRow, self).showEvent(event)
##			self.shown.emit()
##
##		def resizeEvent(self, e):
##			super(ViewButtonRow, self).resizeEvent(e)
##			print self.width()


	def add_items(self, direction):
		self.buttons = add_view_buttons(self, self.mainLayout,
		                                self.config, self.GROUPING_FIX_THIS,
		                                direction)

		self.buttons['setView_grid'].clicked[bool].connect(
		    lambda x: self.viewSlider_thumbnails.hide())
		self.buttons['setView_cards'].clicked[bool].connect(
		    lambda x: self.viewSlider_thumbnails.show())
		self.buttons['setviewLayout_box'].clicked[bool].connect(
		    lambda x: self.viewSlider_thumbnails.show())

		self.buttons['reload'].clicked[bool].connect(lambda x: \
		                                self.parent().signal_reload_grid.emit())


	def _addSlider(self):
		slider = QtGui.QSlider(self)
		slider.setFixedWidth(100)
		slider.setMinimum(30)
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
		self._flat = flat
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

##	def mouseEvent(self, event):
##		pos = event.pos()
##		posX, posY = pos.x(), pos.y()
##		prinxt event, posX, posY


##	def eventFilter(self, source, event):
##		prinxt 'eventFilter', source, event
##		if event.type() == QtCore.QEvent.MouseMove:
##			if event.buttons() == QtCore.Qt.NoButton:
##				pos = event.pos()
##				prinxt('x: %d, y: %d' % (pos.x(), pos.y()))
##			else:
##				pass # do other stuff
##		return super(ViewButton, self).eventFilter(source, event)
##
##	def showPopupMessage(self, text, timeout=1000):
##		from qshot.qt.gpl.message import PopupMessageWidget
##
##		if not getattr(self, 'popup', None):
##			self.popup = PopupMessageWidget(self)
##		self.popup.showMessage('FiskeFett', timeout=timeout)
##
##		left_pos = (self.width()/2) - (self.popup.width()/2)
##		self.popup.updatePosition(QtCore.QPoint(left_pos, -20))
##		return self.popup
##
##	def hide_info_popup(self):
##		if getattr(self, 'popup'):
##			self.popup.hide()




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
	#slef.viewLabel = QtGui.QLabel('View:')
	#slef.viewLabel.setStyleSheet('color:rgb(175,175,175)')
	#layout.addWidget(slef.viewLabel)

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



class ViewMenuButton(QtGui.QPushButton):
	def __init__(self, parent):#, viewButtonRow):
		super(ViewMenuButton, self).__init__(parent)
		self._hasButtonRow = False
		#self.setLayoutDirection(Qt.RightToLeft)
		#if INDIVIDUAL_BUTTONS:
		#	self.setLayoutDirection(Qt.RightToLeft)
		#self._viewButtonRow = viewButtonRow
		#self._viewButtonRow_initialLayout = viewButtonRow.layout()
		self._menu = ViewWidgetMenu(parent)
		#self.setMenu(self._menu)
		self.setStyleSheet('color:rgb(175,175,175)')
		self.setMaximumHeight(25)
##		viewButtonRow.hidden.connect(self.onRowHide)
##		viewButtonRow.shown.connect(self.onRowShow)

		#set_view_icon(self, 'columns-darkbg.png')
		#self.hide()

	def setActive(self, state):
		if state is False and self._hasButtonRow:
			#self.setStyleSheet('background-color:grey')
			#v = self._viewButtonRow
##			self._viewButtonRow.firstLayout.addLayout(
##			    self._viewButtonRow.mainLayout)

			self.setFlat(True)
			self.setIcon(QtGui.QIcon())
			self.setText("View:")
			self.setMaximumWidth(35)
			self.setMenu(None)
			self._hasButtonRow = False
			#QtGui.QApplication.processEvents()
		elif state is True and self._hasButtonRow is False:
			#self.setStyleSheet('background-color:fuchsia')
##			v = self._viewButtonRow
##			lay = self._menu._layout
##			lay.addWidget(v.shitWidget)

			self.setMenu(self._menu)
			self.setFlat(False)
			set_view_icon(self, 'columns-darkbg.png')
			self.setText("")
			self.setMaximumWidth(45)
			self._hasButtonRow = True

	def onRowHide(self):
		print 'onRowHide'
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

			#self._menu._layout.addWidget()
			self._hasButtonRow = True
			self.show()

	def onRowShow(self):
		print 'onRowShow'
		if self._hasButtonRow:
			self._hasButtonRow = False
			self._viewButtonRow.firstLayout.addLayout(
			    self._viewButtonRow.mainLayout)
			self.hide()


class ViewWidgetMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(ViewWidgetMenu, self).__init__(parent)

		self.viewButtonRow = ViewButtonRow(self, direction='rightToLeft')
		self.viewButtonRow.setContentsMargins(10,5,10,5) # ltrb

##		self._widget = QtGui.QWidget(self)
##		self._layout = QtGui.QHBoxLayout(self._widget)
##		self._widget.setLayout(self._layout)

##		self._layout.setSpacing(0)
		#self._layout.addWidget(QtGui.QPushButton('aaa'))

		#qth.makeAction(self, 'aaaaa')
		widgetAction = QtGui.QWidgetAction(self)
		widgetAction.setDefaultWidget(self.viewButtonRow)
		self.addAction(widgetAction)




class ViewMenuButton2(QtGui.QPushButton):
	def __init__(self, parent, viewButtonRow):
		super(ViewMenuButton2, self).__init__(parent)
		self._menu = ViewWidgetMenu2(parent, viewButtonRow)
		self.setMenu(self._menu)
		set_view_icon(self, 'columns-darkbg.png')

class ViewWidgetMenu2(QtGui.QMenu):
	def __init__(self, parent, viewButtonRow):
		super(ViewWidgetMenu2, self).__init__(parent)

		self.viewButtonRow = ViewButtonRow(self)
		self.viewButtonRow.setContentsMargins(10,5,10,5) # ltrb
		#self.viewButtonRow = viewButtonRow
		#viewButtonRow.setContentsMargins(10,5,10,5) # ltrb

		widgetAction = QtGui.QWidgetAction(self)
		widgetAction.setDefaultWidget(self.viewButtonRow)
		self.addAction(widgetAction)



