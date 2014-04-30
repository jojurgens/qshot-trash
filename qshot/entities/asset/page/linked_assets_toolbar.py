import qshot
import qshot.gui.toolbar3 as tb3
import qshot.qgrid.gridCombo as gridCombo
from qshot.gui.main import GlobalSignals

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth
from qshot.qt.widgets import busySpinner
from qshot.lib.qpath import Path
#from qshot.gui.toolbar import *
import qshot.gui.toolbar3 as tb3
import qshot.gui.widgets as qwidgets
from qshot.gui.widgets import RotatedLabel
import qshot.config as CONFIG

class ToolBar(tb3.ToolBar):
	page_type = 'Asset'
	__debug = register_logger(_LOGNAME+'Page').debug


	def add_items(self):
		self.__debug('')
		super(ToolBar, self).add_items()

##		import qshot.qt.widgets.completer as cmpl
##		completer = cmpl.CompleterWidget(self.parent())
##		completer
		self.addWidget(QtGui.QLabel('BETA BEAST'))
		#self.addWidget(completer)

if __name__=='__main__':
	app = QtGui.QApplication([])
	feck = ToolBar(None)
	feck.show()
	app.exec_()