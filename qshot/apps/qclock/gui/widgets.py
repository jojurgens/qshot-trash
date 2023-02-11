# -*- coding: utf-8 -*-
# pyright: reportGeneralTypeIssues=false

import datetime as dt
import qshot
from qshot import icons2 as qicons
from qshot.apps.qclock_old.ui import header2_ui
from qshot.qt import QtGui, QtCore, Qt, qthelpers as qth
from .. import config
from qshot.qsix import unicode

class Header(QtGui.QWidget):
	submitClicked = QtCore.Signal()
	reloadClicked = QtCore.Signal()
	dateChanged = QtCore.Signal(object)
	userChanged = QtCore.Signal(object)

	def __init__(self, parent, user, date):
		super(Header, self).__init__(parent)
		self.setFixedHeight(72)
		self.ui = self.ui = header2_ui.Ui_Form()

		if hasattr(self.ui, 'dateEdit'):
			app = qshot.get_app(self) # type: qshot.apps.qclock.app.QClock
			if config.SUBSCRIBE:
				app.subscribe(self, 'date') # old gui only
			else:
				app._app_connect(self)

		self.ui.setupUi(self)
		if not qshot._PY3:
			self.ui.py3warning.hide()
		self.ui.logoButton.setIcon(qicons.launcher.clock.QIcon)
		self.ui.reloadButton.setIcon(qicons.actions.reload.QIcon)

		self.ui.userCombo.setup(user['login'])
		self.ui.userCombo.userSelectedSignal.connect(self.userChanged)
		self.ui.reloadButton.clicked.connect(self.reloadClicked)
		self.ui.logoButton.clicked.connect(lambda: logoButtonCLicked)

	if config.SUBSCRIBE:
		def propsChanged(self, props):
			print("propsChanged: '%s' (%s)" % (self.objectName(), self))
			self.props = props
			qth.setValue(self.ui.dateEdit, props['date'], blockSignals=True)

	def showEvent(self, e):
		self.ui.widget.setAutoFillBackground(True) # just Qt being silly
		super(Header, self).showEvent(e)