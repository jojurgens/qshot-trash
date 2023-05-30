from qshot.qsix import range2

import os
import datetime as dt
import qshot
import qshot.lib.helpers as h
from qshot.qt import QtCore, QtGui, QtCore
import qshot.qt.style as qtstyle
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
from qshot import loggers2 as loggers
from qshot.gui import toolbar3
import qshot.entities.work.page.work_toolbar
import qshot.apps.qclock.config as qcl

LOG = qshot.loggers.getLogger(__name__)

class ToolBar(toolbar3.ToolBar):
	def _addToolBarItems(self):
		self.mainLayout.addWidget(
			QtGui.QLabel(
				"This is a read only view of Qore's data, for testing only at this point."
				"\nPlease make changes in entityBar then ask Jo to sync it"
			)
		)