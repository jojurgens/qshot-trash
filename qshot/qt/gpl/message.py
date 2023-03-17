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

    def updatePosition(self, point=None, underMouse=False, aboveMouse=False):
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
            x = rect.width() - self.width() - self.paddingLeft
            y = rect.height() - self.height() - self.paddingBottom + self.offsetY

        self.setGeometry(x, y, self.width(), self.height())

    def enterEvent(self, event):
        if self.timeoutTimer.isActive():
            self.timeoutTimer.stop()

    def leaveEvent(self, event):
        self.timeoutTimer.start()


##if __name__=='__main__':
##    qapp = QtGui.QApplication([])
##
##    viggo = QtGui.QWidget(None)
##    viggo.resize(800,666)
##    gui = PopupMessageWidget(viggo)
##    gui.showMessage('''<pre>print('hellow whirl')</pre><a href="kdjkdkjdkj">LINK</a>''', timeout=1)
##    gui.updatePosition(QtCore.QPoint(10,10))
##    viggo.show()
##    qapp.exec_()
