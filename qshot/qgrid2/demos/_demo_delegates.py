from qshot.qt import QtGui, QtCore, Qt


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