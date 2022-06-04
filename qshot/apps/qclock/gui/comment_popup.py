from  __future__ import division
import qshot
import qshot.qt.projexui.xpopupwidget as xpopup
from qshot.qt import QtGui, QtCore, Qt

def createPopup(parent):
    popup = PopupBooger(parent)
    popup.setAnchor(popup.Anchor.TopLeft)
    return popup

def showPopup(self, parent, option, index, editor):
    view = self.parent()
    indexAt = view.indexAt(QtGui.QCursor.pos())
    #indexAt = view.indexAt(view._drag['eventPos'])
    popup = view.editorPopup
    #popup.popup()
    rect = view.visualRect(index)
    localPos = QtCore.QPoint(rect.x() + rect.width() // 2,
                             rect.height() + 5)
    print('localPos', localPos)
    globalPos = view.mapToGlobal(localPos)
    print('globalPos', globalPos)
    popup.resize(200, 10)

    #pos = view.visualRect(index)
    #pos = self.visualRect(indexAt)
    #pos = editor.pos()
    #pos.setY(pos.y()+10)
    #print(pos)
    #popup.popup(offsetY=20)
    if 'dev' in __file__:
        popup.popup(None, offsetX=20, offsetY=10, activateWindow=False)
    #  popup.popup()
    #pos2 = editor.mapFromGlobal(pos)
    #popup.move(pos)
    #editor.setf
    editor.setFocus()
    return editor


from qshot.qt import QtGui
from qshot.qt.QtGui import QColor, QBrush, QPalette

class PopupBooger(xpopup.XPopupWidget):
    textChanged = QtCore.Signal(unicode)

    def __init__(self, *args, **kwargs):
        super(PopupBooger, self).__init__(*args, **kwargs)

        #app = qshot.get_app(self)
        #app._app_connect(self)
        #self.setStyleSheet('background-color:rgb(100,100,100)')
        #text = QtGui.QPlainTextEdit(self)
        #self.mainLayout.addWidget(text)
        palette = self.palette()
        grey = 60
        brush = QBrush(QColor(grey,grey,grey))
        palette.setBrush(QPalette.Base, brush)
        palette.setBrush(QPalette.Window, brush)
        self.setPalette(palette)
        #self.setMaximumHeight(100)

    def build(self, *x):
        self.mainLayout = QtGui.QVBoxLayout(self)
        self.setLayout(self.mainLayout)
        #@self.setStyleSheet('background-color:rgb(80,80,80)')
        #from qshot.entities.qclock.page.qclock_delegates import CommentTextEdit
        self.textEdit = QtGui.QPlainTextEdit(self)
        self.debugText = QtGui.QLabel(self)
        self.debugText.setStyleSheet('color:grey')
        #label = QtGui.QLabel('Comment:')
        # self.mainLayout.addWidget(label)
        self.mainLayout.addWidget(self.textEdit)
        self.mainLayout.addWidget(self.debugText)
        self.mainLayout.setContentsMargins(5,5,5,5)

    def setText(self, text):
        self.textEdit.setPlainText(text)

    def setDebugText(self, text):
        self.debugText.setText(text)

    #def contextChanged(self, context):
    #    self

    def closeEvent(self, e):
        print('closeEvent')
        super(PopupBooger, self).closeEvent(e)
    def close(self):
        print('close')
        super(PopupBooger, self).close()


##    def enterEvent(self, event):
##        super(CommentTextEdit).enterEvent()
##        self.repaint()
