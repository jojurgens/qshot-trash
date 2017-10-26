import os,sys,time, socket
print sys.executable

try:
	import qshot
except:
	from os.path import dirname
	sys.path.append(dirname(dirname(dirname(__file__))))
	import qshot

import qshot.qt
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
if qshot.QT_VERSION=='PySide':
    from PySide.QtNetwork import *
else:
    from PyQt4.QtNetwork import *

SERVER = socket.gethostname()
PORTS = (9998, 9999)
PORT = 9999
SIZEOF_UINT32 = 4
USERNAME = '%s-%i' % (qshot.USERNAME, time.time())
import socket
HOSTNAME = socket.gethostname()

class Client(QDialog):

    def __init__(self, parent, parentType='gui'):
        super(Client, self).__init__(parent)
        self.uuid = '%s-%i/%s@%s' % (parentType,id(self),USERNAME,HOSTNAME)
        self.setEnabled(False)

        # Ititialize socket
        self.socket = QTcpSocket()

        # Initialize data IO variables
        self.nextBlockSize = 0
        self.request = None

        # Create widgets/layout
        self.browser = QTextBrowser()
        self.lineedit = QLineEdit(self)
        self.lineedit.selectAll()
        self.connectButton = QPushButton("Connecting")
        self.connectButton.setEnabled(True)
        layout = QVBoxLayout()
        layout.addWidget(self.browser)
        layout.addWidget(self.lineedit)
        layout.addWidget(self.connectButton)
        self.setLayout(layout)
        self.lineedit.setFocus()

        self.commandButton = QPushButton('Commands')
        self.popupMenu = Menu(self)
        self.commandButton.setMenu(self.popupMenu)
        layout.addWidget(self.commandButton)

        # Signals and slots for line edit and connect button
        self.lineedit.returnPressed.connect(self.issueRequest)
        self.connectButton.clicked.connect(self.connectToServer)

        self.setWindowTitle("Client %s"%USERNAME)
        # Signals and slots for networking
        self.socket.readyRead.connect(self.readFromServer)
        self.socket.disconnected.connect(self.serverHasStopped)
        self.socket.connected.connect(self.onConnected)
        self.connect(self.socket,
                     SIGNAL("error(QAbstractSocket::SocketError)"),
                     self.serverHasError)


    # Update GUI
    def updateUi(self, text):
        self.browser.append(text)

    def showEvent(self, event):
        super(Client, self).showEvent(event)
        self.connectToServer()

    # Create connection to server
    def connectToServer(self):
        self.lineedit.setText('Connecting...')
        self.connectButton.show()
        self.socket.connectToHost(SERVER, PORT)
        import socket, os
        self.issueRequest('::hello %s' % self.uuid)
        self.lineedit.setText('')
        self.setEnabled(True)


    def issueRequest(self, text=''):
        text = text or self.lineedit.text()
        self.request = QByteArray()
        stream = QDataStream(self.request, QIODevice.WriteOnly)
        stream.setVersion(QDataStream.Qt_4_2)
        stream.writeUInt32(0)
        stream.writeQString(text)
        stream.device().seek(0)
        stream.writeUInt32(self.request.size() - SIZEOF_UINT32)
        self.socket.write(self.request)
        self.nextBlockSize = 0
        self.request = None
        self.lineedit.setText("")

    def readFromServer(self):
        stream = QDataStream(self.socket)
        stream.setVersion(QDataStream.Qt_4_2)

        while True:
            if self.nextBlockSize == 0:
                if self.socket.bytesAvailable() < SIZEOF_UINT32:
                    break
                self.nextBlockSize = stream.readUInt32()
            if self.socket.bytesAvailable() < self.nextBlockSize:
                break
            textFromServer = stream.readQString()
            print 'read'
            self.updateUi(textFromServer)
            self.nextBlockSize = 0

    def onConnected(self):
        print 'CONNECTED BITCH'
        self.connectButton.hide()


    def serverHasStopped(self):
        self.socket.close()
        self.connectToServer()
        self.connectButton.setEnabled(True)

    def serverHasError(self):
        self.updateUi("Error: {0}".format(
                self.socket.errorString()))
        self.socket.close()
        self.connectToServer()
        self.connectButton.setEnabled(True)

    def destroy(self, *x):
        print 'DESTROY', x
        super(Client, self).destroy(*x)

    def closeEvent(self, event):
        print 'closeEvent'
        self.socket.close()
        self.hide()
        self.issueRequest('close %s' % self.uuid)
        self.deleteLater()
        #super(Client, self).closeEvent(event)


class Menu(QMenu):
    def __init__(self, parent):
        super(Menu, self).__init__(parent)
        import qshot.qt.qthelpers as qth
        qth.makeAction(self, 'Show connections',
                       lambda: self.parent().issueRequest('::connections'))

MAYA_WEAKREF = None
MAYA_GUI = None
def mayaLoad(new=False):
    global MAYA_GUI
    import weakref
    from qshot.qt.launch import getMayaWindow
    mayaWindow = getMayaWindow()
    if new or not MAYA_WEAKREF:
        gui = Client(mayaWindow, parentType='maya')
        #MAYA_WEAKREF = weakref.proxy(gui)
        MAYA_GUI = gui
    gui.show()
    return gui


if __name__=='__main__':
    qapp = QApplication(sys.argv)
    form = Client(None)
    form.show()
    qapp.exec_()