# -*- coding: utf-8-*-

from random import randint
import datetime
import qshot
from  qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
if qshot.QGRID1:
	from qshot.qgrid.controller import Controller
	import qshot.qgrid.columns as qgrid_columns
	import qshot.qgrid.data as qgrid_data
	from qshot.qgrid.delegates_base import BaseDelegate
else:
	from qshot.qgrid2.controller import Controller
	import qshot.qgrid2.columns as qgrid_columns
	import qshot.qgrid2.data as qgrid_data
	from qshot.qgrid2.delegates_base import BaseDelegate

IMAGEWIDTH = 240
FRAMES = 20


class FilmStripDelegateOld(BaseDelegate):
	def paint(self, painter, option, index):
		data = index.internalPointer()

		rect = option.rect
		height = rect.height()
		offsetText_right = 53
		fontColor = None
		offset, mouse_x, isInDragArea = \
		    self.paintImage(index, rect, option, painter)
		self.drawMouseOverInfo(option, index, isInDragArea, mouse_x, painter, fontColor)
		self.drawText_leftTop(option, rect, painter, fontColor)
##
##
	def drawMouseOverInfo(self, option, index, isInDragArea, mouse_x, painter, fontColor):
		self._docTopRight = QtGui.QTextDocument()
		self._docTopRight.setDefaultFont(option.font)

		bottomLeft = option.rect.bottomLeft()

		if option.state == QtGui.QStyle.State_MouseOver:
			self._docTopRight.setHtml('State_MouseOver')
		elif self.cellIsUnderCursor(index):
			text = '<font color=yellow>row/column: %i/%i - %s %s - x/y: %s/%s' \
		        % (index.row(), index.column(), mouse_x, isInDragArea, option.rect.x()+5, bottomLeft.y()-20)
			self._docTopRight.setHtml(text)
			print 'row/column', index.row(), index.column(), ' - x/h', option.rect.x()+5, option.rect.height()-20
		else:
			self._docTopRight.setHtml(u'>>')

		painter.save()

		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
		#painter.setPen(fontColor.toRgb()) # does this work?

		textXY = QtCore.QPoint(bottomLeft.x(), bottomLeft.y()-20)# left/top corner to place text
		painter.translate(textXY)
		#painter.setClipRect(option.rect.translated(textXY))

		#self._docTopRight.documentLayout()
		self._docTopRight.documentLayout().draw(painter, ctx)
		painter.restore()

	def drawText_leftTop(self, option, rect, painter, fontColor):
		self._docTopLeft = QtGui.QTextDocument()
		self._docTopLeft.setDefaultFont(option.font)

		textTop = ('F@red>x/F  F@yellow>y/F  F@green>w/F  F@lightBlue>h/F'
	               ' = F@red>%s/F  F@yellow>%s/F  F@green>%s/F  F@lightBlue>%s/F')\
	        % (rect.x(), rect.y(), rect.width(), rect.height())
		textTop = textTop.replace('F@', '<font color=').replace('/F', '</font>')

		textTop += '<font color=yellow><br>thumbnailWidth: %i<br>rowHeight: %i' \
				% (self._delegatesSharedConfig['thumbnailWidth'],
		           self._delegatesSharedConfig['rowHeight'])
		textTop += str([option.rect.left(),
		               option.rect.top()])
		self._docTopLeft.setHtml(textTop)

		painter.save()
		ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
		#painter.setPen(fontColor.toRgb()) # does this work?

		topLeft = option.rect.topLeft()
		textXY = QtCore.QPoint(topLeft.x()+2, topLeft.y()+2) # left/top corner to place text
		painter.translate(textXY)
		painter.setClipRect(option.rect.translated(-textXY))

		self._docTopLeft.documentLayout().draw(painter, ctx)
		painter.restore()


	def paintImage(self, index, rect, option, painter):
		#mouseX = 0
		start, end = 10, rect.width()-10

		mouse = QtGui.QCursor.pos()

		# this gives us the mouse position relative to the TreeView, NOT the cell
		# so if the fiolmstrip cell isnt the FIRST column, this won't work
		mousePosLocal = option.widget.mapFromGlobal(QtGui.QCursor.pos())
		mouse_x = mousePosLocal.x()
		isInDragArea = mouse_x >= start and mouse_x <= end

		imageWidth = IMAGEWIDTH
		imageHeight = self._delegatesSharedConfig['rowHeight']
		self.frames = 20
		self._pixMap = QtGui.QPixmap(qshot.storage('xxx')+r"thumbnails\big_buck_bunny\Version\67\08_a-team_001_filmstrip_320.jpg")

		#if not self.cellIsUnderCursor(index):
		offset = 0
		#else:
		if self.cellIsUnderCursor(index)\
		   and (isInDragArea or mouse_x <= end+10):
			unitsPerFrame = imageWidth/self.frames
			offset = imageWidth * (mouse_x/unitsPerFrame)
			#offset = self._offset
		#else:
		#	offset = 120

		painter.setClipRect(rect)
		painter.drawPixmap(-offset, rect.y(), self._pixMap)
		return offset, mouse_x, isInDragArea
##
	def event(self, event):
		if event.type()==QtCore.QEvent.MouseMove:
			print event
		if event.type()==QtCore.QEvent.FilmStripChange:
			print event
		return super(FilmStripColumn, self).event(event)
##
	def cellIsUnderCursor(self, index):
		return self.underCursor['index'] and\
		       (index.row(), index.column()) ==\
		       (self.underCursor['index'].row(), self.underCursor['index'].column())

##	def sizeHint(self, option, index):
##		return QtCore.QSize(1, 135)



class FilmStripColumn(qgrid_columns.Column):
	_defaults = {
	    'name': 'FilmStrip',
	    'nicename': 'FilmStrip',
	    'datatype': 'filmstrip',
	    #'cellClass': 123, # defined below
	    'cellDelegateClass': FilmStripDelegateOld
	    #'cellContextMenu': 123 # defined below
	}



COLUMNS = [
    {'code': 'thumbnail',
     'nicename': 'drit',
     'datatype': 'filmstrip'},
    {
        'code': 'image',
        'nicename': 'kuk',
        'datatype': 'image',
        'editable': False,
        'width': IMAGEWIDTH,
        'thumbnail_sizes': [(64,36),(128,72),(320,180)],
        'image_ratio': 1.7777 #16:9
    },{
        'code': 'icon',
        'datatype': 'icon',
        'hoverImage': qicons.balls.yellow,
        'editable': True
    }
]
DATA = []
for i in range(10):
	d = {}
	d['code']  = 'demo-%i' % i
	d['image']  = qicons.ICONS + 'BigBuckBunny_640.png'
	d['icon'] = qicons.balls.green
	d['_thumbnail'] = str({'filmstrip': {'created_at': datetime.datetime(2018, 1, 30, 14, 37, 0, 847000),
	                                 'framenums': [],
	                                 'frames': 16,
	                                 'gapsize': 25L,
	                                 'imageHeight': 180,
	                                 'imageWidth': 5120,
	                                 'path': Path(u'S:/pipeline/qshot_storage2/thumbnails/kutoppen/Version/80573/q001.0_s001.0_filmstrip_%i.jpg'),
	                                 'sizes': '320'},
	                   'thumbnail': {'created_at': datetime.datetime(2018, 1, 30, 14, 37, 0, 847000),
	                                 'imageHeight': 72,
	                                 'path': Path(u'S:/pipeline/qshot_storage2/thumbnails/kutoppen/Version/80573/q001.0_s001.0_thumbnail_%i.jpg'),
	                                 'sizes': [64, 128, 240, 320, 512, 720],
	                                 'sourceframe': 1199},
	                   })
	d['mouseMove'] = ''
	DATA.append(d)
# ------------------------------------------------------------------------------

class ReceiveDropButton(QtGui.QPushButton):
	def __init__(self, parent):
		super(ReceiveDropButton, self).__init__(parent)
		self.setAcceptDrops(True)
		self.setText('Drop Here')
		self.setAcceptDrops(True)
		#self.setDragEnabled(True)
		#self.setDragDropMode(QAbstractItemView.InternalMove)


	def dragEnterEvent(self, event):
		event.acceptProposedAction()
		super(ReceiveDropButton, self).dragEnterEvent(event)
##		if event.mimeData().hasFormat('application/qgrid_dragdrop'):
##			if event.source() == self:
##				event.setDropAction(QtCore.Qt.MoveAction)
##				event.accept()
##			else:
##				event.acceptProposedAction()
##		else:
##			event.ignore()
	#dragMoveEvent = dragEnterEvent

	def dragMoveEvent(self, event):
		super(ReceiveDropButton, self).dragMoveEvent(event)


	def dropEvent(self, event):
		print 'dropEvent'
		if event.mimeData().hasFormat('application/qgrid_dragdrop'):
			itemData = event.mimeData().data('application/qgrid_dragdrop')
			dataStream = QtCore.QDataStream(itemData, QtCore.QIODevice.ReadOnly)

			pixmap = QtGui.QPixmap()
			offset = QtCore.QPoint()
			dataStream >> pixmap >> offset

			newIcon = QtGui.QLabel(self)
			newIcon.setPixmap(pixmap)
			newIcon.move(event.pos() - offset)
			newIcon.show()
			newIcon.setAttribute(QtCore.Qt.WA_DeleteOnClose)

			if event.source() == self:
				event.setDropAction(QtCore.Qt.MoveAction)
				event.accept()
			else:
				event.acceptProposedAction()
		else:
			event.ignore()


##
##	def dropEvent(self, event):
##		prinxt 'dropEvent'
##		if event.mimeData().hasFormat('application/qgrid_dragdrop'):
##			itemData = event.mimeData().data('application/qgrid_dragdrop')
##			dataStream = QtCore.QDataStream(itemData, QtCore.QIODevice.ReadOnly)
##
##			pixmap = QtGui.QPixmap()
##			offset = QtCore.QPoint()
##			dataStream >> pixmap >> offset
##
##			newIcon = QtGui.QLabel(self)
##			newIcon.setPixmap(pixmap)
##			newIcon.move(event.pos() - offset)
##			newIcon.show()
##			newIcon.setAttribute(QtCore.Qt.WA_DeleteOnClose)
##
##			if event.source() == self:
##				event.setDropAction(QtCore.Qt.MoveAction)
##				event.accept()
##			else:
##				event.acceptProposedAction()
##		else:
##			event.ignore()


##		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
##		l = []
##		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
##			l.append(url.toLocalFile()) # url.toEncoded()
##
##		prinxt l

	def dragLeaveEvent(self, event):
		event.accept()
		super(ReceiveDropButton, self).dragLeaveEvent(event)

	def dropEvent(self, event):
		print event.mimeData().text()


class DemoWindow(QtGui.QMainWindow):
	def __init__(self, parent):
		super(DemoWindow, self).__init__(parent)

		self.centralwidget = QtGui.QWidget(self)
		self.verticalLayout = QtGui.QHBoxLayout(self.centralwidget)
		self.setCentralWidget(self.centralwidget)

		self.grid = Controller(
		    name = 'qGrid Demo',
			app_id = ['demo', '1'],
		    # initialView = 'boxView',
			data = DATA,
			columnConfig = COLUMNS
		)

		self.verticalLayout.addWidget(self.grid.views.views()[0])
		self.verticalLayout.addWidget(self.grid.views.views()[1])
		self.grid.views.views()[1].show()

		lay = QtGui.QVBoxLayout()
		#lay.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Expanding))
		lay.addWidget(ReceiveDropButton(self))
		self.verticalLayout.addLayout(lay)
		self.resize(1100, 800)

if __name__=='__main__':
	from qshot.qt.launch import launch
	launch(DemoWindow, dark=True)