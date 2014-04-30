import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth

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
		#self.projectname = projectname_decrepate
		try:
			if width:
				self.setFixedWidth(width)
			if height:
				self.setFixedHeight(height)
			if color:
				self.setStyleSheet("background-color: rgb(%i,%i,%i);"%(color,color,color))
		except:
			pass

		self.mainLayout = self
		self.add_items()
		self.add_spacer(1,1,True)
		self.add_view_buttons()

		for widget in self.__dict__.values():
			if hasattr(widget, 'setFocusPolicy'):
				widget.setFocusPolicy(Qt.NoFocus)

	def add_spacer(self, width, height, expanding):
		add_spacer(self.mainLayout, width, height, expanding)

	def add_items(self):
		self._add_create_button()
		self._add_open_dir_button()

	def _add_create_button(self, force=False):
		if force or self.config_page['page_type'] in config2.pages['has_add_entity']:
			butt = QtGui.QPushButton('')
			butt.setFlat(True)
			butt.setIcon(qicons.actions.new.getQIcon())
			butt.clicked[bool].connect(self.signal_create)
			self.mainLayout.addWidget(butt)

	def _add_open_dir_button(self, force=False):
		if force or self.config_page['page_type'] in config2.pages['has_open_dir']:
			butt = QtGui.QPushButton('')
			butt.setFlat(True)
			butt.setIcon(qicons.actions.nounproject_folder_open.getQIcon())
			butt.clicked[bool].connect(self.signal_open_dir)
			self.mainLayout.addWidget(butt)

##		if self.view_controller:
##			self.add_spacer(1,1,True)
##			self.add_view_buttons()


	def add_playback_menu(self):
		self.playback_menu_button = butt = QtGui.QPushButton('Playback')
		self.playback_menu_button.setMenu(PlaybackOptions(self, self.config_global))
		self.mainLayout.addWidget(self.playback_menu_button)
		return self.playback_menu_button

	def add_view_buttons(self):
		if not self.view_controller:
			raise Exception('Cannot add view buttons unless view instance is passed to constructor')
		self.add_spacer(1,1,True)

		# ViewButtons dont need entity_type, config_global, do they?
		# But shouldnt we set button visibility righ there? if so, tehy need PAGE config
		#config_page_HACK = {'viewLayout_card': TR}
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



FLAT = False
ICON_SIZE = 'small'
class ViewButton(QtGui.QPushButton):
	def __init__(self, parent, icon, doc, flat=FLAT, size=ICON_SIZE):
		super(ViewButton, self).__init__(parent)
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

		#self.setMouseTracking(True)
		#self.setStyleSheet(stylesheet_button)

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
##	signal_setView_grid = QtCore.pyqtSignal()
##	signal_setviewLayout_box = QtCore.pyqtSignal()
##	signal_reload_grid = QtCore.pyqtSignal()

	def __init__(self, parent, config=None, GROUPING_FIX_THIS=False):#, page_type, config):
		super(ViewButtonRow, self).__init__(parent)
		#self.page_type = page_type
		self.config = config
		self.setContentsMargins(0,0,0,0) # left top right bottom
		#hore = QtGui.QVBoxLayout(self)
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.GROUPING_FIX_THIS = GROUPING_FIX_THIS
		#self.setMaximumWidth(380)

		self.add_items()

##	def hideEvent(self, event):
##		#super(ViewButtonRow, self).hideEvent(event)
##		prinxt 'ViewButtonRow hideEvent', self.width()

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

##	def request_reload_WTF(self, *x):
##		self.setCursor(Qt.BusyCursor)
##		QtCore.QTimer.singleShot(500, lambda: self.setCursor(Qt.ArrowCursor))
##		self.parent().signal_reload_grid.emit()



	def _addSlider(self):
		slider = QtGui.QSlider(self)
		slider.setFixedWidth(100)
		#slider.setMaximumSize(QtCore.QSize(100, 15))
		#slider.setMinimumSize(QtCore.QSize(50, 15))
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
##		if not config_page.get('viewLayout_card') and objectName=='setView_cards':
##			setattr(slef, 'button_'+objectName, None)
##			buttons['setView_cards'] = None
##			continue
		butt = ViewButton(slef, icon, doc, flat=flat)
		butt.setCheckable(checkable)
		#setattr(slef, 'button_'+objectName, butt)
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
	button = QtGui.QPushButton(owner)
	button.setText(text)

	if iconPath:
		button.setIcon(QtGui.QIcon(iconPath))
		button.setIconSize(QtCore.QSize(iconWidth, iconHeight))

	if layout is not None:
		layout.addWidget(button)

	if signal is not None:
##			def iconbutton_emit(name, signal):
##				self.__signal("button '%s' emit %s" % (name, signal))
##				signal.emit()
##			button.clicked[bool].connect(lambda n=text,  sig=signal: iconbutton_emit(n, sig))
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




class PlaybackOptions(QtGui.QMenu):

	def __init__(self, parent, config_global):
		super(PlaybackOptions, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.config_global = config_global

		self.actions = {}
		actionGroup_proxy_fullres = QtGui.QActionGroup(self, enabled=True)
		actionGroup_proxy_fullres.setExclusive(True)
		actionGroup_rvpush = QtGui.QActionGroup(self, enabled=True)
		actionGroup_rvpush.setExclusive(True)

		def add_action(label, rv_options_key, action_group, callback, enabled=True, checked=False):
			action = qth.makeAction(self, label, callback, checkable=True, checked=checked)
			self.actions[rv_options_key] = action
			if action_group:
				action_group.addAction(action)
			self.addAction(action)
			action.setEnabled(enabled)
			return action


##		add_action('Play Fullscreen', 'fullscreen', None,
##		           lambda x: self.set_rv_option('fullscreen', x),
##		           enabled=True)
		# audio
		add_action('Load Audio', 'audio', None,
		           lambda x: self.set_rv_option('audio', x))
		qth.makeAction(self, 'Set Audio Offset...', self.set_audio_offset)
		self.addSeparator()

		# proxy
		add_action('Use Proxy (jpg/png)',   'proxy', actionGroup_proxy_fullres,
		           lambda x: self.set_rv_option('format', 'proxy'),
		           checked=self.config_global['playback']['format']!='fullres')

		# fullres
		add_action('Use Fullres (exr/dpx)', 'fullres', actionGroup_proxy_fullres,
		           lambda x: self.set_rv_option('format', 'fullres'),
		           checked=self.config_global['playback']['format']=='fullres')
		self.addSeparator()

		# rvpush_new
		add_action('Play in New Player', 'rvpush_new', actionGroup_rvpush,
		           lambda x: self.set_rv_option('rvpush', ''))

		# rvpush_replace
		add_action('Replace in Current Player', 'rvpush_replace', actionGroup_rvpush,
		           lambda x: self.set_rv_option('rvpush', 'set'))

		# rvpush_merge
		add_action('Merge with Currently Playing', 'rvpush_merge', actionGroup_rvpush,
		           lambda x: self.set_rv_option('rvpush', 'merge'))
		self.addSeparator()

		# quicktime_in_rv
		quicktime = add_action('Play Quicktimes in Rv', 'quicktime_in_rv', None,
		                       lambda x: self.set_rv_option('quicktime_in_rv', x))
		quicktime.setChecked(self.config_global['playback']['quicktime_in_rv'])

		# session_beta
		quicktime = add_action('Fancy Playback Beta', 'session_beta', None,
		                       lambda x: self.set_rv_option('session_beta', x))
		quicktime.setChecked(self.config_global['playback']['session_beta'])


		if self.parent().config_page['projectname']=='rulletrappen':
			self._RULLETRAPPEN_play_movie()

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-2232')

	def set_audio_offset(self, *x):
		import qshot.gui.misc as misc
		misc.audioPrompt(self)

	def _RULLETRAPPEN_play_movie(self):
		self.addSeparator()
		def play_rv_movie():
			os.startfile('N:/rulletrappen/editorial/rv/rulletrappen_anim.rv')
		def play_quicktime_movie():
			from qshot import Path
			files = sorted(Path('N:/rulletrappen/editorial').files('rulletrappen_*_2013*.mov'))
			os.startfile(files[-1])
		qth.makeAction(self, 'Play Whole Movie (Rv)', play_rv_movie, qicons.apps.rv)
		qth.makeAction(self, 'Play Whole Movie (Quciktime)', play_quicktime_movie, qicons.apps.quicktime)

##		self.addSeparator()
##
##		qth.makeAction(self, 'Play Latest Approved')
##		qth.makeAction(self, 'Play Newest')
##		qth.makeAction(self, 'Play Newest - Including Unfinished')
##		qth.makeAction(self, 'Play Last Alphabetically')
##		qth.makeAction(self, 'Play All')
##		qth.makeAction(self, 'Play All Stacked')


	def set_rv_option(self, what, value, blockSignals=False):
		self.config_global['playback'][what] = value
		if not blockSignals:
			self.update()

##	def update(self):
##		import qshot.gui.toolbar_scratch as scratch
##		reloax(scratch)
##		scratch.update(self)
	def update(self):
		options = self.config_global['playback']
		#self.actions['fullscreen'].setChecked(options['fullscreen']=='fullscreen')
		#self.actions['fullscreen'].setEnabled(options['rvpush'] in (None,''))

		self.actions['audio'].setChecked(options['audio'])
		self.actions['audio'].setDisabled(options['rvpush']=='merge')
##		if options['audio']:
##			self.actions['rvpush_new'].setChecked(True)
##			self.actions['rvpush_replace'].setDisabled(True)
##			self.actions['rvpush_merge'].setDisabled(True)
##			self.set_rv_option('rvpush', '', blockSignals=True)
##		else:
##			self.actions['rvpush_replace'].setEnabled(True)
##			self.actions['rvpush_merge'].setEnabled(True)
##			self.actions['rvpush_new'].setChecked(options['rvpush']=='')
##			self.actions['rvpush_replace'].setChecked(options['rvpush']=='set')
##			self.actions['rvpush_merge'].setChecked(options['rvpush']=='merge')

		self.actions['proxy'].setChecked(options['format']!='fullres')
		self.actions['fullres'].setChecked(options['format']=='fullres')

	def showEvent(self, event):
		self.update()