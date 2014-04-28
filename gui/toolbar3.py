import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth

import qshot.loggers
import qshot.config as CONFIG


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


class OldEntityToolBar(QtGui.QScrollArea):
	button_size = (30,30)
	play = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export = QtCore.pyqtSignal()
	step_selected = QtCore.pyqtSignal(str)
	show_panel = QtCore.pyqtSignal(str)


	__logname = 'qgui.toolbars.EntityToolBar'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self,
	             parent,
	             owner = None,
	             etype='',
	             steps=None,
	             projectname='',
	             width=None,
	             height = 27,
	             horizontal = True,
	             background_color = '',
	             app_id=None): #self.centralwidget
		super(OldEntityToolBar, self).__init__(parent)
		self.__debug('')

		self.owner = owner
		self._app_id = app_id
		self.steps = steps
		self.things = {}
		self.projectname = projectname
		self.entity_type = etype # TODO: toolbar entity_type only needed by MiscToolbar

		height = height or 16777215
		width = width or 16777215
		self.setMaximumSize(QtCore.QSize(width, height))

		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setWidgetResizable(True)
		self.setContentsMargins(0,0,0,0) # left top right bottom

		self.setupUi(height, width, horizontal)

		self.add_items()
		self._set_focusPolicy()


	def setupUi(self, height, width, horizontal, background_color=''):
		self.scrollAreaWidgetContents = QtGui.QWidget()
		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, width, height+5))
		self.scrollAreaWidgetContents.setMaximumSize(QtCore.QSize(width, height+15))
		self.setWidget(self.scrollAreaWidgetContents)

		self.layout = QtGui.QHBoxLayout(self.scrollAreaWidgetContents)
		self.layout.setMargin(0)
		self.layout.setSpacing(0)

		if CONFIG.debug['show_layout_labels']:
			self.layout.addWidget(QtGui.QLabel('EntityToolbar.layout'))


	def _set_focusPolicy(self, policy=Qt.NoFocus):
		for thing in vars(self).values():
			if isinstance(thing, QtGui.QPushButton):
				try:
					thing.setFocusPolicy(policy)
				except:
					pass

	def add_items(self):
		raise Exception('Must be implemented by child class')

	def add_spacer(self, parent, width, height, expanding):
		sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
		spacer = QtGui.QSpacerItem(width, height, sizePolicy)
		parent.addItem(spacer)
		return spacer


	def make_iconbutton(self, *args, **kwargs):
		kwargs['width'] = kwargs.get('width') or self.button_size[0]
		kwargs['height'] = kwargs.get('height') or self.button_size[1]
		return make_iconbutton(*args, **kwargs)


	def get_selected_rows(self):
		return self.DADDY.view().getSelected()



class ToolBar(QtGui.QToolBar):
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
		self.config_page = config_page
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

	def add_spacer(self, width, height, expanding):
		add_spacer(self.mainLayout, width, height, expanding)

	def add_items(self):
		pass
##		if self.view_controller:
##			self.add_spacer(1,1,True)
##			self.add_view_buttons()


	def add_playback_menu(self):
		butt = QtGui.QPushButton('Playback Options')
		butt.setMenu(PlaybackOptions(self, self.config_global))
		self.mainLayout.addWidget(butt)
		return butt

	def add_view_buttons(self):
		if not self.view_controller:
			raise Exception('Cannot add view buttons unless view instance is passed to constructor')
		self.add_spacer(1,1,True)

##		# UGLY FUSKC FIX THIS
##		if hasattr(self, 'entity_type'):
##			ENTITY_TYPE_CLEAN_THIS = self.entity_type
##		else:
##			ENTITY_TYPE_CLEAN_THIS = self.page_type

##		if ENTITY_TYPE_CLEAN_THIS:
##			if hasattr(self, 'globalGridConfig'):
##				GLOBAL_GRID = self.globalGridConfig
##			else:
##				GLOBAL_GRID = {}

		# ViewButtons dont need entity_type, globalGridGonfig, do they?
		# But shouldnt we set button visibility righ there? if so, tehy need PAGE config
		#config_page_HACK = {'viewLayout_card': TR}
		self.view_buttons = ViewButtonRow(self)
##		config_page_HACK)
####			                                  #ENTITY_TYPE_CLEAN_THIS,
####			                                  GLOBAL_GRID)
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

		self.setMouseTracking(True)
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

	def mouseEvent(self, event):
		pos = event.pos()
		posX, posY = pos.x(), pos.y()
		print event, posX, posY

	def eventFilter(self, source, event):
		print 'eventFilter', source, event
		if event.type() == QtCore.QEvent.MouseMove:
			if event.buttons() == QtCore.Qt.NoButton:
				pos = event.pos()
				print('x: %d, y: %d' % (pos.x(), pos.y()))
			else:
				pass # do other stuff
		return super(ViewButton, self).eventFilter(source, event)


utf = str
class ViewButtonRow(QtGui.QFrame):
	setView_grid = QtCore.pyqtSignal()
	setviewLayout_box = QtCore.pyqtSignal()

	def __init__(self, parent, config=None):#, page_type, config):
		super(ViewButtonRow, self).__init__(parent)
		#self.page_type = page_type
		self.config = config
		self.setContentsMargins(0,0,0,0) # left top right bottom
		#hore = QtGui.QVBoxLayout(self)
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		#self.setMaximumWidth(380)

		self.add_items()

	def hideEvent(self, event):
		#super(ViewButtonRow, self).hideEvent(event)
		print 'ViewButtonRow hideEvent', self.width()

	def showEvent(self, event):
		super(ViewButtonRow, self).showEvent(event)
		print 'ViewButtonRow showEvent', self.width()

	def add_items(self):
		self.buttons = add_view_buttons(self, self.mainLayout, self.config)

		#self.button_setView_grid.setChecked(True)

		self.buttons['setView_grid'].setShortcut('g')
		self.buttons['setviewLayout_box'].setShortcut('u')

		self.buttons['setView_grid'].clicked.connect(
		    lambda x: self.viewSlider_thumbnails.hide())
		self.buttons['setviewLayout_box'].clicked.connect(
		    lambda x: self.viewSlider_thumbnails.show())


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



def add_view_buttons(slef, layout,config_page):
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
        ('setColumnVisibility','columnVisibility-darkbg-arrow.png','Set columns visibility',             True, layout, False),
        ('setGrouping',        'grouping-darkbg-arrow.png',        'Set grouping',                       True, layout, False)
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
	buttons['setviewLayout_box'].setStyleSheet((
	    '{border-left: 1px solid transparent; '
	    ' border-right: 1px solid transparent; '
	    ' border-radius:0px;}'))
	buttons['setView_grid'].setChecked(True)
	print 'BUTTON DONE'
	buttong = QtGui.QButtonGroup(slef)
	for i, butt in enumerate(
	    ['setView_grid', 'setviewLayout_box', 'setView_cards']):
		buttong.addButton(buttons[butt])
		radius = (
		    'border-top-left-radius: 4px;border-bottom-left-radius: 4px;',
		    '',
		    'border-top-right-radius: 4px;border-bottom-right-radius: 4px;')[i]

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
##			button.clicked.connect(lambda n=text,  sig=signal: iconbutton_emit(n, sig))
		button.clicked.connect(signal)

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


##		add_action('Play Fullscreen', 'fullscreen', None,
##		           lambda x: self.set_rv_option('fullscreen', x),
##		           enabled=False)
		add_action('Load Audio', 'audio', None,
		           lambda x: self.set_rv_option('audio', x))
		self.addSeparator()
		add_action('Use Proxy (jpg/png)',   'proxy', actionGroup_proxy_fullres,
		           lambda x: self.set_rv_option('format', 'proxy'),
		           checked=self.config_global['playback']['format']!='fullres')

		add_action('Use Fullres (exr/dpx)', 'fullres', actionGroup_proxy_fullres,
		           lambda x: self.set_rv_option('format', 'fullres'),
		           checked=self.config_global['playback']['format']=='fullres')
		self.addSeparator()

		add_action('Play in New Player', 'rvpush_new', actionGroup_rvpush,
		           lambda x: self.set_rv_option('rvpush', ''))

		add_action('Replace in Current Player', 'rvpush_replace', actionGroup_rvpush,
		           lambda x: self.set_rv_option('rvpush', 'set'))

		add_action('Merge with Currently Playing', 'rvpush_merge', actionGroup_rvpush,
		           lambda x: self.set_rv_option('rvpush', 'merge'))

		if self.parent().config_page['projectname']=='rulletrappen':
			self._RULLETRAPPEN_play_movie()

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
##		reload(scratch)
##		scratch.update(self)
	def update(self):
		options = self.config_global['playback']
		#self.actions['fullscreen'].setChecked(options['fullscreen']=='fullscreen')
		#self.actions['fullscreen'].setEnabled(options['rvpush'] in (None,''))

		self.actions['audio'].setChecked(options['audio'])
		if options['audio']:
			self.actions['rvpush_new'].setChecked(True)
			self.actions['rvpush_replace'].setDisabled(True)
			self.actions['rvpush_merge'].setDisabled(True)
			self.set_rv_option('rvpush', '', blockSignals=True)
		else:
			self.actions['rvpush_replace'].setEnabled(True)
			self.actions['rvpush_merge'].setEnabled(True)
			self.actions['rvpush_new'].setChecked(options['rvpush']=='')
			self.actions['rvpush_replace'].setChecked(options['rvpush']=='set')
			self.actions['rvpush_merge'].setChecked(options['rvpush']=='merge')

		self.actions['proxy'].setChecked(options['format']!='fullres')
		self.actions['fullres'].setChecked(options['format']=='fullres')

	def showEvent(self, event):
		self.update()