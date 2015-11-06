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
from qshot.qt.QtCore import Qt, pyqtSignal, pyqtProperty, QRect, QEvent, QMimeData
from qshot.qt.QtGui import QApplication, QVBoxLayout, QWidget, QScrollArea, QCursor
from qshot.qt.QtGui import QDrag, QPixmap, QPainter, QPainterPath, QPalette, QPixmap, QPen
from qshot.qt.QtGui import QFormLayout, QLabel, QLineEdit, QComboBox, QCheckBox, QSpinBox, QGroupBox
from qshot.qt.QtGui import QColor
import qshot.loggers

import qshot
from qshot.qt.qthelpers import makeColor, makeBrush
import qshot.configg.gui as config_gui
import qshot.icons2 as qicons
WHITE = config_gui.SCHEME=='light'
from qshot.configg.gui import look
COLORS = look['colors']['accordion']

LOGALOT = False
LOGNAME = qshot.loggers.get_logname(__file__)



class AccordionItem(QGroupBox):
	__debug = qshot.loggers.register_logger(LOGNAME+'.AccordionItem').debug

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
		layout.setContentsMargins( 6, 6, 6, 6 )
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
		#QPixmap( os.path.split( __file__ )[0] + '/icons/closeTriangle.png' )

		self._default_close_icon = self._pixmap
##		self._icon = QPixmap( os.path.split( __file__ )[0] + '/icons/closeTriangle.png' )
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

		#self.fitte = QPixmap(r"C:\Users\joju\Google Drive\qScripts_jj2\qscripts\packages\gui\resources\icons\gray-close-10.png")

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
		#self.__debug('')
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

# GODDAMN - cant get this to work
# not even such a big deal
##	def underMouse(self):
##		'''Returns True if cursor is inside widget area. Overrides defauilt Qt
##		method, which will return False if cursor is over combo view'''
##		targetWidget = self
##		relativeWidgetRect = targetWidget.rect();
##		absoluteWidgetRect = QtCore.QRect(self.mapToGlobal(relativeWidgetRect.topLeft()),
##		                                  self.mapToGlobal(relativeWidgetRect.bottomRight()))
##		prinxt
##		prinxt 'absoluteWidgetRect', absoluteWidgetRect
##
####		QRect *widgetRect = new QRect(mapTo(window(), relativeWidgetRect.topLeft()), mapTo(window(), relativeWidgetRect.bottomRight()));
####		QPoint relativeMousePos = QCursor::pos();
####		QPoint absoluteMousePos = QWidget::mapToGlobal(relativeMousePos);
####		QPoint widgetMousePos = mapTo(window(), relativeMousePos);
##
##
##		pos = QtGui.QCursor.pos()
##		rect = self.rect()
##		leftTop     = self.mapToGlobal(QtCore.QPoint(rect.left(),rect.top()))
##		rightBottom = self.mapToGlobal(QtCore.QPoint(rect.right(),rect.bottom()))
##		globalRect = QtCore.QRect(leftTop.x()+10, leftTop.y()+10, rightBottom.x()-10, rightBottom.y()-10 )
##
##		prinxt 'globalRect', globalRect
##		return absoluteWidgetRect.contains(self.mapToGlobal(pos))
##
##		#prinxt 'underMOuse', self.underMouse()
####		geo = self.geometry()
####		mousePos = self.mapFromGlobal(QtGui.QCursor.pos())
####		prinxt 'geo',geo.contains(mousePos)
##
##
##		prinxt
##		pos_local = QtGui.QCursor.pos()
##		pos_global = self.mapToGlobal(pos_local)
##		#pos_global = QtCore.QPoint(pos_global.x()-10, pos_global.y()-10)
##		prinxt 'pos_local', pos_local
##		prinxt 'pos_global', pos_global
##		prinxt 'pos_parent', self.mapToParent(pos_local)
##		prinxt 'pos_global_parent', self.mapToParent(pos_global)
##
##
##		rect = self.rect()
##		l,t,r,b = rect.left(),rect.top(), rect.right(),rect.bottom()
##		prinxt('l t r b: %s %s %s %s' % (l,t,r,b))
##
####		l,t,r,b = rect.x(),rect.y(), rect.width(),rect.height()
####		prinxt('l t r b: %s %s %s %s' % (l,t,r,b))
##
##
##		left_top     = self.mapToGlobal(QtCore.QPoint(l,t))
##		right_bottom = self.mapToGlobal(QtCore.QPoint(r,b))
##		globalRect_real = QtCore.QRect(left_top.x(), left_top.y(), right_bottom.x(), right_bottom.y() )
##
##		left_top     = self.mapToGlobal(QtCore.QPoint(l+10,t+10))
##		right_bottom = self.mapToGlobal(QtCore.QPoint(r-10,b-10))
##		globalRect_shrunk = QtCore.QRect(left_top.x(), left_top.y(), right_bottom.x(), right_bottom.y() )
##
##		prinxt 'globalRect_real  ', globalRect_real
##		prinxt 'globalRect_shrunk', globalRect_shrunk
##
##		prinxt pos_global.x(), left_top.x(),     pos_global.x() >=  left_top.x()
##		prinxt pos_global.x(), right_bottom.x(), pos_global.x() <=  right_bottom.x()
##		prinxt pos_global.y(), left_top.y(),     pos_global.y() >=  left_top.y()
##		prinxt pos_global.y(), right_bottom.y(), pos_global.y() <=  right_bottom.y()
##
##		#prinxt('local pos:'+str(QtGui.QCursor.pos()))
##		#prinxt('global pos:'+str(QtGui.QCursor.pos()))
##		#prinxt('global pos:'+str(self.mapToGlobal(pos)))
##
##		prinxt('globalRect_real:    %s %s' \
##		      % (globalRect_real.contains(pos_global), globalRect_real))
##		prinxt('globalRect_shrunk:  %s %s' \
##		      % (globalRect_shrunk.contains(pos_global), globalRect_shrunk))
####
####		prinxt('globalRect_real/l:    %s %s' \
####		      % (globalRect_real.contains(pos_local), globalRect_real))
####		prinxt('globalRect_shrunk/l:  %s %s' \
####		      % (globalRect_shrunk.contains(pos_local), globalRect_shrunk))
####		globalRect = globalRect_shrunk
##
####		globalRect = QtCore.QRect(left_top.x(), left_top.y(), right_bottom.x(), right_bottom.y() )
####		globalRect1 = QtCore.QRect(left_top.x()+10, left_top.y()+10, right_bottom.x()-10, right_bottom.y()-10 )
####		globalRect2 = QtCore.QRect(left_top.x(), left_top.y()-10, right_bottom.x(), right_bottom.y()-10 )
####		prinxt(str(globalRect))
####		prinxt('globalRect:    %s %s' \
####		             % (globalRect.contains(pos), globalRect))
####		prinxt('globalRect:    %s %s' \
####		             % (globalRect.contains(self.mapToGlobal(pos)), globalRect))
####		prinxt('globalRect:    %s %s' \
####		             % (rect.contains(self.mapToGlobal(pos)), rect))
####		prinxt('globalRect:    %s %s' \
####		             % (rect.contains(pos), rect))
##
####		prinxt('globalRect+10: %s %s' \
####		             % (globalRect1.contains(self.mapToGlobal(pos)), globalRect1))
####		prinxt('globalRect-10: %s %s' \
####		             % (globalRect2.contains(self.mapToGlobal(pos)), globalRect2))
##
##
####		self.__debug('globalRect:         %s %s' \
####		             % (globalRect.contains(self.mapToParent(pos)), globalRect))
####		self.__debug('globalRect+10:  %s %s' \
####		             % (globalRect1.contains(self.mapToParent(pos)), globalRect1))
####		self.__debug('globalRect-10:    %s %s' \
####		             % (globalRect2.contains(self.mapToParent(pos)), globalRect2))
##
##
##		#prinxt 'rectum', globalRect.contains(self.mapToGlobal(pos))
##		return globalRect_shrunk.contains(pos_global)
##
##	'''
##	QRect relativeWidgetRect = targetWidget->contentsRect();
##	QRect *absoluteWidgetRect = new QRect(QWidget::mapToGlobal(relativeWidgetRect.topLeft()), QWidget::mapToGlobal(relativeWidgetRect.bottomRight()));
##	QRect *widgetRect = new QRect(mapTo(window(), relativeWidgetRect.topLeft()), mapTo(window(), relativeWidgetRect.bottomRight()));
##	QPoint relativeMousePos = QCursor::pos();
##	QPoint absoluteMousePos = QWidget::mapToGlobal(relativeMousePos);
##	QPoint widgetMousePos = mapTo(window(), relativeMousePos);
##
##
##	QRect widgetRect = targetWidget->Geometry();
##	QPoint mousePos = targetWidget->mapFromGlobal(QCursor::pos());
##	if(widgetRect.contains(mousePos))
##	'''

	def mouseReleaseEvent( self, event ):
		self.__debug('')
		if ( self._clicked and self.expandCollapseRect().contains( event.pos() ) ):
			self.toggleCollapsed()
			event.accept()
		else:
			event.ignore()

		self._clicked = False

	def mouseMoveEvent( self, event ):
		pos = event.pos()
		posX, posY = pos.x(), pos.y()
		self.__debug('mouseMoveEvent - x:{0}, y:{1}'.format(posX,posY))
		#if self.clearButtonArea().contains(event.pos()):
		if self.clearButton.rect().contains(event.pos()):
			self.__debug('clearButton.rect().contains(event.pos())')
			#x,y,x2,y2 = self.clearButtonArea()
			#prinxt 'clearButtonArea: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i' % (x,y,x2,y2, posX,posY)
		#prinxt 'mouseMove: posX:%i, posX:%i' % (x,y,x2,y2, posX,posY, isWithinClickArea)
		super(AccordionItem, self).mouseMoveEvent(event)
##
	def mouseEvent( self, event ):
		#event.ignore()
		#prinxt 'mouseEvent'
		pos = event.pos()
		posX, posY = pos.x(), pos.y()

		rect = self.rect()
		l,t,r,b = rect.left(),rect.top(), rect.right(),rect.bottom()

		print 'mouseEvent rect:',l,t,r,b
		#if self.clearButtonArea().contains(event.pos()):
		if self.clearButton.rect().contains(event.pos()):
			x,y,x2,y2 = self.clearButtonArea()
			self.__debug('clearButtonArea: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i' % (x,y,x2,y2, posX,posY))
			#prinxt 'clearButtonArea: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i' % (x,y,x2,y2, posX,posY)
		self.__debug('mouseEvent: posX:%i, isWithinClickArea:%i' % (x,y,x2,y2, posX,posY, isWithinClickArea))
		super(AccordionItem, self).mouseMoveEvent(event)


	def mousePressEvent( self, event ):
		# handle an internal move

		# start a drag event
		#prinxt
		#prinxt 'dragDropRect', self.dragDropRect()

		# Allowed drag area:
		# BLUR: self.dragDropRect().contains( event.pos() ) ):
		x,y,x2,y2 = self.dragDropRect().getRect()
		pos = event.pos()
		posX, posY = pos.x(), pos.y()
		isWithinDragArea = (posX >=x and posX <= x2) and (posY >=y and posY <= y2)

		self.__debug('mousePress:  x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i - isWithinDragArea: %s' \
		             % (x,y,x2,y2, posX,posY, isWithinDragArea))
		#prinxt 'event/contains:', event.pos(), self.dragDropRect().contains( event.pos() )

##		x,y,x2,y2 = self.clearButtonArea().getRect()
##		isWithinClickArea = (posX >=x and posX <= x2) and (posY >=y and posY <= y2)
##		prinxt 'CLICK: x:%i,y:%i,x2:%i,y2:%i - posX:%i, posX:%i - isWithinClickArea: %s' % (x,y,x2,y2, posX,posY, isWithinClickArea)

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

##		# determine if the expand/collapse should occur
##		elif ( event.button() == Qt.LeftButton and self.clearButton.rect().contains( event.pos() ) ):
##			prinxt 'clicked %s'%self.clearButton
##			self.clear_selection.emit()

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
		self.CALLED += 1
		#if self.CALLED % 10 == 0:
		#prinxt 'paintEvent', self.CALLED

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
		if COLORS['show_border']:
			self._paintBorder(painter, w, y, x)

		if self._showClearButton:
			self._paintClearButton(painter, w, y)

		painter.end()


		"""
			# draw the menu text
			#painter.drawText( self.width()-40, y + 3, w, 16, Qt.AlignLeft | Qt.AlignTop, u'▼')

##			#dra the x button
##			if not self.isCollapsed():
##				painter.drawPixmap( self.width()-20, y + 4, self._clear)

			# draw the borders
			#if COLORS['show_border']:

# DRAW X
##			if not self.isCollapsed() and self.MOUSE_OVER:
##				cb = self.clearButton
##				#prinxt (w-cb.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)
##				painter.drawPixmap(w-cb.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)
##				painter.drawPixmap( w-35, y + 6, self._config)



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

		"""

	def _paintHeader(self, y, w, x, painter, height_offset, h, roundness):
		ic_offset = (25, 30)[self.custom_icon]

		# eithr paint header blue or just blue text
		color_whole_header = False
		color_bar = True

		# titlebar body
		if COLORS['fill_header']:
			rect = QtCore.QRect( x+1, y+1, w-1, y+25) # how to fill rounded?
			# paint the header blue when clear button is showing
			if self._showClearButton and color_whole_header:
				#painter.fillRect(rect, QColor(*COLORS['highlightColor']))
				painter.fillRect(rect, QColor(54,106,60))
			else:
				painter.fillRect(rect, makeColor(COLORS['headerColor']))

		# titlebar border
		if COLORS['show_border']:
			pen = QtGui.QPen(QtGui.QColor(*COLORS['border_color'])) # QtGui.QPalette.Shadow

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
			if not QtGui.qt5:
				pixmap = self._pixmap.transformed(QtGui.QMatrix().rotate(90))
				painter.drawPixmap( x + 10, y + 4, pixmap)
			else:
				painter.drawPixmap( x + 10, y + 4, self._pixmap )
			"""
			else:
				painter.drawPixmap( x + 10, y + 4, self._pixmap)
			"""
		else:
			painter.drawPixmap( x + 10, y + 4, self._pixmap )

		# draw the title
		if self.isEnabled():
			if color_whole_header:
				color = 250,250,250
			else:
				color =[ COLORS['textColor'], COLORS['highlightColor'] ][self._showClearButton]

			#color =[ COLORS['textColor'], (255,255,255) ][self._showClearButton]
			#color =[ COLORS['textColor'], (68, 121, 186) ][self._showClearButton]
			#color =[ COLORS['textColor'], COLORS['highlightColor'] ][self._showClearButton]
			pen = QtGui.QPen(QtGui.QColor(*color)) # QtGui.QPalette.Shadow
		else:
			pen = QtGui.QPen(QtGui.QColor(*COLORS['textColor_disabled']))
		painter.setPen(pen)

		font = QtGui.QFont()
		font.setBold(True)
		painter.setFont(font)
		painter.drawText( x + ic_offset, y + 6, w, 16, Qt.AlignLeft | Qt.AlignTop, self.title() )


	def _paintBorder(self, painter, w, y, x):
		pen = QtGui.QPen(QColor(*COLORS['borderColor']))
		painter.setPen(pen)
		if COLORS['show_border']:
			painter.drawLine(x+1, y+25, w-1, y+25)
		elif not self._collapsed or self._collapsed:
			painter.drawLine(x+1, y, w-1, y) # top
			painter.drawLine(x+1, y+25, w-1, y+25) # bottom

			painter.drawLine(x+1, y, x+1, y+25) # left
			painter.drawLine(w-1, y, w-1, y+25) # right

	def _paintClearButton(self, painter, w, y):
		cb = self.clearButton
		#prinxt (w-cb.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)
		painter.drawPixmap(w-cb.iconOffsetRight, y + cb.iconOffsetTop, cb.icon)
		painter.drawPixmap( w-35, y + 6, self._config)

	def showClearButton(self):
		return self._showClearButton

	def setShowClearButton(self, state, repaint=False):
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

##		if qshot.userprefs()['flick']:
##			from qshot.qt.gpl.flickcharm.flickcharm import FlickCharm
##			self.flickCharm = FlickCharm()
##			self.flickCharm.activateOn(self)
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

		import qshot.configg.colors.dark_stylesheet as dark_stylesheet
		self.setVerticalScrollBar(dark_stylesheet.ScrollBar(self))
		self.setHorizontalScrollBar(dark_stylesheet.ScrollBar(self))

	def addItem( self, code, title, widget, collapsed = False ):
		self.setUpdatesEnabled(False)
		item 	= self._itemClass( self, code, title, widget )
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
	#GroupBox.setFlat(True)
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
	app = QApplication([])
	dlg = AccordionWidget(None)

	from qtlib.window2 import launch, DarkScheme


	box = QtGui.QFrame()
	DarkScheme().applyStyle(box)
	gui = demo(box)

	dlg.addItem('a', demo(QGroupBox()))
	dlg.addItem('b', demo(QGroupBox()))
	dlg.addItem('c', demo(QGroupBox()))
	dlg.show()
	app.exec_()