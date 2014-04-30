from qshot.qt import QtGui, QtCore
from qshot.qt import *
from qshot.qt import *
Qt = QtCore.Qt
from qshot.qgrid.delegates import BaseDelegate

THINGS = ['accessories', 'accessory', 'airplane', 'animal', 'appliance',
          'architecture', 'background', 'bike', 'building', 'car', 'cargo',
          'cartoon_animal', 'cartoon_human', 'Character', 'city', 'clothes', 'comp',
          'electronics', 'environment', 'exterior', 'extra', 'food', 'furniture',
          'hero', 'hospital', 'human', 'instrument', 'interior', 'kitchen',
          'kitchenware', 'leisure', 'liquid', 'lowpoly', 'machine', 'main',
          'medical', 'minor', 'misc', 'money', 'nature', 'none', 'robot', 'scene',
          'setdress', 'stationary', 'stationery', 'tool', 'toy', 'trash',
          'vegetation', 'vehicle', 'weapon']



class MouseTrackingDelegate(QtGui.QStyledItemDelegate):
	def __init__(self, parent):
		super(MouseTrackingDelegate, self).__init__(parent)
		self._editorShowing = 0

	def paint(self, painter, option, index):
		if self._editorShowing:
			return
		data = index.data()

		rect = option.rect
		QStyle, QCursor = QtGui.QStyle, QtGui.QCursor

		mouseOver = option.state & QStyle.State_MouseOver \
			and rect.contains(self.parent().viewport() \
				              .mapFromGlobal(QCursor.pos())) \
			and option.state & QStyle.State_Enabled

		isSelected = option.state & QStyle.State_Selected \
			and rect.contains(self.parent().viewport() \
				              .mapFromGlobal(QCursor.pos())) \
			and option.state & QStyle.State_Enabled

		text = ''
		row, col, pos = index.row(), index.column(), QCursor.pos()
		viewport = self.parent().viewport()
		viewport_pos = viewport.mapFromGlobal(pos)
		viewport_rect = rect.getCoords()
		viewport_xy = QtCore.QPoint(viewport_rect[0], viewport_rect[1])
		qtree_corner = self.parent().mapToGlobal(viewport_xy)

		if mouseOver:
			text = ['row/column: %i/%i' % (index.row(), index.column())]
			text.append('cell local coordinates: x:%i, y:%i, w:%i, h:%i' \
			             % (rect.x(), rect.y(), rect.width(), rect.height()))
			text.append('viewport_rect - cell coordinates relative to viewport: %s' % str(viewport_rect))
			text.append('cell coordinates relative to treeview: %s' % str(qtree_corner))
			text.append('mouse position: %i/%i' % (pos.x(), pos.y()))
			text = '\n'.join(text)

		elif isSelected:
			text = 'selected'

		else:
			text = data

		painter.save()
		painter.drawText(rect.x()+2, rect.y()+2, rect.width()-2, rect.height()-2,
				         Qt.AlignLeft | Qt.AlignTop, text)
		painter.restore()

	def sizeHint(self, option, index):
		return QtCore.QSize(200, 100)


class EditWidget(QtGui.QWidget):
	def __init__(self, parent, option, index):
		super(EditWidget, self).__init__(parent)
		layout = QtGui.QHBoxLayout()
		self.setLayout(layout)

		self.button1 = QtGui.QPushButton('This')
		self.button2 = QtGui.QPushButton('That')
		layout.addWidget(self.button1)
		layout.addWidget(self.button2)

		self.setMaximumWidth(option.rect.width())
		self.setMaximumHeight(option.rect.height())
		self.setMinimumWidth(option.rect.width())
		self.setMinimumHeight(option.rect.height())


class FancyEditorExample(QtGui.QStyledItemDelegate):
	"""Basic example of a delegate with an editor consisting of multiple widgets"""
	def __init__(self, parent):
		super(FancyEditorExample, self).__init__(parent)
		self._editorShowing = 0

	def paint(self, painter, option, index):
		if self._editorShowing:
			return
		super(FancyEditorExample, self).paint(painter, option, index)

	def createEditor(self, parent, option, index):
		#cell_coordinates relative to viewport
		coords = option.rect.getCoords()

		self.widget = EditWidget(parent, option, index)
		self.widget.move(coords[0]-10, coords[1]-10)
		self.widget.show()

		# this tells the delegate's paint method to not draw anything while the editor is showing
		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]
		return None




class View(QtGui.QTreeView):
	def __init__(self, *args, **kwargs):
		super(View, self).__init__(*args, **kwargs)
		self.DELEGATE_WITH_EDITOR = None
		self.clicked.connect(self.onClick)

	def onClick(self, index):
		row, col = index.row(), index.column()
		if self.DELEGATE_WITH_EDITOR \
		   and self.DELEGATE_WITH_EDITOR[:2] != [row, col]:
			print self.DELEGATE_WITH_EDITOR[:2],  [row, col], self.DELEGATE_WITH_EDITOR[:2] == [row, col]
			#try:
			self.DELEGATE_WITH_EDITOR[2].widget.close()
##			except:
##				pass
			self.DELEGATE_WITH_EDITOR = None

	def mouseMoveEvent(self, event):
		# force constant refresh in order to update mouse position
		# todo: cell underCursor
		self.model().layoutChanged.emit()
		super(View, self).mouseMoveEvent(event)



class _CompleterDelegateBase(object):
	def createEditor(self, parent, option, index):
		# inline import, to speed up initial load
		import qshot.qt.widgets.fancyCompleter as cmpl

		self.model = option.widget.model()
		self.index = index


		self.widget = cmpl.CompleterWidget(parent, option, index,
		                                   nodes=self.getList(parent, option, index),
		                                   default_value=index.data())

		#get, cell_coordinates relative to viewport, move widget
		coords = option.rect.getCoords()
		self.widget.move(coords[0],coords[1])

		self.widget.show()

		self.widget.itemSelected.connect(self.onItemSelected)
		self.widget.unknownEntered.connect(self.onUnknownEntered)

		# This tells the delegate's paint method to not draw anything while the
		# editor is showing
		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]
		return None


	def getList(self, parent, option, index):
		if self.listGetter:
			return self.listGetter(parent, option, index)
		return THINGS


	def onItemSelected(self, text):
		print 'onItemSelected', text
		self._editorShowing = False
		self.parent().DELEGATE_WITH_EDITOR = None
		show_message(self.parent(), 'onItemSelected: '+ text)
		self.commitData
		self.closeEditor
		self.setModelData(text)


	def onUnknownEntered(self, text):
		print 'onUnknownEntered', text
		self.parent().DELEGATE_WITH_EDITOR = None
		show_message(self.parent(), 'onUnknownEntered: '+ text)


	def setModelData(self, value):
		self.model.setData(self.index, value, QtCore.Qt.EditRole)



	def getValue(self, option, index):
		return index.data()
##		if isinstance(option.widget.model(), QtGui.QStandardItemModel):
##			return index.data()
##		else:
##			# calling internalPointer on model indexes belonging to the wrong
##			# type of model will crash Python
##			item index.internalPointer()


class CompleterDelegateDemo(QtGui.QStyledItemDelegate, _CompleterDelegateBase): #
	def __init__(self, parent, listGetter=None, **kwargs):
		super(CompleterDelegateDemo, self).__init__(parent, **kwargs)

	def listGetter(self, parent, option, index):
		return THINGS

	def paint(self, painter, option, index):
		rect = option.rect
		painter.save()
		painter.drawText(rect.x()+2, rect.y()+2, rect.width()-2, rect.height()-2,
				         Qt.AlignLeft | Qt.AlignTop, self.getValue(option, index))
		painter.restore()

	# --------------------------------------------------------------------------
	# same as qgrid.delegates.Completer from here, except it doesnt inherit
	# BaseDelegate (doesnt work with QStandardItemModel)

	def createEditor(self, parent, option, index):
		# inline import, to speed up initial load
		import qshot.qt.widgets.fancyCompleter as cmpl

		self.model = option.widget.model()
		self.index = index

		self.widget = cmpl.CompleterWidget(parent, option, index,
		                                   nodes=self.getList(parent, option, index),
		                                   default_value=index.data())

		#get, cell_coordinates relative to viewport, move widget
		coords = option.rect.getCoords()
		self.widget.move(coords[0],coords[1])

		self.widget.show()

		self.widget.itemSelected.connect(self.onItemSelected)
		self.widget.unknownEntered.connect(self.onUnknownEntered)

		# This tells the delegate's paint method to not draw anything while the
		# editor is showing
		self._editorShowing = True

		# Once the user clicks on a different cell, the view will know that
		# it should close the current editor
		self.parent().DELEGATE_WITH_EDITOR = [index.row(), index.column(), self]
		return None


	def getList(self, parent, option, index):
		if self.listGetter:
			return self.listGetter(parent, option, index)
		return THINGS


	def onItemSelected(self, text):
		print 'onItemSelected', text
		self._editorShowing = False
		self.parent().DELEGATE_WITH_EDITOR = None
		show_message(self.parent(), 'onItemSelected: '+ text)
		self.commitData
		self.closeEditor
		self.setModelData(text)


	def onUnknownEntered(self, text):
		print 'onUnknownEntered', text
		self.parent().DELEGATE_WITH_EDITOR = None
		show_message(self.parent(), 'onUnknownEntered: '+ text)


	def setModelData(self, value):
		self.model.setData(self.index, value, QtCore.Qt.EditRole)



def show_message(widget, text, timeout=2000):
	from qshot.qt.gpl.message import PopupMessageWidget
	popup = PopupMessageWidget(widget)
	popup.showMessage(text, timeout=timeout)
	popup.updatePosition(QtCore.QPoint((widget.width()-popup.width()-20), 20))
	return popup


class Window(QtGui.QMainWindow):
	def __init__(self):
		super(Window, self).__init__()
		self.resize(700, 500)

		self.sourceView = View()
		self.sourceView.setRootIsDecorated(False)
		self.sourceView.setAlternatingRowColors(True)
		self.sourceView.viewport().setAttribute(QtCore.Qt.WA_Hover)
		self.sourceView.viewport().setMouseTracking(True)

		#self.sourceView.viewport().setAcceptHoverEvents(True)
		for i in range(4):
			self.sourceView.setColumnWidth(i, 200)
		self.sourceView.setItemDelegateForColumn(0, FancyEditorExample(self.sourceView))
		self.sourceView.setItemDelegateForColumn(1, CompleterDelegateDemo(self.sourceView))
		self.sourceView.setItemDelegateForColumn(2, MouseTrackingDelegate(self.sourceView))

		self.setCentralWidget(self.sourceView)

		model = QtGui.QStandardItemModel(0, 3, self)
		for i in range(10):
			model.insertRow(i)
			model.setData(model.index(i, 0), str(i))
			model.setData(model.index(i, 1), THINGS[i])
			model.setData(model.index(i, 2), str(i))
		self.sourceView.setModel(model)

if __name__ == '__main__':

	import sys

	app = QtGui.QApplication(sys.argv)
	window = Window()
	window.show()
	sys.exit(app.exec_())