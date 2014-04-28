# -*- coding: utf-8 -*-

'''

A container widget for creating expandable and collapsible components.

Taken from Blur Studios' collection of Qt widgets.


Changes:

* Added demo
* Corrected spelling of module

Todo: Optional version that looks more like Maya's frameLayout (this widget
is better looking, but would be nice for visual consistency within Maya).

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
from qshot.qt import QtCore, QtGui
from qshot.qt.QtCore import Qt, pyqtSignal, pyqtProperty, QRect, QEvent, QMimeData
from qshot.qt.QtGui import QApplication, QVBoxLayout, QWidget, QScrollArea, QCursor
from qshot.qt.QtGui import QDrag, QPixmap, QPainter, QPainterPath, QPalette, QPixmap, QPen
from qshot.qt.QtGui import QFormLayout, QLabel, QLineEdit, QComboBox, QCheckBox, QSpinBox, QGroupBox
from qshot.qt.QtGui import QColor
import qshot.qgrid._dependencies.darkscheme as scheme

class AccordionItem(QGroupBox ):
	clear_selection = pyqtSignal()
	def __init__( self, accordion, title, widget, icon=''):
		QGroupBox.__init__( self, accordion )

		# create the layout

		layout = QVBoxLayout()
		layout.setContentsMargins( 6, 6, 6, 6 )
		layout.setSpacing( 0 )
		layout.addWidget( widget )

		self.MOUSE_OVER = False

		self._accordionWidget = accordion
		self._rolloutStyle = 2
		self._dragDropMode = 0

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
		self._pixmap = QPixmap( os.path.split( __file__ )[0] + '/icons/closeTriangle.png' )
		self._icon = QPixmap( os.path.split( __file__ )[0] + '/icons/closeTriangle.png' )
		self._clear = QPixmap( os.path.split( __file__ )[0] + '/icons/clear.png' )
		self._config = QPixmap( os.path.split( __file__ )[0] + '/icons/config10.png' )

		import qshot.qt.icons as qicons
		if title=='Sequences':
			self._pixmap = qicons.shotgun.Sequence_dark.getQPixmap()
		if title=='Tasks':
			self._pixmap = qicons.shotgun.Task.getQPixmap()
		if title=='Versions':
			self._pixmap = qicons.shotgun.Element.getQPixmap()
		if title=='Takes':
			self._pixmap = qicons.shotgun.MocapPass.getQPixmap()
		if title=='Qube':
			self._pixmap = qicons.apps.qube_grey.getQPixmap()

		self.custom_icon = True


		self.clearButton = ClearButton(self)

		#self.fitte = QPixmap(r"C:\Users\joju\Google Drive\qScripts_jj2\qscripts\packages\gui\resources\icons\gray-close-10.png")


		#if icon:
##		self._icon = None
##		if title=='Cleanup Tasks':
##			self._icon = QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\tasks\cleanup_12")
##
##		elif title=='Comp Tasks':
#		self._icon = QPixmap(r"C:\Users\joju\Google Drive\qScripts_jj2\qscripts\packages\gui\resources\icons\tasks\comp_12.png")
##
##		elif title=='Comments':
##			self._icon = QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\view\comments.png")
##
##		else:
##			self._icon = QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\tasks\fx_12.png")


		# set common properties
		self.tits = title
		self.setTitle( title )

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

		source = event.source()
		if ( source != self and source.parent() == self.parent() and isinstance( source, AccordionItem ) ):
			event.acceptProposedAction()


	dragArea_start = 30
	dragArea_end = 5

	dragAreaControl_start = 20 # subtracted from right side
	dragAreaControl_end = 5 # subtracted from right side

##	collapseButtonRect_left = 40
##	collapseButtonRect_right = 10

	def dragDropRect( self ):
		# cheap hack to put drag handle on the right
		#return QRect( 240, 7, 10, 250 )
		# rect: left, top, width and height
		dragArea_start = 20 # subtracted from right side
		dragArea_end = 5 # subtracted from right side
		rect = self.rect()
		#rektum = QRect(rect.right()-self.dragArea_start, rect.y(),
		#               rect.right()-self.dragArea_end, 23)
		rektum = QRect(rect.left()+50, rect.y(),
		               rect.right()-50, 23)
		#rektum = QRect(rect.left()+100, rect.y(), rect.right()-40, 23)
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
		print (rect.right() - xy['offsetRight'],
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
		widget = event.source()
		layout = self.parent().layout()
		layout.insertWidget( layout.indexOf(self), widget )
		self._accordionWidget.emitItemsReordered()

	def expandCollapseRect( self ):
		return QRect( 0, 0, self.width()-50, 20 )

	def enterEvent( self, event ):
		#print 'enterEvent'
		self.accordionWidget().leaveEvent( event )
		self.MOUSE_OVER = True
		self.repaint()
		event.accept()

	def leaveEvent( self, event ):
		#print 'leaveEvent'
		self.MOUSE_OVER = False
		self.repaint()
		self.accordionWidget().enterEvent( event )
		event.accept()

	def mouseReleaseEvent( self, event ):
		if ( self._clicked and self.expandCollapseRect().contains( event.pos() ) ):
			self.toggleCollapsed()
			event.accept()
		else:
			event.ignore()

		self._clicked = False

##	def mouseMoveEvent( self, event ):
##		#event.ignore()
##		print 'mouseMoveEvent'
##		pos = event.pos()
##		posX, posY = pos.x(), pos.y()
##		if self.clearButtonArea().contains(event.pos()):
##			x,y,x2,y2 = self.clearButtonArea()
##			print 'clearButtonArea: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i' % (x,y,x2,y2, posX,posY)
##		print 'mouseMove: posX:%i, posX:%i' % (x,y,x2,y2, posX,posY, isWithinClickArea)
##		super(AccordionItem, self).mouseMoveEvent(event)
##
##	def mouseEvent( self, event ):
##		#event.ignore()
##		print 'mouseEvent'
##		pos = event.pos()
##		posX, posY = pos.x(), pos.y()
##		if self.clearButtonArea().contains(event.pos()):
##			x,y,x2,y2 = self.clearButtonArea()
##			print 'clearButtonArea: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i' % (x,y,x2,y2, posX,posY)
##		print 'mouseMove: posX:%i, posX:%i' % (x,y,x2,y2, posX,posY, isWithinClickArea)
##		super(AccordionItem, self).mouseMoveEvent(event)

	#def mousePressEvent( self, event ):

	def mousePressEvent( self, event ):
		# handle an internal move
		from qshot.qt.QtCore import Qt

		# start a drag event
		#print
		#print 'dragDropRect', self.dragDropRect()

		# Allowed drag area:
		# BLUR: self.dragDropRect().contains( event.pos() ) ):
		x,y,x2,y2 = self.dragDropRect().getRect()
		pos = event.pos()
		posX, posY = pos.x(), pos.y()
		isWithinDragArea = (posX >=x and posX <= x2) and (posY >=y and posY <= y2)

		print 'DRAG:  x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i - isWithinDragArea: %s' % (x,y,x2,y2, posX,posY, isWithinDragArea)
		#print 'event/contains:', event.pos(), self.dragDropRect().contains( event.pos() )

##		x,y,x2,y2 = self.clearButtonArea().getRect()
##		isWithinClickArea = (posX >=x and posX <= x2) and (posY >=y and posY <= y2)
##		print 'CLICK: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i - isWithinClickArea: %s' % (x,y,x2,y2, posX,posY, isWithinClickArea)

		if (event.button() == Qt.LeftButton and isWithinDragArea):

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

##		# determine if the expand/collapse should occur
##		elif ( event.button() == Qt.LeftButton and self.clearButton.rect().contains( event.pos() ) ):
##			print 'clicked %s'%self.clearButton
##			self.clear_selection.emit()

		elif self.clearButton.isClicked(event):
			print 'clicked %s'%self.clearButton
			self.clear_selection.emit()


		elif ( event.button() == Qt.LeftButton and self.expandCollapseRect().contains( event.pos() ) ):
			self._clicked = True
			event.accept()

		else:
			event.ignore()

	def isCollapsed( self ):
		return self._collapsed

	def isCollapsible( self ):
		return self._collapsible

	def paintEvent( self, event ):
		#print 'paintEvent'
		painter = QtGui.QPainter()
		painter.begin( self )
		painter.setRenderHint( painter.Antialiasing )

		RECT = self.rect()
		x = RECT.x()
		y = RECT.y()
		w = RECT.width() - 1
		h = RECT.height() - 1
		r = 4 # roundiness
		height_offset = [4, 0][self._collapsed]


		BOX_BORDER = False
		if BOX_BORDER:
			roundedRect = QtCore.QRect( x, y, w - 1, h - height_offset) # how to fill rounded?

			if getattr(QtGui.QApplication.instance(), 'DARK_SCHEME', False):
				painter.fillRect(roundedRect, QColor(*scheme.SIDEBAR_BOX))

		SG_ICON = False
		DRAW_MOVE_THINGY = True

		# draw a rounded style
		if ( self._rolloutStyle == 2 ):

##			if self.custom_icon:
##				ic_offset = 15
##				painter.drawPixmap( x + 22, y + 4, self._icon)
##			else:
##				ic_offset = 15

			ic_offset = (15, 30)[self.custom_icon]

##			if not self.custom_icon:
##				pixmap = self._pixmap
##				if ( not self.isCollapsed() ):
##					pixmap = pixmap.transformed( QtGui.QMatrix().rotate(90) )


			c = 58
			roundedRect = QtCore.QRect( x, 0, w, y+25) # how to fill rounded?
			#painter.fillRect(roundedRect, QColor(111,111,111))
			painter.fillRect(roundedRect, QColor(c,c,c))

			# draw the triangle
			if not self.custom_icon:
				#pixmap = self._pixmap
				if ( not self.isCollapsed() ):
					pixmap = pixmap.transformed( QtGui.QMatrix().rotate(90) )
				painter.drawPixmap( x + 10, y + 4, self._pixmap )
			else:
				painter.drawPixmap( x + 10, y + 4, self._pixmap )

			# draw the title
			#if not self.custom_icon:
			#textOffset = [22, 32][self.custom_icon]# and self._icon]
			font = QtGui.QFont()
			font.setBold(True)
			painter.setFont(font)
			painter.drawText( x + ic_offset, y + 6, w, 16, Qt.AlignLeft | Qt.AlignTop, self.title() )


			# draw the menu text
			#painter.drawText( self.width()-40, y + 3, w, 16, Qt.AlignLeft | Qt.AlignTop, u'▼')


			# dra the x button
			# painter.drawPixmap( self.width()-20, y + 4, self.fitte )

			# draw the borders
			#if BOX_BORDER:


			if not self._collapsed and self.MOUSE_OVER:
				cb = self.clearButton
				print (w-cb.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)
				painter.drawPixmap(w-cb.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)

				painter.drawPixmap( w-35, y + 6, self._config)

			#BOX_BORDER = True
			if BOX_BORDER:
				pen = QtGui.QPen( self.palette().color( QtGui.QPalette.Shadow ) ) # light if light theme
				pen.setWidthF( 0.6 )
				painter.setPen( pen )
				pen.setColor( self.palette().color( QtGui.QPalette.Shadow ) )
				painter.drawRoundedRect( x, y, w - 1, h - height_offset, r, r )

##				#painter.drawRoundedRect( x + 1, y + 1, w - 1, h - 1, r, r )
			#painter.drawRoundedRect( x-5, y-5, w-10, h-10, r, r )

			#painter.setPen( pen )

			#if BOX_BORDER:


		#if not self._collapsed:#( self.dragDropMode() ):
		#rect 	= self.dragDropRect()
		# cheap hack to put drag handle on the right

##		pen.setColor( self.palette().color( QtGui.QPalette.Light ) )
##		painter.setPen( pen )

##		l		= rect.left() + 5
##		r		= rect.right() + 5
##		cy		= rect.center().y()

##		#clrArea = self.clearButtonArea()
##		# no, haha, draws a diagonal line: painter.drawLine(clr.x(), clr.y(), clr.width(), clr.height())
##		painter.fillRect(self.clearButton.rect(),
##		                 QColor(159,159,233))
##
##		cnfArea = self.configButtonArea()
##		painter.fillRect(cnfArea, QColor(229,59,233))

##		for y in (cy - 3, cy, cy + 3):
##			l+10 # huh? whats increasing?
##			#painter.drawLine( l, y, l+10, y )

		# draw separator line under title
		if not self._collapsed or self._collapsed:
			if getattr(QtGui.QApplication.instance(), 'DARK_SCHEME', False):
				c = 45
			else:
				c = 200

			pen = QtGui.QPen(QColor(c,c,c))
			painter.setPen( pen )
			#rect 	= self.rect()
			l		= x#RECT.left()
			r		= w#RECT.right()
			#cy		= RECT.center().y()

			painter.drawLine(l+1, y, r-1, y)
			painter.drawLine(l+1, y+25, r-1, y+25)

			painter.drawLine(x, y, x, y+25)
			painter.drawLine(w, y, w, y+25)
			#painter.drawLine(l, h, w-1, h)

		painter.end()

	def setCollapsed( self, state = True ):
		if ( self.isCollapsible() ):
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

	def setCustomData( self, key, value ):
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
		if ( QRect( 0, 0, self.width(), 20 ).contains( self.mapFromGlobal( QCursor.pos() ) ) ):
			self._accordionWidget.emitItemMenuRequested( self )

	def rolloutStyle( self ):
		return self._rolloutStyle

	def toggleCollapsed( self ):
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

		self.setWidget( widget )

	def addItem( self, title, widget, collapsed = False ):
		self.setUpdatesEnabled(False)
		item 	= self._itemClass( self, title, widget )
		item.setRolloutStyle( self.rolloutStyle() )
		item.setDragDropMode( self.dragDropMode() )
		layout	= self.widget().layout()
		layout.insertWidget( layout.count() - 1, item )
		#layout.setStretchFactor( item, 0 )

		if ( collapsed ):
			item.setCollapsed(collapsed)

		self.setUpdatesEnabled(True)
		return item

##	def clear( self ):
##		self.setUpdatesEnabled(False)
##		layout = self.widget().layout()
##		while ( layout.count() > 1 ):
##			item = layout.itemAt(0)
##
##			# remove the item from the layout
##			w = item.widget()
##			layout.removeItem( item )
##
##			# close the widget and delete it
##			w.close()
##			w.deleteLater()
##
##		self.setUpdatesEnabled(True)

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

##	def enterEvent( self, event ):
##		if ( self.canScroll() ):
##			QApplication.setOverrideCursor( Qt.OpenHandCursor )
##
##	def leaveEvent( self, event ):
##		if ( self.canScroll() ):
##			QApplication.restoreOverrideCursor()

##	def mouseMoveEvent( self, event ):
##		if ( self._scrolling ):
##			sbar 	= self.verticalScrollBar()
##			smax	= sbar.maximum()
##
##			# calculate the distance moved for the moust point
##			dy 			= event.globalY() - self._scrollInitY
##
##			# calculate the percentage that is of the scroll bar
##			dval		= smax * ( dy / float(sbar.height()) )
##
##			# calculate the new value
##			sbar.setValue( self._scrollInitVal - dval )
##
##		event.accept()

##	def mousePressEvent( self, event ):
##		# handle a scroll event
##
##		if ( event.button() == Qt.LeftButton and self.canScroll() ):
##			self._scrolling 		= True
##			self._scrollInitY		= event.globalY()
##			self._scrollInitVal 	= self.verticalScrollBar().value()
##
##			QApplication.setOverrideCursor( Qt.ClosedHandCursor )
##
##		event.accept()
##
##	def mouseReleaseEvent( self, event ):
##		if ( self._scrolling ):
##			QApplication.restoreOverrideCursor()
##
##		self._scrolling 		= False
##		self._scrollInitY		= 0
##		self._scrollInitVal		= 0
##		event.accept()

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

##	def setBoxedMode( self, state ):
##		if ( state ):
##			self._rolloutStyle = AccordionWidget.Boxed
##		else:
##			self._rolloutStyle = AccordionWidget.Rounded

	def setDragDropMode( self, dragDropMode ):
		self._dragDropMode = dragDropMode

		for item in self.findChildren( AccordionItem ):
			item.setDragDropMode( self._dragDropMode )

	def setItemClass( self, itemClass ):
		self._itemClass = itemClass

##	def setRolloutStyle( self, rolloutStyle ):
##		self._rolloutStyle = rolloutStyle
##
##		for item in self.findChildren( AccordionItem ):
##			item.setRolloutStyle( self._rolloutStyle )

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

	#pyBoxedMode = pyqtProperty( 'bool', isBoxedMode, setBoxedMode )



def demo(GroupBox):
	GroupBox.setFlat(True)
	verticalLayout = QVBoxLayout(GroupBox)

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

if __name__ == '__main__':
	from qshot.qt.QtGui import QApplication
	app = QApplication([])
	#app.setStyle( 'Plastique' )
	dlg = AccordionWidget(None)

	from qtlib.window2 import launch, DarkScheme


	box = QGroupBox()
	DarkScheme().applyStyle(box)
	gui = demo(box)

	dlg.addItem('a', demo(QGroupBox()))
	dlg.addItem('b', demo(QGroupBox()))
	dlg.addItem('c', demo(QGroupBox()))
	dlg.show()
	app.exec_()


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
		self.icon = QPixmap(os.path.split( __file__ )[0] + '/clear.png')

	def rect(self):
		rect = self.parent.rect()
		rektum = QRect(rect.right() - self.offsetRight,
		               rect.y() + self.offsetTop,
		               self.width,
		               self.height)
##		print (rect.right() - self.offsetRight,
##		       rect.y() + self.offsetTop,
##		       rect.right() - self.offsetRight + self.width,
##		       rect.y() + self.offsetTop + self.height)
		return rektum

##	def paint(self, painter, x, y, w, h):
##		painter.drawPixmap( w-self.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)

	def isClicked(self, event):
		return (event.button() == Qt.LeftButton \
		         and self.rect().contains(event.pos()))
