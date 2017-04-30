# -*- coding: utf-8 -*-

'''

A container widget for creating expandable and collapsible components.

Taken from Blur Studios' collection of Qt widgets.


Changes:

* Added demo
* Corrected spelling of module
::

  ##
  #	\namespace	blurdev.gui.widgets.accordionwidget
  #
  #	\remarks	A container widget for creating expandable and collapsible components
  #
  #	\author		beta@blur.com
  #	\author		Blur Studio
  #	\date		04/29/10
  #
  #
'''
import os
from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.QtCore import Qt, pyqtSignal, QRect, QEvent, QMimeData
from qshot.qt.QtGui import QApplication, QVBoxLayout, QWidget, QScrollArea, QCursor
from qshot.qt.QtGui import QDrag, QPixmap, QPainter, QPainterPath, QPalette, QPixmap, QPen
from qshot.qt.QtGui import QFormLayout, QLabel, QLineEdit, QComboBox, QCheckBox, QSpinBox, QGroupBox
from qshot.qt.QtGui import QColor
import qshot.loggers

import qshot
from qshot.qt.qthelpers import makeColor, makeBrush
#import qshot.configg.gui as config_gui
import qshot.icons2 as qicons
#import qshot.configg.colors.dark_stylesheet as dark_stylesheet
#WHITE = config_gui.SCHEME=='light'
from qshot.configg.gui import look, layoutPrefs
from qshot.config2.color import SCHEME, ColorConfig, stylesheet, stylesheetOld

LOGALOT = False
LOGNAME = qshot.loggers.get_logname(__file__)



class AccordionItem(QGroupBox):
	__debug = qshot.loggers.register_logger(LOGNAME+'.AccordionItem').debug
	_colors = {
	    'fillHeader': True,
	}

	clear_selection = pyqtSignal()
	def __init__( self, accordion, code, title, widget, icon=''):
		self.__debug('')
		QGroupBox.__init__( self, accordion )

# never mind
##		self.setStyleSheet('background-color:yellow')
##		palette = self.palette()
##		bgColor = QtGui.QColor('#323741')
##		palette.setBrush(QPalette.Base,
##		                 QtGui.QBrush(QtGui.QColor(bgColor)))
##		palette.setBrush(QPalette.Window,
##		                 QtGui.QBrush(QtGui.QColor(bgColor)))
##		self.setPalette(palette)

		# create the layout
		layout = QVBoxLayout()
		layout.setContentsMargins(*layoutPrefs['accordionItemMargins'])
		layout.setSpacing( 0 )
		layout.addWidget( widget )

		self.MOUSE_OVER = False

		self._accordionWidget = accordion
		self._rolloutStyle = 2
		self._dragDropMode = 0
		self._showClearButton = False
		self._code = code

		self.setAcceptDrops(True)
		self.setLayout( layout )
		self.setContextMenuPolicy( Qt.CustomContextMenu )
		self.customContextMenuRequested.connect( self.showMenu )

		# create custom properties
		self._widget		= widget
		self._collapsed		= False
		self._collapsible	= True
		self._clicked		= False
		self._customData	= {}

		from qshot.qt.QtGui import QPixmap
		import os.path


##		if qshot._color_scheme()=='light':
##			img = QtGui.QImage(os.path.split( __file__ )[0] + '/icons/closeTriangle.png')
##			img.invertPixels()
##			self._pixmap = QPixmap.fromImage(img)
##		else:
		icon = qicons.Icon(os.path.split( __file__ )[0] + '/icons/closeTriangle.png')
		self._pixmap = icon.getQPixmap(invert='maybe')
##		QPixmap( os.path.split( __file__ )[0] + '/icons/closeTriangle.png' )

		self._default_close_icon = self._pixmap
		self._clear = QPixmap( os.path.split( __file__ )[0] + '/icons/clear.png' )
		self._config = QPixmap( os.path.split( __file__ )[0] + '/icons/config10.png' )

##		import qshot.icons2 as qicons2
##		if title=='Sequences':
##			self._pixmap = qicons2.qshot.Sequence_dark.getQPixmap()
##		elif title=='Tasks':
##			self._pixmap = qicons2.shotgun.Task.getQPixmap()
##		elif title=='Versions':
##			self._pixmap = qicons2.shotgun.Element.getQPixmap()
##		elif title=='Takes':
##			self._pixmap = qicons2.shotgun.MocapPass.getQPixmap()
##		elif title=='Qube':
##			self._pixmap = qicons2.apps.qube_grey.getQPixmap()

		self.custom_icon = self._pixmap != self._default_close_icon

		self.clearButton = ClearButton(self)

		# set common properties
		self.tits = title
		self.setTitle( title )

		self.COLORS = ColorConfig.accordion()

	def accordionWidget( self ):
		"""
			\remarks	grabs the parent item for the accordion widget
			\return		<blurdev.gui.widgets.accordionwidget.AccordionWidget>
		"""
		return self._accordionWidget

	def customData( self, key, default = None ):
		"""
			\remarks	return a custom pointer to information stored with this item
			\param		key			<str>
			\param		default		<variant>	default value to return if the key was not found
			\return		<variant> data
		"""
		return self._customData.get( str(key), default )

	def dragEnterEvent( self, event ):
		if ( not self._dragDropMode ):
			return
		if event.mimeData().hasUrls():
			return

		source = event.source()
		try:
			if ( source != self and source.parent() == self.parent() and isinstance( source, AccordionItem ) ):
				event.acceptProposedAction()
		except:
			# probably some other kind of data that appened to be dragged across widget
			pass


	dragArea_start = 30
	dragArea_end = 5
	dragAreaControl_start = 20 # subtracted from right side
	dragAreaControl_end = 5 # subtracted from right side

	def dragDropRect( self ):
		# cheap hack to put drag handle on the right
		dragArea_start = 20 # subtracted from right side
		dragArea_end = 5 # subtracted from right side
		rect = self.rect()
		rektum = QRect(rect.left()+50, rect.y(),
		               rect.right()-50, 23)
		return rektum


	_configButtonArea = {
	    'offsetRight': 40,
	    'offsetTop': 3,
	    'width': 16,
	    'height': 16
	}

	def configButtonArea(self):
		xy = self._configButtonArea
		rect = self.rect()
		rektum = QRect(rect.right() - xy['offsetRight'],
		               rect.y() + xy['offsetTop'],
		               xy['width'],
		               xy['height'])
		print 'configButtonArea', (rect.right() - xy['offsetRight'],
		       rect.y() + xy['offsetTop'],
		       rect.right() - xy['offsetRight'] + xy['width'],
		       rect.y() + xy['offsetTop'] + xy['height'])
		return rektum


	def dragDropMode( self ):
		return self._dragDropMode

	def dragMoveEvent( self, event ):
		if ( not self._dragDropMode ):
			return

		source = event.source()
		if ( source != self and source.parent() == self.parent() and isinstance( source, AccordionItem ) ):
			event.acceptProposedAction()

	def dropEvent( self, event ):
		self.__debug('')
		widget = event.source()
		layout = self.parent().layout()
		layout.insertWidget( layout.indexOf(self), widget )
		self._accordionWidget.emitItemsReordered()

	def expandCollapseRect( self ):
		return QRect( 0, 0, self.width()-50, 20 )

	def enterEvent( self, event ):
		if LOGALOT:
			self.__debug('')
		self.accordionWidget().leaveEvent(event)
		self.MOUSE_OVER = True
		self.repaint()
		event.accept()

	def leaveEvent( self, event ):
		# check if mouse is still inside widget area
		if not self.underMouse():
			if LOGALOT:
				self.__debug('not under mouse')
			self.MOUSE_OVER = False
			self.repaint()
			self.accordionWidget().enterEvent(event)
		else:
			if LOGALOT:
				self.__debug('under mouse')
		event.accept()

	def mouseReleaseEvent( self, event ):
		self.__debug('')
		if ( self._clicked and self.expandCollapseRect().contains( event.pos() ) ):
			self.toggleCollapsed()
			event.accept()
		else:
			event.ignore()

		self._clicked = False

	def __mouseMoveEvent( self, event ):
		pos = event.pos()
		posX, posY = pos.x(), pos.y()
		self.__debug('mouseMoveEvent - x:{0}, y:{1}'.format(posX,posY))
		if self.clearButton.rect().contains(event.pos()):
			self.__debug('clearButton.rect().contains(event.pos())')
		super(AccordionItem, self).mouseMoveEvent(event)

	def mouseEvent( self, event ):
		pos = event.pos()
		posX, posY = pos.x(), pos.y()

		rect = self.rect()
		l,t,r,b = rect.left(),rect.top(), rect.right(),rect.bottom()

		if self.clearButton.rect().contains(event.pos()):
			x,y,x2,y2 = self.clearButtonArea()
			self.__debug('clearButtonArea: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i' % (x,y,x2,y2, posX,posY))
		self.__debug('mouseEvent: posX:%i, isWithinClickArea:%i' % (x,y,x2,y2, posX,posY, isWithinClickArea))
		super(AccordionItem, self).mouseMoveEvent(event)


	def mousePressEvent( self, event ):
		# handle an internal move

		# Allowed drag area:
		x,y,x2,y2 = self.dragDropRect().getRect()
		pos = event.pos()
		posX, posY = pos.x(), pos.y()
		isWithinDragArea = (posX >=x and posX <= x2) and (posY >=y and posY <= y2)

		if (event.button() == Qt.LeftButton and isWithinDragArea):
			self.__debug('dragging')
			# create the pixmap
			pixmap = QPixmap.grabWidget( self, self.rect() )

			# create the mimedata
			mimeData = QMimeData()
			mimeData.setText( 'ItemTitle::%s' % (self.title()) )

			# create the drag
			drag = QDrag(self)
			drag.setMimeData( mimeData )
			drag.setPixmap( pixmap )
			drag.setHotSpot( event.pos() )

			if ( not drag.exec_() ):
				self._accordionWidget.emitItemDragFailed(self)

			event.accept()

		elif self.clearButton.isClicked(event):
			self.__debug('clearButton clicked; emit clear_selection')
			self.clear_selection.emit()

		elif event.button()==Qt.LeftButton\
		     and self.expandCollapseRect().contains(event.pos()):
			self.__debug('expandCollapseRect clicked')
			self._clicked = True
			event.accept()

		else:
			event.ignore()

	def isCollapsed( self ):
		return self._collapsed

	def isCollapsible( self ):
		return self._collapsible

	CALLED = 0
	def paintEvent( self, event ):
		painter = QtGui.QPainter()
		painter.begin( self )
		painter.setRenderHint( painter.Antialiasing )

		RECT = self.rect()
		x, y, w, h = RECT.x(), RECT.y(), RECT.width() - 1, RECT.height() - 1
		roundness = 4
		height_offset = [4, 0][self._collapsed]

		SG_ICON = False
		DRAW_MOVE_THINGY = True

		# paint header, with collapse triangle icon and label
		self._paintHeader(y, w, x, painter, height_offset, h, roundness)

		# draw border around title rect
		if self.COLORS['show_border']:
			self._paintBorder(painter, w, y, x)

		if self._showClearButton:
			self._paintClearButton(painter, w, y)

		painter.end()

	def _paintHeader(self, y, w, x, painter, height_offset, h, roundness):
		ic_offset = (25, 30)[self.custom_icon]

		# eithr paint header blue or just blue text
		color_whole_header = False
		color_bar = True

		# titlebar body
		if self.COLORS['fill_header']:
			rect = QtCore.QRect( x+1, y+1, w-1, y+25) # how to fill rounded?
			# paint the header blue when clear button is showing
			if self._showClearButton and color_whole_header:
##				painter.fillRect(rect, QColor(*self.COLORS['highlightColor']))
				painter.fillRect(rect, QColor(54,106,60))
			else:
				painter.fillRect(rect, makeColor(self.COLORS['headerColor']))

		# titlebar border
		if self.COLORS['show_border']:
			pen = QtGui.QPen(QtGui.QColor(*self.COLORS['border_color'])) # QtGui.QPalette.Shadow

			if config_gui.SCHEME=='motif':
				pen.setWidthF(0.8)
				painter.setPen(pen)
				painter.drawRect( x+1, y+1, w-1, h-height_offset)
			else:
				pen.setWidthF(1)
				painter.setPen(pen)
				painter.drawRoundedRect( x+1, y+1, w-1, h-height_offset, roundness, roundness)

		if color_bar and self._showClearButton:
			pen = QtGui.QPen(QtGui.QColor(68,121,240))
			pen.setWidthF(1.5)
			painter.setPen(pen)
			painter.drawLine(x+1, 25, w-1, 25)

		# draw the collapse triangle
		if not self.custom_icon and not self.isCollapsed():
			if not qshot._PYQT5 and not qshot._PYSIDE2:
				pixmap = self._pixmap.transformed(QtGui.QMatrix().rotate(90))
				painter.drawPixmap( x + 10, y + 4, pixmap)
			else:
				painter.drawPixmap( x + 10, y + 4, self._pixmap )
		else:
			painter.drawPixmap( x + 10, y + 4, self._pixmap )

		# draw the title
		if self.isEnabled():
			if color_whole_header:
				color = 250,250,250
			else:
				color = [ self.COLORS['textColor'], self.COLORS['highlightColor'] ][self._showClearButton]
			pen = QtGui.QPen(QtGui.QColor(*color)) # QtGui.QPalette.Shadow
		else:
			pen = QtGui.QPen(QtGui.QColor(*self.COLORS['textColor_disabled']))
		painter.setPen(pen)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)
		painter.drawText( x + ic_offset, y + 6, w, 16, Qt.AlignLeft | Qt.AlignTop, self.title() )


	def _paintBorder(self, painter, w, y, x):
		pen = QtGui.QPen(QColor(*self.COLORS['borderColor']))
		painter.setPen(pen)
		if self.COLORS['show_border']:
			painter.drawLine(x+1, y+25, w-1, y+25)
		elif not self._collapsed or self._collapsed:
			painter.drawLine(x+1, y, w-1, y) # top
			painter.drawLine(x+1, y+25, w-1, y+25) # bottom

			painter.drawLine(x+1, y, x+1, y+25) # left
			painter.drawLine(w-1, y, w-1, y+25) # right

	def _paintClearButton(self, painter, w, y):
		cb = self.clearButton
		painter.drawPixmap(w-cb.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)
		painter.drawPixmap( w-35, y + 6, self._config)

	def showClearButton(self):
		return self._showClearButton

	def setShowClearButton(self, state, repaint=False):
		if state not in (0,1,True,False):
			raise qshot.ArgumentError('state')
		self._showClearButton = state
		if repaint:
			self.repaint()

	def setCollapsed( self, state = True ):
		self.__debug(str(state))
		if self._collapsible:
			accord = self.accordionWidget()
			accord.setUpdatesEnabled(False)

			self._collapsed = state

			if ( state ):
				self.setMinimumHeight( 25 )
				self.setMaximumHeight( 25 )
				self.widget().setVisible( False )
			else:
				self.setMinimumHeight( 0 )
				self.setMaximumHeight( 1000000 )
				self.widget().setVisible( True )

			self._accordionWidget.emitItemCollapsed( self )
			accord.setUpdatesEnabled(True)

	def setCollapsible( self, state = True ):
		self._collapsible = state

	def __setCustomData( self, key, value ):
		"""
			\remarks	set a custom pointer to information stored on this item
			\param		key		<str>
			\param		value	<variant>
		"""
		self._customData[ str(key) ] = value

	def setDragDropMode( self, mode ):
		self._dragDropMode = mode

	def setRolloutStyle( self, style ):
		self._rolloutStyle = style

	def showMenu( self ):
		self.__debug('')
		if ( QRect( 0, 0, self.width(), 20 ).contains( self.mapFromGlobal( QCursor.pos() ) ) ):
			self._accordionWidget.emitItemMenuRequested( self )

	def rolloutStyle( self ):
		return self._rolloutStyle

	def toggleCollapsed( self ):
		self.__debug('')
		self.setCollapsed( not self.isCollapsed() )

	def widget( self ):
		return self._widget



#	\namespace	trax.gui.widgets.accordionwidget
#
#	\remarks	A container widget for creating expandable and collapsible components
#
#	\author		beta@blur.com
#	\author		Blur Studio
#	\date		04/29/10
#
#

class AccordionWidget( QScrollArea ):
	__debug = qshot.loggers.register_logger(LOGNAME+'.AccordionWidget').debug

	itemCollapsed 		= pyqtSignal(AccordionItem)
	itemMenuRequested	= pyqtSignal(AccordionItem)
	itemDragFailed		= pyqtSignal(AccordionItem)
	itemsReordered		= pyqtSignal()

	Boxed 		= 1
	Rounded 	= 2

	NoDragDrop 		= 0
	InternalMove	= 1

	def __init__( self, parent ):
		try:
			QScrollArea.__init__( self, parent )
		except:
			print 'AccordionWidget PYSIDE ERROR'
			QScrollArea.__init__( self, None )

		self.setFrameShape( QScrollArea.NoFrame )
		self.setAutoFillBackground( False )
		self.setWidgetResizable( True )
		self.setMouseTracking(True)
		self.verticalScrollBar().setMaximumWidth(20)

		widget = QWidget( self )

		# define custom properties
		self._rolloutStyle 	= AccordionWidget.Rounded
		self._dragDropMode 	= AccordionWidget.NoDragDrop
		self._scrolling		= False
		self._scrollInitY	= 0
		self._scrollInitVal	= 0
		self._itemClass		= AccordionItem

		# create the layout
		layout = QVBoxLayout()
		layout.setContentsMargins( 3, 3, 7, 3 )
		layout.setSpacing( 3 )
		layout.addStretch(1)

		widget.setLayout( layout )
		self.mainLayout = layout

		self.setWidget( widget )

		if SCHEME != 'light':
			self.setVerticalScrollBar(stylesheetOld.ScrollBar(self))
			self.setHorizontalScrollBar(stylesheetOld.ScrollBar(self))

	def addItem(self, code, title, widget, collapsed = False ):
		self.setUpdatesEnabled(False)
		item 	= self._itemClass( self, code, title, widget )
		item.setRolloutStyle( self.rolloutStyle() )
		item.setDragDropMode( self.dragDropMode() )
		layout	= self.widget().layout()
		layout.insertWidget( layout.count() - 1, item )
##		layout.setStretchFactor( item, 0 )

		if ( collapsed ):
			item.setCollapsed(collapsed)

		self.setUpdatesEnabled(True)
		return item

	def eventFilter( self, object, event ):

		if ( event.type() == QEvent.MouseButtonPress ):
			self.mousePressEvent( event )
			return True

		elif ( event.type() == QEvent.MouseMove ):
			self.mouseMoveEvent( event )
			return True

		elif ( event.type() == QEvent.MouseButtonRelease ):
			self.mouseReleaseEvent( event )
			return True

		return False

	def canScroll( self ):
		return self.verticalScrollBar().maximum() > 0

	def count( self ):
		return self.widget().layout().count() - 1

	def dragDropMode( self ):
		return self._dragDropMode

	def indexOf(self, widget):
		"""
			\remarks	Searches for widget(not including child layouts).
						Returns the index of widget, or -1 if widget is not found
			\return		<int>
		"""
		layout = self.widget().layout()
		for index in range(layout.count()):
			if layout.itemAt(index).widget().widget() == widget:
				return index
		return -1

	def isBoxedMode( self ):
		return self._rolloutStyle == AccordionWidget.Boxed

	def itemClass( self ):
		return self._itemClass

	def itemAt( self, index ):
		layout = self.widget().layout()
		if ( 0 <= index and index < layout.count() - 1 ):
			return layout.itemAt( index ).widget()
		return None

	def emitItemCollapsed( self, item ):
		if ( not self.signalsBlocked() ):
			self.itemCollapsed.emit(item)

	def emitItemDragFailed( self, item ):
		if ( not self.signalsBlocked() ):
			self.itemDragFailed.emit(item)

	def emitItemMenuRequested( self, item ):
		if ( not self.signalsBlocked() ):
			self.itemMenuRequested.emit(item)

	def emitItemsReordered( self ):
		if ( not self.signalsBlocked() ):
			self.itemsReordered.emit()

	def moveItemDown(self, index):
		layout = self.widget().layout()
		if (layout.count() - 1) > (index + 1):
			widget = layout.takeAt(index).widget()
			layout.insertWidget(index + 1, widget)

	def moveItemUp(self, index):
		if index > 0:
			layout = self.widget().layout()
			widget = layout.takeAt(index).widget()
			layout.insertWidget(index - 1, widget)

	def setDragDropMode( self, dragDropMode ):
		self._dragDropMode = dragDropMode

		for item in self.findChildren( AccordionItem ):
			item.setDragDropMode( self._dragDropMode )

	def setItemClass( self, itemClass ):
		self._itemClass = itemClass

	def rolloutStyle( self ):
		return self._rolloutStyle

	def takeAt( self, index ):
		self.setUpdatesEnabled(False)
		layout = self.widget().layout()
		widget = None
		if ( 0 <= index and index < layout.count() - 1 ):
			item = layout.itemAt(index)
			widget = item.widget()

			layout.removeItem(item)
			widget.close()
		self.setUpdatesEnabled(True)
		return widget

	def widgetAt( self, index ):
		item = self.itemAt( index )
		if ( item ):
			return item.widget()
		return None



def demo(GroupBox):
##	GroupBox.setFlat(True)
	verticalLayout = QVBoxLayout(GroupBox)
	verticalLayout.setMargin(19)

	formLayout = QFormLayout()
	formLayout.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

	monkey1Label = QLabel(GroupBox)

	formLayout.setWidget(0, QFormLayout.LabelRole, monkey1Label)
	monkey1LineEdit = QLineEdit(GroupBox)

	formLayout.setWidget(0, QFormLayout.FieldRole, monkey1LineEdit)
	monnkey2Label = QLabel(GroupBox)

	formLayout.setWidget(1, QFormLayout.LabelRole, monnkey2Label)
	monkey3Label = QLabel(GroupBox)

	formLayout.setWidget(2, QFormLayout.LabelRole, monkey3Label)
	happyCheckBoxLabel = QLabel(GroupBox)

	formLayout.setWidget(3, QFormLayout.LabelRole, happyCheckBoxLabel)
	happyCheckBoxCheckBox = QCheckBox(GroupBox)

	formLayout.setWidget(3, QFormLayout.FieldRole, happyCheckBoxCheckBox)
	comboBox = QComboBox(GroupBox)

	[comboBox.addItem(str(i)) for i in range(5)]
	formLayout.setWidget(1, QFormLayout.FieldRole, comboBox)
	spinBox = QSpinBox(GroupBox)

	formLayout.setWidget(2, QFormLayout.FieldRole, spinBox)
	verticalLayout.addLayout(formLayout)

	GroupBox.setWindowTitle(QApplication.translate("GroupBox", "GroupBox", None, QApplication.UnicodeUTF8))
	monkey1Label.setText(QApplication.translate("GroupBox", "Text", None, QApplication.UnicodeUTF8))
	monnkey2Label.setText(QApplication.translate("GroupBox", "Combo", None, QApplication.UnicodeUTF8))
	monkey3Label.setText(QApplication.translate("GroupBox", "Spin", None, QApplication.UnicodeUTF8))
	happyCheckBoxLabel.setText(QApplication.translate("GroupBox", "CheckBox", None, QApplication.UnicodeUTF8))
	comboBox.setItemText(0, QApplication.translate("GroupBox", "a", None, QApplication.UnicodeUTF8))
	comboBox.setItemText(1, QApplication.translate("GroupBox", "b", None, QApplication.UnicodeUTF8))
	comboBox.setItemText(2, QApplication.translate("GroupBox", "c", None, QApplication.UnicodeUTF8))
	comboBox.setItemText(3, QApplication.translate("GroupBox", "d", None, QApplication.UnicodeUTF8))
	return GroupBox



class ClearButton(object):

	_defaults = {

	    'iconOffsetRight': 20,
	    'iconOffsetTop': 6,

	    'offsetRight': 20,
	    'offsetTop': 3,
	    'width': 16,
	    'height': 16
	}

	def __init__(self, parent):
		self.__dict__.update(self._defaults.copy())
		self.parent = parent
		self.icon = QPixmap(os.path.split( __file__ )[0] + '/icons/clear.png')


	def rect(self):
		rect = self.parent.rect()
		rektum = QRect(rect.right() - self.offsetRight,
		               rect.y() + self.offsetTop,
		               self.width,
		               self.height)
##		prinxt (rect.right() - self.offsetRight,
##		       rect.y() + self.offsetTop,
##		       rect.right() - self.offsetRight + self.width,
##		       rect.y() + self.offsetTop + self.height)
		return rektum

##	def paint(self, painter, x, y, w, h):
##		painter.drawPixmap( w-self.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)

	def isClicked(self, event):
		return (event.button() == Qt.LeftButton \
		         and self.rect().contains(event.pos()))



if __name__ == '__main__':
	from qshot.qt.QtGui import QApplication
	qapp = QApplication([])
	dlg = AccordionWidget(None)

	from qshot.qt.darkscheme import applyScheme
	box = QtGui.QFrame()
	applyScheme(box)
	gui = demo(box)

	dlg.addItem('a', 'A', demo(QGroupBox()))
	dlg.addItem('b', 'B', demo(QGroupBox()))
	dlg.addItem('c', 'C', demo(QGroupBox()))
	dlg.show()
	qapp.exec_()