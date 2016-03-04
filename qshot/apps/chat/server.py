#!/usr/bin/env python3

import sys
print sys.executable
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
import qshot.qt
if qshot.qt.QT_VERSION=='PySide':
    from PySide.QtNetwork import *
else:
    from PyQt4.QtNetwork import * 

PORT = 9999
SIZEOF_UINT32 = 4

class ServerDlg(QDialog):

    def __init__(self, parent=None):
        super(ServerDlg, self).__init__(parent)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)
        self.setWindowTitle("Server")

        # Create widgets/layout
        self.textBrowser = QTextBrowser()

        layout = QVBoxLayout()
        layout.addWidget(self.textBrowser)
        self.setLayout(layout)
        self.setupServer()
        
    def setupServer(self):
        self.tcpServer = QTcpServer(self)
        self.tcpServer.listen(QHostAddress("0.0.0.0"), PORT)
        self.connect(self.tcpServer, SIGNAL("newConnection()"),
                    self.addConnection)
        self.connections = {}
        self.connectedHosts = {}

    def addConnection(self):
        clientConnection = self.tcpServer.nextPendingConnection()
        socketDescriptor = clientConnection.socketDescriptor()
        clientConnection.nextBlockSize = 0
        self.connections[socketDescriptor] = [None, clientConnection]
        
        #clientConnection.stateChanged.connect(onStateChanged)
        clientConnection.readyRead.connect(self.receiveMessage)
        clientConnection.disconnected.connect(
            lambda: self.removeConnection(socketDescriptor))
        clientConnection.error.connect(self.socketError)
##        self.connect(clientConnection, SIGNAL("readyRead()"),
##                self.receiveMessage)
##        self.connect(clientConnection, SIGNAL("disconnected()"),
##                self.removeConnection)
##        self.connect(clientConnection, SIGNAL("error()"),
##                self.socketError)
        self.textBrowser.append('Added connection %i' % len(self.connections))

    def receiveMessage(self):
        for uuid, s in self.connections.values():
            if s.bytesAvailable() > 0:
                stream = QDataStream(s)
                stream.setVersion(QDataStream.Qt_4_2)

                if s.nextBlockSize == 0:
                    if s.bytesAvailable() < SIZEOF_UINT32:
                        return
                    s.nextBlockSize = stream.readUInt32()
                if s.bytesAvailable() < s.nextBlockSize:
                    return

                textFromClient = stream.readQString()
                senderSocketId = s.socketDescriptor()
                #print 'got textFromClient', textFromClient
                if textFromClient.startswith('::'): 
                    self.handleCommand(textFromClient, senderSocketId, s)
                else:                                    
                    s.nextBlockSize = 0
                    self.sendMessage(textFromClient, senderSocketId)
                s.nextBlockSize = 0

    def handleCommand(self, textFromClient, senderSocketId, s):
        #if '>' in textFromClient:
        splat = [x.strip() for x in textFromClient[2:].split(' ') if x]
        command = splat[0]
        args = splat[1:] if len(splat)>1 else []

        if command == 'hello':
            uuid = args[0]
            self.connections[senderSocketId][0] = uuid
            message = ('Added socket %i: %s' % (senderSocketId, uuid))
            self.textBrowser.append(message)
            self.sendMessage(message, senderSocketId, senderSocketId)

        elif command == 'connections':
            text = ['# Result:']
            text.extend(['  %s: %s'%(x,y) 
                         for x,y in self.connectedHosts.items()])
            s.nextBlockSize = 0                        
            self.sendMessage('\n'.join(text), senderSocketId, senderSocketId)    

        else:
            self.textBrowser.append('%s: %s' % (s.socketDescriptor(), textFromClient[3:]))                    

    def sendMessage(self, text, senderSocketId, recipient=None):
        if senderSocketId in self.connections:
            uuid = self.connections[senderSocketId][0]
        else:
            uuid = '?'
        message = "%s: %s" % (uuid, text)
        for uuid, s in self.connections.values():
            if recipient and s.socketDescriptor()!=recipient:
                continue
            #if s.socketDescriptor() == senderSocketId:
            #    message = "%s@%s (you): %s" % (user, host, text)
            reply = QByteArray()
            stream = QDataStream(reply, QIODevice.WriteOnly)
            stream.setVersion(QDataStream.Qt_4_2)
            stream.writeUInt32(0)
            stream.writeQString(message)
            stream.device().seek(0)
            stream.writeUInt32(reply.size() - SIZEOF_UINT32)
            #print 'WRITE', s.write(reply)
            write = s.write(reply)
            self.textBrowser.append('write %s' % s.write(reply))

    def removeConnection(self, socketDescriptor):
        print 'removeConnection',socketDescriptor
        del(self.connections[socketDescriptor])
##        for uuid, sock in self.connectedHosts.items():
##            if sock == socketDescriptor:
##                del(self.connectedHosts[uuid])
        

    def socketError(self):
        pass

if __name__=='__main__':
    qapp = QApplication(sys.argv)
    form = ServerDlg()
    form.show()
    form.move(0, 0)
    qapp.exec_()