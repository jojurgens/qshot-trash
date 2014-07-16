import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.configg.gui as config_gui

utf = str
class ViewButtonRow(QtGui.QFrame):

	def __init__(self, parent, config=None, GROUPING_FIX_THIS=False):#, page_type, config):
		super(ViewButtonRow, self).__init__(parent)
		self.config = config
		self.setContentsMargins(0,0,0,0) # ltrb
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.GROUPING_FIX_THIS = GROUPING_FIX_THIS

		self.add_items()

	def hideEvent(self, event):
		super(ViewButtonRow, self).hideEvent(event)

#	def showEvent(self, event):
#		super(ViewButtonRow, self).showEvent(event)

	def add_items(self):
		self.buttons = add_view_buttons(
		             self, self.mainLayout, self.config, self.GROUPING_FIX_THIS)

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
		#self.__debug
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
		self.set_view_icon(self, icon)


	def set_view_icon(self, button, icon_on, icon_disabled='', size=ICON_SIZE):
		icondir = qshot.rootdir + '/qgrid/icons/' + ('10/','16/')[size=='large']
		icon = qicons.Icon(icondir+icon_on)
		if config_gui.SCHEME=='white':
			image = icon.getQImage()
			image.invertPixels(QtGui.QImage.InvertRgb)
			pixmap = QtGui.QPixmap(image)
			icon = QtGui.QIcon()
			icon.addPixmap(pixmap)
		else:
			icon = icon.getQIcon(disabled = (icondir+icon_disabled))
		button.setIcon(icon)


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

def add_view_buttons(slef, layout,config_page, GROUPING_FIX_THIS):
	slef.viewLabel = QtGui.QLabel('View:')
	slef.viewLabel.setStyleSheet('color:rgb(175,175,175)')
	layout.addWidget(slef.viewLabel)

	slef.viewSlider_thumbnails = slef._addSlider()
	layout.addWidget(slef.viewSlider_thumbnails)
	qth.createSpacer(slef.mainLayout, 1, 10, False)

	buttonLayout = QtGui.QHBoxLayout()
	buttonLayout.setSpacing(0)
	layout.addLayout(buttonLayout)

	buttons = {}
	for objectName, icon, doc, flat, parentLayout, checkable in (
        ('setView_grid',       'columns-darkbg.png',         'Show grid view',                     False, buttonLayout, True),
        ('setviewLayout_box',  'thumbnails-darkbg.png',      'Show thumbnails view',               False, buttonLayout, True),
        ('setView_cards',      'cards_darkbg.png',           'Show card view (Thumbnail/Info boxes))', False, buttonLayout, True),
        ('setColumnVisibility','columnVisibility-darkbg-arrow.png','Set columns visibility',       True, layout, False),
        ('setGrouping',        'grouping-darkbg-arrow.png',        'Set grouping',                 True, layout, False),
        ('reload',             'reload.png',                 'Reload',                             True, layout, False),
        ):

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