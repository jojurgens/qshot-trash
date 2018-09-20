#!/usr/bin/env python

#############################################################################
##
## Copyright (C) 2010 Hans-Peter Jansen <hpj@urpla.net>.
## Copyright (C) 2010 Nokia Corporation and/or its subsidiary(-ies).
## All rights reserved.
##
## This file is part of the examples of PyQt.
##
## $QT_BEGIN_LICENSE:BSD$
## You may use this file under the terms of the BSD license as follows:
##
## "Redistribution and use in source and binary forms, with or without
## modification, are permitted provided that the following conditions are
## met:
##   * Redistributions of source code must retain the above copyright
##     notice, this list of conditions and the following disclaimer.
##   * Redistributions in binary form must reproduce the above copyright
##     notice, this list of conditions and the following disclaimer in
##     the documentation and/or other materials provided with the
##     distribution.
##   * Neither the name of Nokia Corporation and its Subsidiary(-ies) nor
##     the names of its contributors may be used to endorse or promote
##     products derived from this software without specific prior written
##     permission.
##
## THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
## "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
## LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
## A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
## OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
## SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
## LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
## DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
## THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
## (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
## OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE."
## $QT_END_LICENSE$
##
###########################################################################

import qshot
from qshot.qt import QtCore, QtGui, QtWebKit
if qshot.QT_VERSION=='PyQt4':
    from PyQt4 import QtNetwork
elif qshot.QT_VERSION=='PyQt5':
    from PyQt5 import QtNetwork
elif qshot.QT_VERSION=='PySide':
    from PySide import QtNetwork
elif qshot.QT_VERSION=='PySide2':
    from PySide2 import QtNetwork

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))

try:
    import jquery_rc3
except ImportError:
    try:
        import jquery_rc2
    except:
        pass
import qshot.qt.spyder.icon_manager as ima

if qshot.DEV:
    URL = 'file:///C:/qvisten_pipeline/qshot-dev/docs/index.html'
else:
    URL = 'file:///S:/pipeline/qscripts/deploy/qshot_docs_api/index.html'

class QtBrowser(QtGui.QWidget):
    def __init__(self, parent, url):
        LOG.info('')
        super(QtBrowser, self).__init__(parent)

        self.progress = 0

        fd = QtCore.QFile(":/jquery.min.js")

        if fd.open(QtCore.QIODevice.ReadOnly | QtCore.QFile.Text):
            self.jQuery = QtCore.QTextStream(fd).readAll()
            fd.close()
        else:
            self.jQuery = ''

        QtNetwork.QNetworkProxyFactory.setUseSystemConfiguration(True)

        self.view = QtWebKit.QWebView(self)
        self.view.load(url)
        self.view.loadFinished.connect(self.adjustLocation)
        self.view.titleChanged.connect(self.adjustTitle)
        self.view.loadProgress.connect(self.setProgress)
        self.view.loadFinished.connect(self.finishLoading)

        self.locationEdit = QtGui.QLineEdit(self)
        self.locationEdit.setSizePolicy(QtGui.QSizePolicy.Expanding,
                self.locationEdit.sizePolicy().verticalPolicy())
        self.locationEdit.returnPressed.connect(self.changeLocation)

        toolBar = self.addToolBar()
        actions = [['arrow-circle-left', QtWebKit.QWebPage.Back],
                   ['arrow-circle-right', QtWebKit.QWebPage.Forward],
                   ['sync', QtWebKit.QWebPage.Reload]]
        for icon, webAction in actions:
            ac = self.view.pageAction(webAction)
            try:
                ac.setIcon(ima.icon2('sync'))
            except Exception as err:
                LOG.error('Couldnt load icon %s' % icon)
            toolBar.addAction(ac)
        toolBar.addWidget(self.locationEdit)

        lay = QtGui.QVBoxLayout(self)
        lay.addWidget(self._toolBar)
        lay.addWidget(self.view)

    def adjustLocation(self):
        LOG.debug('')
        self.locationEdit.setText(self.view.url().toString())

    def changeLocation(self):
        LOG.debug(self.locationEdit.text())
        url = QtCore.QUrl.fromUserInput(self.locationEdit.text())
        self.view.load(url)
        self.view.setFocus()

    def adjustTitle(self):
        if 0 < self.progress < 100:
            self.setWindowTitle("%s (%s%%)" % (self.view.title(), self.progress))
        else:
            self.setWindowTitle(self.view.title())

    def setProgress(self, p):
        self.progress = p
        self.adjustTitle()

    def finishLoading(self):
        LOG.debug('')
        self.progress = 100
        self.adjustTitle()
        self.view.page().mainFrame().evaluateJavaScript(self.jQuery)

    def addToolBar(self):
        self._toolBar = QtGui.QToolBar(self)
        return self._toolBar


def main(parent, app, project, url=URL):
    #if not url:
    #    #url = 'file:///%s/docs/docs_api/index.html' % qshot.ROOT_PACKAGE.replace('\\','/')
    #
    browser = QtBrowser(parent, QtCore.QUrl(url))
    #widget = browser.centralWidget()
    #widget._WINDOW = browser
    #browser.app = app
    #browser.project = project
    browser.setStyleSheet('')
    return browser

if __name__=='__main__':
    app = QtGui.QApplication([])
    widget = QtBrowser(None, QtCore.QUrl('file:///C:/qvisten_pipeline/qshot-dev/docs/docs_api/index.html'))
    widget.show()
    app.exec_()