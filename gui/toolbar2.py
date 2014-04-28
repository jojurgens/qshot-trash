import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
from qshot.lib.qpath import Path

# http://harmattan-dev.nokia.com/docs/library/html/qt4/stylesheet-examples.html#customizing-qmenu

stylesheet_button = '''
    QPushButton:pressed {
        background-color: #3c3c3c;
    }
    QPushButton::menu-indicator {
    image: url(/medicine.png);
        subcontrol-origin: padding;
        subcontrol-position: right bottom;
        left: 6px;
    }
    QPushButton::menu-indicator:pressed, QPushButton::menu-indicator:open {
        position: relative;
        top: 12px; left: 12px; /* shift the arrow by 2 px */
    }
    QPushButton::menu-item {color: rgb(1,22,222)}
    QPushButton::menu:item {color: RGB(1,22,222)}
    QPushButton::menu:item hover{color: RGB(255,238,194)}
'''

no_menu_arrow = stylesheet_button

stylesheet_menu ='''
        QMenu::item {
             padding: 2px 25px 2px 20px;
         }

         QMenu::item:selected {
             border-color: darkblue;
             background: rgba(103,141,178, 150);
         }
'''





class ToolBar(QtGui.QToolBar):
	def __init__(self, parent, width=0, height=0, color=None, horizontal=True,
	             view_controller=None):
		super(ToolBar, self).__init__(parent)
		self.view_controller = view_controller
		try:
			if width:
				self.setFixedWidth(width)
			if height:
				self.setFixedHeight(height)
			if color:
				self.setStyleSheet("background-color: rgb(%i,%i,%i);"%(color,color,color))
		except:
			pass


##		# scrollbar
##		self.setFrameShape(QtGui.QFrame.NoFrame)
##		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
##		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
##		self.setWidgetResizable(True)
##		self.setContentsMargins(0,0,0,0) # left top right bottom

##		self.scrollAreaWidgetContents = QtGui.QWidget()
##		height = height or 35
##		width = width or 35
##		#self.scrollAreaWidgetContents.setMaximumHeight(height)
##		#width = width
##		self.scrollAreaWidgetContents.setGeometry(QtCore.QRect(0, 0, width, height))
##		self.scrollAreaWidgetContents.setMaximumSize(QtCore.QSize(width, height))
##		self.setWidget(self.scrollAreaWidgetContents)
##
##
####		self.setFrameShape(QtGui.QFrame.NoFrame)
####		self.setFrameShadow(QtGui.QFrame.Raised)

##		fitte = QtGui.QWidget()
##		if horizontal:
##			self.mainLayout = QtGui.QHBoxLayout(self)
##		else:
##			self.mainLayout = QtGui.QVBoxLayout(self)
##		fitte.setLayout(self.mainLayout)
##		self.addWidget(fitte)

		#self.setContentsMargins(0,0,0,0)

##		self.mainLayout.setMargin(0)
##		self.mainLayout.setSpacing(15)
		#self.

##		# empty top area - height is toolbar.height - layout.spacing
##		self.mainLayout.addItem(QtGui.QSpacerItem(1, 40, QtGui.QSizePolicy.Minimum,
##		                                      QtGui.QSizePolicy.Expanding))

		#self.scrollAreaWidgetContents.setLayout(self.mainLayout)

		self.mainLayout = self
		self.add_items()
		self.add_view_buttons()

	def add_spacer(self, width, height, expanding):
		add_spacer(self.mainLayout, width, height, expanding)

	def add_items(self):
		pass
##		if self.view_controller:
##			self.add_spacer(1,1,True)
##			self.add_view_buttons()

	def add_view_buttons(self):
		if not self.view_controller:
			raise Exception('Cannot add view buttons unless view instance is passed to constructor')
		self.add_spacer(1,1,True)
		self.view_buttons = ViewButtons(self)
		self.mainLayout.addWidget(self.view_buttons)

		self.view_controller.setupViewButtons(self,
		    button_grid       = self.view_buttons.button_setView_grid,
		    button_thumbnails = self.view_buttons.button_setView_thumbnails,
		    button_visibility = self.view_buttons.button_setColumnVisibility,
		    button_grouping   = self.view_buttons.button_setGrouping,
		    thumbSlider       = self.view_buttons.thumbSlider)




utf = str
class ViewButtons(QtGui.QFrame):
	setView_grid = QtCore.pyqtSignal()
	setView_thumbnails = QtCore.pyqtSignal()
	#setThumbSizeDragged = QtCore.pyqtSignal(int)

	def __init__(self, parent):
		super(ViewButtons, self).__init__(parent)
		self.setContentsMargins(0,0,0,0) # left top right bottom
		#hore = QtGui.QVBoxLayout(self)
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.setMaximumWidth(220)

		self.add_items()

	def add_items(self):

		self.mainLayout.addWidget(self.add_thumbslider())
		add_spacer(self.mainLayout, 1, 10, False)

		icondir = qshot.rootdir + '/qgrid/icons/'
		def set_view_icon(button, icon_on, icon_disabled=''):
			icon = qicons.Icon(icondir+icon_on).getQIcon(disabled = (icondir+icon_disabled))
			button.setIcon(icon)

		for objectName, icon, doc in (
		    ('setView_grid',       'columns-darkbg.png',          'Show grid view (Shortcut: G)'),
		    ('setView_thumbnails', 'thumbnails-darkbg.png',       'Show thumbnails view (Shortcut: T)'),
		    ('setColumnVisibility','columnVisibility-darkbg.png', 'Set columns visibility'),
		    ('setGrouping',        'grouping-darkbg.png',         'Set grouping')):

			butt = QtGui.QPushButton(self)
			butt.setMaximumSize(QtCore.QSize(20, 20))
			butt.setFocusPolicy(QtCore.Qt.NoFocus)
			butt.setText('')
			butt.setFlat(True)
			butt.setToolTip(doc)
			butt.setStatusTip(doc)
			set_view_icon(butt, icon)
			butt.setStyleSheet(stylesheet_button)
			setattr(self, 'button_'+objectName, butt)
			self.mainLayout.addWidget(butt)

		self.button_setView_grid.setShortcut('g')
		self.button_setView_thumbnails.setShortcut('t')

		self.button_setView_grid.clicked.connect(lambda x: self.thumbSlider.hide())
		self.button_setView_thumbnails.clicked.connect(lambda x: self.thumbSlider.show())


	def add_thumbslider(self, parent=None):
		parent = parent or self.mainLayout

		self.thumbSlider = QtGui.QSlider(self)
		self.thumbSlider.setFixedWidth(100)
		#self.thumbSlider.setMaximumSize(QtCore.QSize(100, 15))
		#self.thumbSlider.setMinimumSize(QtCore.QSize(50, 15))
		self.thumbSlider.setMinimum(30)
		self.thumbSlider.setMaximum(720)
		self.thumbSlider.setPageStep(1)
		self.thumbSlider.setValue(200)
		self.thumbSlider.setOrientation(QtCore.Qt.Horizontal)
		#parent.addWidget(self.thumbSlider)
		return self.thumbSlider


def add_spacer(parent, width, height, expanding):
	sizePolicy = (QtGui.QSizePolicy.Fixed, QtGui.QSizePolicy.Expanding)[expanding]
	if isinstance(parent, QtGui.QToolBar):
		spacer = QtGui.QWidget()
		spacer.setSizePolicy(sizePolicy, QtGui.QSizePolicy.Fixed)
		parent.addWidget(spacer)
	else:
		spacer = QtGui.QSpacerItem(width, height, sizePolicy)
		parent.addItem(spacer)
	return spacer

##class IconButton(QtGui.QPushButton):
##	def __init__(self, parent, iconPath, iconWidth=16, iconHeight=16):
##		super(IconButton, self).__init__(parent)
##		self.setIcon(QtGui.QIcon(icon_path))
##		self.setIconSize(QtCore.QSize(iconWidth, iconHeight))
##		self.setFlat(True)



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



#if __name__=='__main__':
