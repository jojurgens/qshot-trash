# -*- coding: utf-8 -*-
# pyright: reportGeneralTypeIssues=false

import datetime as dt
import qshot.config
import qshot
from qshot import icons2 as qicons

import _qshot_bootstrap
from qshot import Path
from qshot.qt import QtGui as qtg, QtCore as qtc, QtWidgets as qtw, Qt # type: ignore # just an experiment
from qshot.qt import qthelpers as qth
from qshot.qt import qtwidgets2 as qwd
from qshot.qt.window import FunkyDialog
from qshot.gui.widgets import loginWidget

from . import header_ui
if qshot.TYPE_CHECKING:
	from .. import app

class DebugMenu(qtw.QMenu):
	_api_prod = 'https://api.qvisten.no/qapi/v1'
	_api_dev  = 'https://api.qvisten.no/qapi-dev/v1'
	_api_live = 'https://api.qvisten.no/qapi-livedev/v1'
	_api_local= 'http://localhost/qapi/v1'

	def __init__(self, parent):
		super(DebugMenu, self).__init__(parent)
		usingRest = not qshot.REST
		actions = [
		    qth.makeAction(self, 'Database Connection',
						   self.useDb,
						   checkable=True,
						   checked=not qshot.REST,
						   enabled=not qshot.REST),
		    qth.makeAction(self, 'Api Prod',
						   lambda *x: self.useapi(self._api_prod),
						   checkable=True,
						   checked=qshot.REST and qshot.REST_URL in (self._api_prod, '')),
		    qth.makeAction(self, 'Api Dev',
						   lambda *x: self.useapi(self._api_dev),
						   checkable=True,
						   checked=qshot.REST and qshot.REST_URL==self._api_dev),
		    qth.makeAction(self, 'Api Live',
						   lambda *x: self.useapi(self._api_live),
						   checkable=True,
						   checked=qshot.REST and  qshot.REST_URL==self._api_live),
		    qth.makeAction(self, 'LocalHost',
						   lambda *x: self.useapi(self._api_local),
						   checkable=True,
						   checked=qshot.REST and qshot.REST_URL==self._api_local)
		]
		grp = qtw.QActionGroup(self)
		for ac in actions:
			grp.addAction(ac)

	def useDb(self, *x):
		import qshot
		qshot.REST = False
		qshot.REST_URL = ''
		qshot.REST_NO_SQLA = False
		from qshot.sql import session, base
		if not session.SESSION:
			session.setup_session()
			base.EntityBase._session = session.SESSION

	def useapi(self, url):
		qshot.REST = True
		qshot.REST_URL = url
		qshot.REST_NO_SQLA = True

class Header(qtw.QWidget):
	submitClicked = qtc.Signal()
	reloadClicked = qtc.Signal()
	dateChanged = qtc.Signal(object)
	userChanged = qtc.Signal(object)

	def __init__(self, parent, user, date):
		super(Header, self).__init__(parent)
		self.setFixedHeight(72)
		self.ui = self.ui = header_ui.Ui_Form()

		self.ui.setupUi(self)
		self.ui.label.setText(u'QClock 3')
		self.ui.logoButton.setIcon(qicons.launcher.clockmelt.QIcon)
		self.ui.reloadButton.setIcon(qicons.actions.reload.QIcon)
		self.ui.reloadButton.clicked.connect(self.reloadClicked)
		self.ui.logoButton.clicked.connect(self.logoButtonCLicked)

		# add DebugMenu as context menu om logoButton
		self.ui.logoButton.setContextMenuPolicy(Qt.CustomContextMenu)
		self.ui.logoButton.customContextMenuRequested.connect(self.showDebugMenu)
		self.debugMenu = DebugMenu(self)

		self.ui.logButton.setIcon(qicons.icons.log.QIcon)
		self.ui.logButton.setEnabled(_qshot_bootstrap._LOGFILE != '')
		self.ui.logButton.clicked.connect(
		    lambda *x: Path(_qshot_bootstrap._LOGFILE).selectfile()
		)

		import webbrowser
		self.ui.helpButton.setIcon(qicons.icons.kukmerke.QIcon)
		self.ui.helpButton.clicked.connect(
		    lambda *x: webbrowser.open_new_tab(
				'https://coda.io/d/Qvisten_diKOJDJdz3O/QClock-Time-Reporting_suWYt'
			))

		self.ui.userCombo._setupLoginButton()
		if qshot.USERNAME in qshot.config.SUPERUSERS:
			self.ui.userCombo._setupLoginButton(hohey=True)
			self.ui.userCombo.userSelectedSignal.connect(self.userChanged)
			self.ui.userCombo.userSelectedSignal.connect(self.userChanged)
		else:
			self.ui.userCombo._setupLoginButton()

	def propsChanged(self, props):
		#LOG.debug("propsChanged: '%s' (%s)" % (self.objectName(), self))
		self.props = props
		qth.setValue(self.ui.dateEdit, props['date'], blockSignals=True)

	def showEvent(self, e):
		self.ui.widget.setAutoFillBackground(True) # just Qt being silly
		super(Header, self).showEvent(e)

	def logoButtonCLicked(self, *x):
		from qshot.gui.misc import show_about_qshot
		show_about_qshot(self)

	def showDebugMenu(self, position):
		self.debugMenu.exec_(self.ui.logoButton.mapToGlobal(position))

class UserLabel(qtw.QPushButton):
	def __init__(self, parent):
		super(UserLabel, self).__init__(parent)
		app = qshot.get_app(parent) # type: app.QClock
		app.subscribe(self, ['user'])
		self.setIcon(qicons.shotgun.entity_user_grey.QIcon)
		self.setFlat(True)

	def propsChanged(self, props):
		#LOG.debug("propsChanged: '%s' (%s)" % (self.objectName(), self))
		self.setText(props['user']['name'])

class BatchSetValue(FunkyDialog):
	goForItBaby = qtc.Signal(str, float)

	def __init__(self, parent, app, rows, day):
		super(BatchSetValue, self).__init__(parent)
		with qwd.VBoxLayout(self) as lay:
			self.setLayout(lay)
			date = day.tw_date
			qwd.Label(self,
			          'Edit %s on %s tasks' % (date.strftime('%A, %B %d'), len(rows)))
			qwd.Label(self, '')
			self.rbSame = qwd.RadioButton(self, 'Set same value on all selected',
			                              checkable=True, checked=True)
			self.rbDivide = qwd.RadioButton(self, 'Divide value across all on all selected',
			                                checkable=True, checked=False)
			self.value = qwd.DoubleSpinBox(self, 0)
			self.value.setFocus()

			qwd.PushButton(self, 'Save', clicked=self.accept)

	def accept(self):
		self.goForItBaby.emit(
		    'same' if self.rbSame.isChecked() else 'divide',
		    self.value.value()
		)
		self.close()