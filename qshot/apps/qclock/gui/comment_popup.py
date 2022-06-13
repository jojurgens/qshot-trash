from  __future__ import division
import qshot
import qshot.qt.qtawesome as qtaw
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.projexui.xpopupwidget as xpopup
from qshot.qt import QtGui, QtCore, Qt
from .. import config

from qshot import loggers
LOG = loggers.getLogger(__name__)

def createPopups(parent):
	popup = PopupBooger(parent)
	popup.setAnchor(popup.Anchor.TopLeft)
	bubble = Bubble(parent)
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
		#print('item.__dict__: %i' % len(item.__dict__))
		try:
			rowdata = item.sourceData.__dict__.copy()
		except:
			rowdata = item.sourceData.copy()
		[rowdata.pop(k, None) for k in ('_rowCachedAttributes18',
										'_rowColumnConfig18', '_rowSourceData18' )]

	column = item.columnConfig(index.column())
	colname = column.code
	daydata = item.sourceData['days'][colname]

	rect = view.visualRect(index)
	popup = view.editorPopup
	bubble = view.bubblePopup
	if popup.isVisible():
		popup.save()
	#bubble.hide()
	if 1:#daydata.get('comment'):
		# position commentBox, whether or not it is visible
##		localPos = QtCore.QPoint(rect.x() + rect.width() // 2,
##								 rect.y() + 5)
##	##    posText = 'local:   %ix%i' % (localPos.x(), localPos.y())
##		globalPos = view.mapToGlobal(localPos)
##		globalPosAdjust = QtCore.QPoint(globalPos.x(), globalPos.y()+70)
##		assert globalPosAdjust == popup.globalPos(view, index)
		#activity = item.sourceData['days'][colname]['activity_label']
		#indexAt = view.indexAt(view._drag['eventPos'])
		#popup.popup()
##        posText += '\nglobal:  %ix%i' % (globalPos.x(), globalPos.y())
##        posText += '\nglobal2: %ix%i' % (globalPosAdjust.x(), globalPosAdjust.y())
##        posText += '\ncursor:  %ix%i' % (QtGui.QCursor.pos().x(), QtGui.QCursor.pos().y())
		## fuckThisPos =
		popup.resize(150, 50)

		#pos = view.visualRect(index)
		#pos = self.visualRect(indexAt)
		#pos = editor.pos()
		#pos.setY(pos.y()+10)
		#print(pos)
		#popup.popup(offsetY=20)
		#if 'dev' in __file__:
		if config.SHOW_COMMENT_POPUP:
			globalPos = popup.globalPos(index)
			popup.popup(globalPos, offsetX=10, offsetY=2, activateWindow=False)
##	##        popup.setDebugText("""
##	##indexAt:   {indexAt}
##	##index:     {index}
##	##itemAt:    {itemAt}
##	##colname:   {colname}
##	##activity:  {daydata[activity_label]}
##	##hours:     {daydata[hours]}
##	##comment:   {daydata[comment]}
##	##        """.format(**locals()))
##			if 'dev' in __file__:
##				popup.setDebugText("""{colname} - {daydata[activity_label]}""".format(**locals()))
##			try:
##				rowdata = item.sourceData.__dict__.copy()
##			except:
##				rowdata = item.sourceData.copy()
##			[rowdata.pop(k, None) for k in ('_rowCachedAttributes18',
##											'_rowColumnConfig18', '_rowSourceData18' )]

			# fixme: Add user to context?
			context = {
				'day': colname,
				'rows': [rowdata],
				'text': rowdata['days'][colname].get('comment') or ''
			}
			#'user':
			popup.setContext(context)#['comment'])
		#return editor
	if 1:
		# position bubbleBox, whether or not it is visible
		rect = view.visualRect(index)
		localPos = QtCore.QPoint(rect.x() + rect.width() - 24,
								 rect.y() // 1 - 10)
		#  #  posText = 'local:   %ix%i' % (localPos.x(), localPos.y())
		globalPos = view.mapToGlobal(localPos)
		globalPosAdjust = QtCore.QPoint(globalPos.x(), globalPos.y()+70)
		pos = bubble.globalPos(index)
		#assert globalPosAdjust == pos
		bubble.move(pos)
		#print(bubble.parent().mapFromGlobal(globalPosAdjust))
		#bubble.show()
		#popup.hide()

	if daydata.get('comment'):
		#editor.setFocus()
		popup.show()
		bubble.hide()
	else:
		popup.hide()
		bubble.show()


		#rect = view.visualRect(index)
		#localPos = QtCore.QPoint(rect.x() + rect.width() // 2,
		#                         rect.y() + 5)
		#posText = 'local:   %ix%i' % (localPos.x(), localPos.y())
		#globalPos = view.mapToGlobal(localPos)


from qshot.qt import QtGui
from qshot.qt.QtGui import QColor, QBrush, QPalette

class Bubble(QtGui.QPushButton):
	#clicked = QtCore.Signal()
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
		#self.setAttribute()
		palette = self.palette();
		palette.setColor(QtGui.QPalette.Active, QtGui.QPalette.Base, Qt.transparent);
		palette.setColor(QtGui.QPalette.Inactive, QtGui.QPalette.Base, Qt.transparent);
		self.setPalette(palette)

		#self.clicked.connect(self.onClicked)

	#def onClicked(self):
	#	self.clicked.emit()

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

	#def isUnderCursor(self):
	#	import qshot.apps.qclock.scratch as kuk
	#	reload(kuk)
	#	return kuk.bubbleUnderMouse(self)

	def isUnderCursor(self):
		geo = self.geometry()
		pos = self.pos()
		posGlobal = self.parent().mapToGlobal(pos)
		globalRect = QtCore.QRect(posGlobal.x(), posGlobal.y(),
								  geo.width(), geo.height())
		mousePos = QtGui.QCursor.pos()
		return globalRect.contains(mousePos)

OFFSET_Y = 70

class PopupBooger(xpopup.XPopupWidget):
	def isUnderCursor(self):
		mousePos = QtGui.QCursor.pos()
		print('box under cursor: %s' % self.geometry().contains(mousePos))
		return self.geometry().contains(mousePos)

	def globalPos(self, index):
		view = self.parent()
		rect = view.visualRect(index)
		localPos = QtCore.QPoint(rect.x() + rect.width() // 2,
								 rect.y() + 5)
	##    posText = 'local:   %ix%i' % (localPos.x(), localPos.y())
		globalPos = view.mapToGlobal(localPos)
		globalPosAdjust = QtCore.QPoint(globalPos.x(), globalPos.y() + OFFSET_Y)
		return globalPosAdjust

	textChanged = QtCore.Signal(unicode)

	def __init__(self, *args, **kwargs):
		super(PopupBooger, self).__init__(*args, **kwargs)
		self.setObjectName('CommentPopup')
		self.context = None

		palette = self.palette()
		grey = 60
		brush = QBrush(QColor(grey,grey,grey))
		palette.setBrush(QPalette.Base, brush)
		palette.setBrush(QPalette.Window, brush)
		self.setPalette(palette)
		self._scrollArea.setWidgetResizable(False)
		#self._buttonBox.hide()
		#self._dialogButton.hide()
		#self._closeButton.hide()

	def build(self, *x):
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)

		self.textEdit = QtGui.QPlainTextEdit(self)
		self.debugText = QtGui.QLabel(self)
		self.debugText.setStyleSheet('color:grey; font: 9pt "courier"')
		self.debugText.hide()
		#icon = qtaw.icon('fa.commenting',
		#                 options=[{
		#                     'color': 'red',
		#                     'opacity': 0.7
		#                 }])
		#self.expandButton = qtw.PushButton(self, flat=True, icon=icon)


		self.mainLayout.addWidget(self.textEdit)
		self.mainLayout.addWidget(self.debugText)
		#self.mainLayout.addWidget(self.expandButton)
		self.mainLayout.setContentsMargins(5,5,5,5)

		self.textEdit.setObjectName('CommentPopup/textEdit')
		self.debugText.setObjectName('CommentPopup/debugText')
		#self.expandButton.setObjectName('CommentPopup/expandButton')
		#self.setExpanded(False)

	def setContext(self, context):
		self.context = context
		self.textEdit.setPlainText(context['text'])

	def close(self):
		print('PopupBooger.close')
		super(PopupBooger, self).close()
		#@self.hide()

	def closeEvent(self, e):
		print('PopupBooger.closeEvent')
		super(PopupBooger, self).closeEvent(e)

	def hide(self, save=True):
		print('PopupBooger.hide')
		if save:
			self.save()
		super(PopupBooger, self).hide()

	def save(self):
		text = self.textEdit.toPlainText()
		existingComment = self.context['text'] or ''

		if text != existingComment:
			ctx = self.context
			#print("%s %s" % (ctx['day'], ctx['rows'][0]['code']))
			#print('text: %s' % text)
			#print('comment: %s' % existingComment)
			app = qshot.get_app(self)
			app.message_from_child(config.constants.COMMENT_CHANGED,
								   {'context': self.context,
									'text': text})




##	def setText(self, text):
##		self.textEdit.setPlainText(text)
##		self.setExpanded(text not in (None, ''))

##	def setDebugText(self, text):
##		return
##		self.debugText.setText(text)
##
##	def setCommentText(self, text):
##		self.textEdit.setPlainText(text)

	##def setExpanded(self, state):
	##	self.expandButton.setVisible(not state)
	##	self.textEdit.setVisible(state)
	##	if 'dev' in __file__:
	##		self.debugText.setVisible(state)
	##	#if state:
	##	#    self.setPopupMode()
	##	#else:
	##	#    self.setToolTipMode()
