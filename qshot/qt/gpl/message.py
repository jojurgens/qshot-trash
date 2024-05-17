#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
https://github.com/D3f0/pyqt4-widget-overlay/blob/master/overlay.py

Prymatex code is distributed under the terms of GPL V.2 licence, please
refer to GPL.txt.

"""
from __future__ import division

from qshot.qt import QtCore, QtGui, _QT5

class PopupMessageWidget(QtGui.QLabel):

    STYLESHEET = '''
    QLabel, QLabel link {
        color: rgb(0, 0, 0);
        background-color: rgb(248, 240, 200);
        border: 1px solid;
        border-color: rgb(173, 114, 47);
        border-radius: 5px;
        padding: 2px;
    }
    '''
    linkClicked  = QtCore.pyqtSignal(str)

    paddingLeft = 10
    paddingBottom = 10

    def __init__(self, parent, animationIn = False, offsetY=0, underMouse=False):
        '''
        This label is managed from PMXMessageOverlay mixin, should not be
        used outside this module
        '''
        QtGui.QLabel.__init__(self, parent)
        self.offsetY = offsetY
        self.showUnderMouse = underMouse

        self.setStyleSheet(self.STYLESHEET)
        self.linkActivated.connect(self.linkHandler)

        self.goe = QtGui.QGraphicsOpacityEffect(self)
        self.goe.setOpacity(1)
        self.setGraphicsEffect(self.goe)

        self.timeoutTimer = QtCore.QTimer(self)
        self.timeoutTimer.setSingleShot(True)

        if animationIn:
            if _QT5:
                self.animationIn = QtCore.QPropertyAnimation(self.goe)
            else:
                self.animationIn = QtCore.QPropertyAnimation(self.goe, "opacity")
            self.animationIn.setDuration(100)
            self.animationIn.setStartValue(0)
            self.animationIn.setEndValue(1.0)
            self.animationIn.finished.connect(self.timeoutTimer.start)
        else:
            self.animationIn = None

        if _QT5:
            self.animationOut = QtCore.QPropertyAnimation(
                self,
                propertyName=b"opacity",
                targetObject=self.goe,
                duration=500,
                startValue=0.0,
                endValue=1.0,
            )
        else:
            self.animationOut = QtCore.QPropertyAnimation(self.goe, "opacity")

        self.animationOut.setDuration(300)
        self.animationOut.setStartValue(1.0)
        self.animationOut.setEndValue(0)
        self.animationOut.finished.connect(self.hide)
        self.timeoutTimer.timeout.connect(self.animationOut.start)
        self.hide()

    def showMessage(self, message, timeout = 2000, icon = None,
                    point = None, linkMap = {} ):
        '''
        @param message: Text message, can be HTML
        @param timeout: Timeout before message fades
        @param icon: A QIcon instance to show
        @param point: An QPoint with message position
        @param linkMap:
        '''
        self.setTextFormat(QtCore.Qt.RichText)
        self.setText(message)
        self.adjustSize()
        self.updatePosition(point)
        self.linkMap = linkMap
        if timeout:
            self.timeoutTimer.setInterval(timeout)
            self.timeoutTimer.start()
        else:
            self.timeoutTimer.setInterval(9999999)
        self.show()

        if self.animationIn:
            self.animationIn.start()

    def linkHandler(self, link):
        if link == 'X':
            self.hide()
        else:
            self.linkClicked.emit(link)

    def updatePosition(
            self, point=None, underMouse=False, aboveMouse=False,
            centered=False, centeredTop=False, centeredBotton=False
        ):
        if not isinstance(underMouse, bool):
            raise TypeError('bool')
        if underMouse or aboveMouse:
            point = self.parent().mapFromGlobal(QtGui.QCursor.pos())
            if not self.parent().rect().contains(point):
                # Don't show outside parent widget's boundaries
                self.updatePosition()
                return
            if aboveMouse:
                x,y = point.x() - self.width() // 2, point.y() - 25
            else:
                x,y = point.x() + 20, point.y() + 10

        elif point:
            x, y = point.x(), point.y()+self.offsetY
        else:
            rect = self.parent().geometry()
            if any([centered, centeredTop, centeredBotton]):
                x = rect.width() // 2 - self.width() // 2
                if centeredTop:
                    y = 6
                elif centeredBotton:
                    y = rect.height() - 6 - self.height()
                else:
                    y = rect.height() // 2 - self.height() // 2
            else:
                x = rect.width() - self.width() - self.paddingLeft
                y = rect.height() - self.height() - self.paddingBottom + self.offsetY

        self.setGeometry(x, y, self.width(), self.height())

    def enterEvent(self, event):
        if self.timeoutTimer.isActive():
            self.timeoutTimer.stop()

    def leaveEvent(self, event):
        self.timeoutTimer.start()



def hidePopup(self, widget=None):
    if widget is None:
        widget = getattr(self, '_popupWidget', None)
    if widget:
        from qshot.qt import isdeleted
        if not isdeleted(self._popupWidget):
            self._popupWidget.hide()
            self._popupWidget.deleteLater()
            self._popupWidget = None

def showPopup(
        self, message='', timeout=4000, parent=None,
        underMouse=False, aboveMouse=False, point=None,
        centered=False, centeredTop=False, centeredBottom=False,
        closable=False, undoable=False, undo_callback=None
    ):
    hidePopup(self)

    if not message:
        # Nothing more to do here
        return

    if timeout < 100:
        import warnings
        warnings.warn('popup timeout is in microseconds')

    if closable:
        message += ' <img src=":/icons/transparent.png"> '
        if undoable:
            message += '<a href="Undo">Undo</a> <img src=":/icons/transparent.png"> '
        if closable:
            message += '<a href="X"><img src=":/icons/close.png"></a>'

    popup = PopupMessageWidget(self)
    popup.showMessage(message, timeout=timeout)
    if point:
        point = parent.mapFromGlobal(point)

    popup.updatePosition(
        point, underMouse, aboveMouse, centered, centeredTop, centeredBottom
    )

    self._popupWidget = popup

    if undoable and undo_callback:
        popup.linkActivated.connect(lambda *x: self.showPopupThing(''))
        popup.linkActivated.connect(undo_callback)
    return popup


if __name__=='__main__':
    import _init_qt
    _init_qt.startup()

    qapp = QtGui.QApplication([])

    viggo = QtGui.QWidget(None)
    viggo.resize(800,666)
    viggo.show()
    showPopup(
        viggo,
        '''<pre>hellow whirl</pre><a href="kdjkdkjdkj">LINK</a>''',
        timeout=10000,
        centeredTop=True,
        closable=True
    )
    #gui.updatePosition(QtCore.QPoint(10,10))
    qapp.exec_()
