from __future__ import division
import os, sys
import shiboken2

import maya.OpenMayaUI as mui
import pymel.all as p

from qshot.qt import QtGui, Qt, QtCore, mayaWindow
import qshot.qt.qthelpers as qth
import qtray.launcher as launcher
from qshot.qsix import long


def parentedQtray(parent):
	if not hasattr(parent, 'launcher'):
		launch = parent.launcher = launcher.QLaunch(parent)#, moveStuffLala=False)
		launch.setAnchor(launch.Anchor.TopCenter)
		launch.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
		launch.setStyleSheet("background-color:rgb(55,55,55)")
		launch.gui.widget.setStyleSheet("background-color:rgb(35,35,35)")
	else:
		launch = parent.launcher
	if launch.isVisible():
		launch.hide()
		return

	launch.show()
	top = mayaWindow()
	pos = parent.pos()
	pos = top.mapToGlobal(pos)
	pos = QtCore.QPoint((pos.x()-launch.width()//2) + 50, pos.y()+46)#+383
	parent.launcher.move(pos)
	parent.parent().config_global.save()

def makeButton(qtray=False):
	qButton = QtGui.QPushButton(mayaWindow())
	qButton.setText('%s ' % os.getenv('PROJECTNAME', 'NO PROJECT'))
	import qshot.icons2 as qicons
	qButton.setIcon(qicons.qvistenGreen.QIcon)

	if qtray:
		qButton.clicked.connect(lambda *x: parentedQtray(qButton))
	else:
		menu = QtGui.QMenu(qButton)
		qth.makeAction(menu, 'Show Snapshot History', icon=qicons.actions.save_grey)
		qth.makeAction(menu, 'Open Scene Folder', icon=qicons.icons.folder_open_16)
		qth.makeAction(menu, 'Complain to IT', icon=qicons.actions.kill)
		qButton.setMenu(menu)
	return qButton

def injectButton(qtray=False):
	BUTT = makeButton(qtray)

	ptr = mui.MQtUtil.findControl(p.melGlobals['gStatusLine'])
	flowLayout1 = shiboken2.wrapInstance(long(ptr), QtGui.QWidget)
	label = QtGui.QLabel(' ')
	flowLayout1.layout().addWidget(label)
	flowLayout1.layout().addWidget(BUTT)
	statusLineLayout = mayaWindow().findChildren(QtGui.QWidget, "MainStatusLineLayout")[0] # characterControlsButton
	return BUTT

if __name__=='__main__':
	injectButton(True)