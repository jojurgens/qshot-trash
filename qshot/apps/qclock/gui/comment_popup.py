from __future__ import print_function, division

import qshot
import qshot.qt.qtawesome as qtaw
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.projexui.xpopupwidget as xpopup
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.QtGui import QColor, QBrush, QPalette
from .. import config

from qshot import loggers
from qshot.qsix import unicode
LOG = loggers.getLogger(__name__)

qq = 'tw_'   if qshot._QCLOCK_VERSION==3 else ''
trw = 'trw' if qshot._QCLOCK_VERSION==3 else ''

def createPopups(parent):
	if not config.SHOW_COMMENT_POPUP:
		qshot.RAISE_HELL('SHOW_COMMENT_POPUP is False')
	popup = CommentPopup(parent)
	popup.setAnchor(popup.Anchor.TopLeft)
	bubble = Bubble(parent)
	popup.hide()
	bubble.hide()
	return popup, bubble

def showPopup(self, parent, option, index, editor):
	view = self.parent()
	indexAt = view.indexAt(QtGui.QCursor.pos())
	itemAt = indexAt.internalPointer()
	item   = index.internalPointer()

	if not item.__dict__:
		# Long story...
		raise RuntimeError('item has been cleared due to reload.')
		return
	else:
		try:
			rowdata = item.sourceData.__dict__.copy()
		except:
			rowdata = item.sourceData.copy()
		[rowdata.pop(k, None) for k in ('_rowCachedAttributes18',
										'_rowColumnConfig18', '_rowSourceData18' )]

	column = item.columnConfig(index.column())
	colname = column.code
	daydata = item.sourceData[trw+'days'][colname]

	rect = view.visualRect(index)
	popup = view.editorPopup
	bubble = view.bubblePopup
	if popup.isVisible():
		popup.save()
	popup.resize(150, 50)
	popup.setMaximumHeight(50)

	globalPos = popup.globalPos(index)
	popup.popup(globalPos, offsetX=10, offsetY=2, activateWindow=False)

	# fixme: Add user to context?
	context = {
		'day': colname,
		'rows': [rowdata],
		'text': rowdata[trw+'days'][colname].get('comment') or ''
	}
	popup.setContext(context)

	# position bubbleBox, whether or not it is visible
	rect = view.visualRect(index)
	localPos = QtCore.QPoint(rect.x() + rect.width() - 24,
							 rect.y() // 1 - 10)
	globalPos = view.mapToGlobal(localPos)
	globalPosAdjust = QtCore.QPoint(globalPos.x(), globalPos.y()+70)
	pos = bubble.globalPos(index)
	bubble.move(pos)

	if daydata.get('comment'):
		popup.show()
		bubble.hide()
	else:
		popup.hide()
		bubble.show()


class Bubble(QtGui.QPushButton):
	def __init__(self, parent):
		super(Bubble, self).__init__(parent)
		icon = qtaw.icon('fa.commenting',
		                 options=[{
		                     'color': 'white',
							 'scale_factor': 1,
		                     'opacity': 0.7
		                 }])
		self.setIcon(icon)
		self.setFlat(True)
		self.setStyleSheet('background-color: none')
		palette = self.palette();
		palette.setColor(QtGui.QPalette.Active, QtGui.QPalette.Base, Qt.transparent);
		palette.setColor(QtGui.QPalette.Inactive, QtGui.QPalette.Base, Qt.transparent);
		self.setPalette(palette)

	def globalPos(self, index):
		view = self.parent()
		rect = view.visualRect(index)
		localPos = QtCore.QPoint(rect.x() + rect.width() - 24,
								 rect.y() // 1 - 10)
	##    posText = 'local:   %ix%i' % (localPos.x(), localPos.y())
		globalPos = view.mapToGlobal(localPos)
		globalPosAdjust = QtCore.QPoint(globalPos.x(), globalPos.y() + OFFSET_Y)
		pos = view.mapFromGlobal(globalPosAdjust)
		pos.setX(pos.x() + 20)
		pos.setY(pos.y() - 20)
		return pos

	def isUnderCursor(self):
		geo = self.geometry()
		pos = self.pos()
		posGlobal = self.parent().mapToGlobal(pos)
		globalRect = QtCore.QRect(posGlobal.x(), posGlobal.y(),
								  geo.width(), geo.height())
		mousePos = QtGui.QCursor.pos()
		return globalRect.contains(mousePos)

OFFSET_Y = 70

class CommentPopup(xpopup.XPopupWidget):
	textChanged = QtCore.Signal(unicode)

	def __init__(self, *args, **kwargs):
		super(CommentPopup, self).__init__(*args, **kwargs)
		self.setObjectName('CommentPopup')
		self.context = None

		palette = self.palette()
		grey = 60
		brush = QBrush(QColor(grey,grey,grey))
		palette.setBrush(QPalette.Base, brush)
		palette.setBrush(QPalette.Window, brush)

		self.setPalette(palette)
		self._scrollArea.setWidgetResizable(False)
		self._autoCloseOnFocusOut = True
		self._popupPadding  = 0
		#self._sizeGrip.hide()
		#self._buttonBox.hide()
		#self._closeButton.hide()

	def build(self, *x):
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.label = qtw.Label(self, 'Add Comment',
							   parentLayout = self.mainLayout,
							   styleSheet='color:grey; font: 9pt "courier"')

		self.textEdit = CommentTextEdit(self)
		self.textEdit.cancel.connect(lambda: self.hide(save=False))
		self.textEdit.finished.connect(lambda: self.hide(save=True))
		self.textEdit.setObjectName('CommentPopup/textEdit')

		self.mainLayout.addWidget(self.textEdit)
		self.mainLayout.setContentsMargins(5,5,5,5)

	def setContext(self, context):
		self.context = context
		self.textEdit.setPlainText(context['text'])
		self.label.setVisible(context['text'] in (None, ''))

	##def close(self):
	##	LOG.debug('CommentPopup.close')
	##	super(CommentPopup, self).close()
    ##
	##def closeEvent(self, e):
	##	LOG.debug('CommentPopup.closeEvent')
	##	super(CommentPopup, self).closeEvent(e)

	def hide(self, save=True):
		LOG.debug('CommentPopup.hide')
		if save:
			self.save()
		super(CommentPopup, self).hide()

	def save(self):
		if not self.context:
			return
		text = self.textEdit.toPlainText()
		existingComment = self.context['text'] or ''

		if text != existingComment:
			ctx = self.context
			LOG.debug(u"%s %s" % (ctx['day'], ctx['rows'][0]['code']))
			LOG.debug(u"new comment: '%s'" % text)
			LOG.debug(u"old comment: '%s'" % existingComment)
			app = qshot.get_app(self)
			app.message_from_child(config.constants.POPUP_COMMENT_CHANGED,
								   {'context': self.context,
									'text': text})
	def isUnderCursor(self):
		mousePos = QtGui.QCursor.pos()
		print('box under cursor: %s' % self.geometry().contains(mousePos))
		return self.geometry().contains(mousePos)

	def globalPos(self, index):
		view = self.parent()
		rect = view.visualRect(index)
		localPos = QtCore.QPoint(rect.x() + rect.width() // 2,
								 rect.y() + 5)
		globalPos = view.mapToGlobal(localPos)
		globalPosAdjust = QtCore.QPoint(globalPos.x(), globalPos.y() + OFFSET_Y)
		return globalPosAdjust


class CommentTextEdit(QtGui.QPlainTextEdit):
	cancel = QtCore.Signal()
	finished = QtCore.Signal()

	def keyPressEvent(self, event):
		if event.key()==Qt.Key_Escape:
			self.cancel.emit()
		elif event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Tab):
			self.finished.emit()
		else:
			super(CommentTextEdit, self).keyPressEvent(event)
