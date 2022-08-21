'''

This module provides a simple way to draw grids for trees

If you need to make complex editing controlled by a different class you can use
setDelegate.

If you set delegate the delegate should implement any of the folowing functions,
they are optional.::

  def createEditor( self, parent, option, index ):
  def setEditorData( self, editor, index ):
  def setModelData( self, editor, model, index ):

* author		beta@blur.com
* author		Blur Studio
* date		11/18/09
'''
from __future__ import division
from ._import_modules import *
from qshot.qt.QtCore import Qt, QRectF, QLine
from qshot.qt.QtGui import QColor, QItemDelegate, QPen, QLineEdit, QTextDocument, QLinearGradient, QBrush
#QAbstractItemDelegate
class GridDelegate(QItemDelegate):

	def __init__(self, parent, gridColor=None, color=None, richText=False):
		QItemDelegate.__init__(self, parent)
		if not gridColor:
			gridColor = QColor(200,200,200)
		# store the pen for the grid
		self._editor = None
		self._pen = QPen(Qt.SolidLine)
		self._pen.setColor(gridColor)
		self._showRichText = richText
		# store the custom properties

		# gradient on each row
		color1 = (245,245,245)
		color2 = (255,255,255)
		if dark_scheme(): # dark gui scheme
			color = (255,0,0)

		self._gradientStartColor = QColor(*color1)
		self._gradientEndColor = QColor(*color2)

		self._gradiated = True

		self._showColumnBorders = True
		self._showBottomBorder = True
		self._showTree = True
		self._delegate = None
		self.destroyed.connect(self.aboutToBeDestroyed)

		self._parentIsGrouped = True

	def aboutToBeDestroyed(self):
		""" Prevent crashes due to "delete loops" """
		self._delegate = None

	def clearEditor(self):
		"""
			\remarks	clears the reference to this editor
		"""
		try:
			self._editor.close()
			self._editor.deleteLater()
		#TODO: Bare "except" clauses are bad, specify an exception.  At the
		# bare minimum use "except Exception" (brendana 4/4/11)
		except:
			pass
		self._editor = None

	def createEditor(self, parent, option, index):
		"""::

			\remarks	overloaded from QItemDelegate, creates a new editor for the inputed widget
			\param		parent	<QWidget>
			\param		option	<QStyleOptionViewItem>
			\param		index	<QModelIndex>
			\return		<QWidget> editor
		"""
		self.clearEditor()
##		if self._delegate and hasattr(self._delegate, 'createEditor'):
##			self._editor = self._delegate.createEditor(parent, option, index)
##			if not self._editor:
##				return None
##		else:
		self._editor = QLineEdit(parent)
		self._editor.setFocus()
		self._editor.setFocusPolicy(Qt.StrongFocus)
		return self._editor

	def delegate(self):
		return self._delegate

	def drawDisplay(self, painter, option, rect, text):
		if self._showRichText:
			# create the document
			doc = QTextDocument()
			doc.setTextWidth(float(rect.width()))
			doc.setHtml(text)
			# draw the contents
			painter.translate(rect.x(), rect.y())
			doc.drawContents(painter, QRectF(0, 0, float(rect.width()), float(rect.height())))
			painter.translate(-rect.x(), -rect.y())
		else:
			QItemDelegate.drawDisplay(self, painter, option, rect, text)

	def drawGradient(self, painter, option, index):
		gradient = QLinearGradient()
		gradient.setColorAt(0.0, self.gradientStartColor())
		gradient.setColorAt(1.0, self.gradientEndColor())
		gradient.setStart(option.rect.left(), option.rect.top())
		gradient.setFinalStop(option.rect.left(), option.rect.bottom())
		brush = QBrush(gradient)
		painter.setPen(Qt.NoPen)
		painter.setBrush(brush)
		painter.drawRect(option.rect)

	def drawGrid(self, painter, style, index):
		""" draw gridlines for this item """
		data = index.model()._modelData(index, Qt.UserRole)
		painter.setBrush(Qt.NoBrush)
		painter.setPen(self.pen())
		# draw the lines
		lines = []
		# add the column line
		if self.showColumnBorders():
			lines.append(QLine(style.rect.right(), style.rect.y(), style.rect.right(), style.rect.bottom()))
		# determine if this line should be drawn to the 0 mark
		x = style.rect.x()
		if not ((self.showTree() and self.showColumnBorders()) or index.column()):
			x = 0
		elif not index.column() and x:
			lines.append(QLine(x, style.rect.y(), x, style.rect.bottom()))
		# add the bottom line
		if (self.showBottomBorder()):
			lines.append(QLine(x, style.rect.bottom(), style.rect.right(), style.rect.bottom()))
		painter.drawLines(lines)

	def isGradiated(self):
		return self._gradiated

	def editor(self):
		""" ::

			\remarks	returns the current editor for this delegate
			\return		<QWidget> || None
		"""
		return self._editor

	def gradientStartColor(self):
		return self._gradientStartColor

	def gradientEndColor(self):
		return self._gradientEndColor

	def gridColor(self):
		""" returns the color for the current pen """
		return self._pen.color()

	def paint(self, painter, option, index):
		""" draw the delegate and the grid """
		if self._parentIsGrouped:
			data = index.internalPointer()

			if hasattr(dark_scheme, 'isGroupingRow') and data.isGroupingRow:
				# Todo: Delegate bug if NEW row; we get TreeItem, probably expected Row
				QItemDelegate.paint(self, painter, option, index)
				return
		if self._gradiated:
			# Draw the gradiant (except of grouping row)
			self.drawGradient(painter, option, index)

		QItemDelegate.paint(self, painter, option, index)
		self.drawGrid(painter, option, index)

	def pen(self):
		""" returns this delegate's pen """
		return self._pen

	def setDelegate(self, delegate):
		self._delegate = delegate

	def setEditorData(self, editor, index):
		if self._delegate and hasattr(self._delegate, 'setEditorData'):
			self._delegate.setEditorData(editor, index)
		else:
			QItemDelegate.setEditorData(self, editor, index)

	def setGradiated(self, state):
		self._gradiated = state

	def setGridColor(self, color):
		""" sets the pen color for this delegate """

		self._pen.setColor(QColor(color))

	def setPen(self, pen):
		""" sets the current grid delegate pen """

		self._pen = QPen(pen)

	def setGradientEndColor(self, clr):
		self._gradientEndColor = clr

	def setGradientStartColor(self, clr):
		self._gradientStartColor = clr

	def setModelData(self, editor, model, index):
		if self._delegate and hasattr(self._delegate, 'setModelData'):
			self._delegate.setModelData(editor, model, index)
		else:
			QItemDelegate.setModelData(self, editor, model, index)

	def setShowBottomBorder(self, state=True):
		""" sets whether or not bottom borders are drawn """
		self._showBottomBorder = state

	def setShowColumnBorders(self, state=True):
		""" sets whether or not column borders are drawn """
		self._showColumnBorders = state

	def setShowTree(self, state=True):
		""" sets whether or not the delegate show a tree """
		self._showTree = state

	def setShowRichText(self, state=True):
		self._showRichText = state

	def showBottomBorder(self):
		""" returns if this item shows the bottom divider """
		return self._showBottomBorder

	def showColumnBorders(self):
		""" returns if this item shows the column divider """
		return self._showColumnBorders

	def showRichText(self):
		return self._showRichText

	def showTree(self):
		""" returns if this item shows a tree """
		return self._showTree


##import time
##tm = time.time()
##from camelot.view.controls.editors.imageeditor import ImageEditor
##from camelot.view.controls.delegates.imagedelegate import ImageDelegate
##print "camelot %s seconds" % (round(time.time()-tm, 4) )

class ImageDelegate(GridDelegate):
	##	def paint(self, painter, option, index):
	##		data = index.internalPointer().itemData[1]
	##
	##		painter.fillRect(option.rect, QtGui.QColor(191,222,185))
	##
	##		image = QtGui.QImage(str(data['value_display']))
	##		pixmap = QtGui.QPixmap.fromImage(image)
	##		pixmap.scaled(50, 40, QtCore.Qt.KeepAspectRatio)
	##		painter.drawPixmap(option.rect, pixmap)
	##
	##		#if self._gradiated:
	##		#	self.drawGradient(painter, option, index)
	##		QtGui.QItemDelegate.paint(self, painter, option, index)
	##		self.drawGrid(painter, option, index)

	#editor = ImageEditor
	margin = 1

	def paint(self, painter, option, index):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		painter.save()
		self.drawBackground(painter, option, index)

		##data = index.data(Qt.DisplayRole)
		data = index.internalPointer().itemData[1]

		if data['value_display']:
			##pixmap = QtGui.QPixmap(index.data(Qt.DisplayRole))
			pixmap = QtGui.QPixmap(str(data['value_display']))
			if pixmap.width() > 0 and pixmap.height() > 0:
				rect = option.rect
				w_margin = max(0, rect.width() - pixmap.width())//2 + self.margin
				h_margin = max(0, rect.height()- pixmap.height())//2 + self.margin
				rect = QtCore.QRect(rect.left() + w_margin,
								    rect.top() + h_margin ,
								    rect.width() - w_margin * 2,
								    rect.height() - h_margin * 2 )
				painter.drawPixmap( rect, pixmap )
				pen = QtGui.QPen(Qt.transparent)
				pen.setWidth(3)
				painter.setPen(pen)
				painter.drawRect(rect)
		else:
			if self._gradiated:
				self.drawGradient(painter, option, index)
			QtGui.QItemDelegate.paint(self, painter, option, index)
			self.drawGrid(painter, option, index)

		painter.restore()

	def sizeHint(self, option, index) :
		return QtCore.QSize(60, 40) # whatever your dimensions are

	def flags(self, index):
		return Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable

####from  qshot.qt.QtCore import *
####from  qshot.qt.QtGui import *
##
##class HTMLDelegate(GridDelegate):
##	def drawDisplayX(self, painter, option, rect, text):
##		# create the document
##		doc = QtGui.QTextDocument()
##		doc.setTextWidth(float(rect.width()))
##		doc.setHtml("<b>2910</b><br><font color=red>2920<font> (+10) QItemDelegate.__init__(self, parent)if not gridColor:gridColor = QColor(200,200,200)")#%record[0])
##
##		# draw the contents
##		painter.translate(rect.x(), rect.y())
##		doc.drawContents(painter, QRectF(0, 0, float(rect.width()), float(rect.height())))
##		painter.translate(-rect.x(), -rect.y())
##
##
##		# draw the gradiation
##		if self._gradiated:
##			self.drawGradient(painter, option, index)
##		QItemDelegate.paint(self, painter, option, index)
##		self.drawGrid(painter, option, index)
##
##
##
##	def drawDisplay(self, painter, option, rect, text):
##		#if self._showRichText:
##		# create the document
##		doc = QTextDocument()
##		doc.setTextWidth(float(rect.width()))
##		doc.setHtml(text)
##		# draw the contents
##		painter.translate(rect.x(), rect.y())
##		doc.drawContents(painter, QRectF(0, 0, float(rect.width()), float(rect.height())))
##		painter.translate(-rect.x(), -rect.y())
##		#else:
##		#	QItemDelegate.drawDisplay(self, painter, option, rect, text)
##
##	def flags(self, index):
##		return Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable
##
####	def sizeHint(self, option, index):
####		model = index.model()
####		#record = model.listdata[index.row()]
####		doc = QTextDocument(self)
####		doc.setHtml("<b>1</b>")#%record[0])
####		doc.setTextWidth(option.rect.width())
####		return QSize(doc.idealWidth(), doc.size().height())
####
####	def flags(self, index):
####		return Qt.ItemIsEnabled | Qt.ItemIsSelectable