import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.icons as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.gui.widgets as widgets

import qshot.loggers
import qshot.config as CONFIG
import qshot.config2 as config2

button_stylesheet = '''
        QPushButton:pressed {
            background-color: #3c3c3c;
        }
        QPushButton::menu-indicator {
            image: url(:ice.png);
            subcontrol-origin: padding;
            subcontrol-position: right bottom;
            left: 6px;
        }
        QPushButton::menu-indicator:pressed, QPushButton::menu-indicator:open {
            position: relative;
            top: 12px; left: 12px; /* shift the arrow by 2 px */
        }
    '''



class ToolBar(QtGui.QToolBar):
	signal_reload_grid = QtCore.pyqtSignal()
	signal_open_dir = QtCore.pyqtSignal()
	signal_create = QtCore.pyqtSignal()
	signal_command = QtCore.pyqtSignal(str, dict)

	def __init__(self, parent,
	             page_type = '',
	             project = '',
	             DADDY_DECREPATE  =  None,
	             config_global = None,
	             config_page = None,
	             view_controller = None):#, projectname_decrepate=''):
		super(ToolBar, self).__init__(parent)
		self.DICT = self.__dict__
		self.view_controller = view_controller
		self.page_type = page_type
		self.config_global = config_global
		self.config_page = config_page or {'page_type':''}
		self.project = project
		self.DADDY = DADDY_DECREPATE

		self.mainLayout = self
		self.add_items_first()
		self.add_items()
		self.add_spacer(1,1,True)
		self.add_view_buttons()

		for widget in self.__dict__.values():
			if hasattr(widget, 'setFocusPolicy') and not isinstance(widget, QtGui.QLineEdit):
				widget.setFocusPolicy(Qt.NoFocus)

	def add_spacer(self, width, height, expanding):
		add_spacer(self.mainLayout, width, height, expanding)

	def add_items_first(self):
		self._add_create_button()
		self._add_open_dir_button()

	def add_items(self):
		pass

	def _add_create_button(self, force=False):
		if force or self.config_page['page_type'] in config2.pages['has_add_entity']:
			butt = widgets.FlatHoverButt(self,
			                             icon=qicons.actions.new.getQIcon())
			butt.clicked[bool].connect(self.signal_create)
			self.mainLayout.addWidget(butt)

	def _add_open_dir_button(self, force=False):
		if force or self.config_page['page_type'] in config2.pages['has_open_dir']:
			butt = widgets.FlatHoverButt(self,
			                             icon=qicons.actions.nounproject_folder_open.getQIcon())
			butt.clicked[bool].connect(self.signal_open_dir)
			self.mainLayout.addWidget(butt)


	def add_playback_menu(self):
		from qshot.gui.pages.playback import PlaybackOptionsMenu
		self.playback_menu_button = butt = widgets.FlatHoverButt(self, 'Playback',
		                                                   tip='Rv playback settings')
		self.playback_menu_button.setMenu(PlaybackOptionsMenu(self, self.config_global))
		self.mainLayout.addWidget(self.playback_menu_button)
		#butt.setFlat(True)
		return self.playback_menu_button


	def add_view_buttons(self):
		if not self.view_controller:
			raise Exception('Cannot add view buttons unless view instance is passed to constructor')
		self.add_spacer(1,1,True)

		self.view_buttons = ViewButtonRow(self)
		self.mainLayout.addWidget(self.view_buttons)

		BUTTONS = self.view_buttons.buttons # oh dear
		self.view_controller.setupViewButtons(self,
		    button_grid       = BUTTONS['setView_grid'],
		    button_thumbnails = BUTTONS['setviewLayout_box'],
		    button_cards      = BUTTONS['setView_cards'],
		    button_visibility = BUTTONS['setColumnVisibility'],
		    button_grouping   = BUTTONS['setGrouping'],
		    thumbSlider       = self.view_buttons.viewSlider_thumbnails)


class _PlaybackButtons(object):
	#__debug = register_logger(_LOGNAME+'._ToolbarButtons').debug
	#__signal = register_logger(_LOGNAME+'._ToolbarButtons.signals').warn

	def add_play_button(self, owner, layout, label='Play', w=25, h=20): # w 60
		self.play_button = make_iconbutton(owner, layout, label,
		                                   qicons2.film.play_darktheme,
		                                   self._emit_play,
		                                   #iconWidth=18, iconHeight=18,
		                                   tooltip = 'Play Sequence in Rv (Control+Spacebar)')
		return self.play_button


	def add_play_selected_button(self, owner, layout, label='Play Selected', w=25, h=20):
		self.play_selected_button = make_iconbutton(
		                                owner, layout, label,
		                                qicons2.film.play_smallArrow_darktheme,
		                                self._emit_play_selected,
		                                tooltip = 'Play Selected Shots in Rv (Spacebar)')
		return self.play_selected_button


	def add_play_both_button(self, owner, layout, label='Play Selected', w=25, h=20):
		self.play_selected_button = make_iconbutton(
		                                owner, layout, label,
		                                qicons2.film.play_versions_darktheme_16,
		                                self._emit_play_both_solan_hack,
		                                tooltip = 'Play Selected Shots in Rv (Spacebar)')
		return self.play_selected_button

	def _emit_play(self, *x):
		#self.__signal('emit play')
		self.play.emit()

	def _emit_play_selected(self, *x):
		#self.__signal('emit play_selected')
		self.play_selected.emit()

	def _emit_play_both_solan_hack(self, *x):
		#self.__signal('emit play_both_solan_hack')
		self.play_both_solan_hack.emit()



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
		self.setStyleSheet(button_stylesheet)

	def set_view_icon(self, button, icon_on, icon_disabled='', size=ICON_SIZE):
		icondir = qshot.rootdir + '/qgrid/icons/' + ('10/','16/')[size=='large']
		icon = qicons.Icon(icondir+icon_on)
		if CONFIG.SCHEME=='white':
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
		self.buttons = add_view_buttons(self, self.mainLayout, self.config, self.GROUPING_FIX_THIS)

		#self.button_setView_grid.setChecked(True)

##		self.buttons['setView_grid'].setShortcut('g')
##		self.buttons['setviewLayout_box'].setShortcut('b')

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



def add_view_buttons(slef, layout,config_page, GROUPING_FIX_THIS):
	slef.viewLabel = QtGui.QLabel('View:')
	slef.viewLabel.setStyleSheet('color:rgb(175,175,175)')
	layout.addWidget(slef.viewLabel)

	slef.viewSlider_thumbnails = slef._addSlider()
	layout.addWidget(slef.viewSlider_thumbnails)
	add_spacer(slef.mainLayout, 1, 10, False)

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

		if CONFIG.SCHEME == 'white':
			buttons[butt].setStyleSheet("""
			QPushButton {
			     border: 1px solid rgb(150,150,150);
			     %s
			     min-width: 30px;
			     min-height: 18px;
			     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
			                            stop: 0 rgb(240,240,240), stop: 1 rgb(230,230,230));
			 }

			   QPushButton:checked {
			     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
			                                       stop: 0 rgb(220,220,220), stop: 1 rgb(210,210,210));
			 }""" % radius)
		else:
			buttons[butt].setStyleSheet("""
			QPushButton {
			     border: 1px solid rgb(50,50,50);
			     %s
			     min-width: 30px;
			     min-height: 18px;
			     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
			                            stop: 0 rgb(70,70,70), stop: 1 rgb(60,60,60));
			 }

			   QPushButton:checked {
			     background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
			                                       stop: 0 rgb(63,63,63), stop: 1 rgb(51,51,51));
			 }""" % radius)

	return buttons


def add_spacer(parent, width, height, expanding):
	#return qth.makeSpacer(parent, width, height, expanding)
	sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
	if isinstance(parent, QtGui.QToolBar):
		spacer = QtGui.QWidget()
		spacer.setSizePolicy(sizePolicy, QtGui.QSizePolicy.Fixed)
		parent.addWidget(spacer)
	else:
		spacer = QtGui.QSpacerItem(width, height, sizePolicy)
		parent.addItem(spacer)
	return spacer


def make_iconbutton(owner, layout, text, iconPath, signal=None,
                    flat=True, iconWidth=16, iconHeight=16, enabled=True, tooltip='',
                    width=None, height=None, focusPolicy=Qt.NoFocus):
	#self.__debug('')
	button = widgets.FlatHoverButt(owner)
	button.setText(text)

	if iconPath:
		button.setIcon(QtGui.QIcon(iconPath))
		button.setIconSize(QtCore.QSize(iconWidth, iconHeight))

	if layout is not None:
		layout.addWidget(button)

	if signal is not None:
		button.clicked[bool].connect(signal)

	button.setFlat(flat)
	button.setEnabled(enabled)

	if width:
		button.setMinimumWidth(width)
		button.setMaximumWidth(width)
	if height:
		button.setMinimumHeight(height)
		button.setMaximumHeight(height)

	if tooltip:
		button.setToolTip(tooltip)
		button.setStatusTip(tooltip)

	return button



