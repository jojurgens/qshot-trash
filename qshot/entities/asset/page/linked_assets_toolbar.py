import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot.lib.qpath import Path
import qshot.gui.toolbar3 as tb3
#from qshot.gui.toolbar import *
import qshot.gui.toolbar3 as tb3
import qshot.gui.widgets as qwidgets
from qshot.qt.widgets.misc import RotatedLabel

from qshot import loggers

class ToolBar(tb3.ToolBar):
	page_type = 'Asset'
	_log = loggers.getLogger(__name__+'.Page')

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	feck = ToolBar(None)
	feck.show()
	qapp.exec_()