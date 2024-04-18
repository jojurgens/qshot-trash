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
from qshot.gui.misc import ApiVersionMenu
from qshot.apps.qclock.config import columnkeys as _
import qshot.config.debug2 as debug

if qshot._NAVIGATION_HELPER:
	# I always forget where this widget is...
	from qshot.entities.qclock.page.qclock_toolbar import ToolBar, WeekCombo, WeekSelector # type: ignore # noqa
from . import header_ui

if qshot.TYPE_CHECKING:
	from .. import app # noqa # type: ignore

class DebugMenu(ApiVersionMenu):
	#def _addActions(self, qclock):
	#	qth.makeAction(
	#		self, 'Try not to crash, please',
	#		self.disableFlexHours,
	#		#qicons.icons.bug,
	#		checkable = True
	#	)
	#	self.addSeparator()
	#	super(DebugMenu, self)._addActions(qclock)

	def disableFlexHours(self, state):
		app = qshot.get_app(self) # type: app.QClock
		app.message_from_child('disable_flex_hours_thread', {'state': state})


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
		self.debugMenu = DebugMenu(self, qclock=True)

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
		if qshot.USERNAME in qshot.config.Permissions.switch_qclock_user:
			self.ui.userCombo._setupLoginButton(hohey=True)
			self.ui.userCombo.userSelectedSignal.connect(self.userChanged)
			self.ui.userCombo.userSelectedSignal.connect(self.userChanged)
		else:
			self.ui.userCombo._setupLoginButton()

		if any([debug.DEBUGTIPS.qclock_context, debug.DEBUGTIPS.qclock_date]):
			qclock_app = qshot.get_app(self) # type: app.QClock
			qclock_app._app_connect(self)

	def propsChanged(self, props):
		#LOG.debug("propsChanged: '%s' (%s)" % (self.objectName(), self))
		self.props = props
		qth.setValue(self.ui.dateEdit, props['date'], blockSignals=True)

	def contextChanged(self, context):
		# type: (app.Context) -> None
		if debug.DEBUGTIPS.qclock_context:
			import pprint
			data = context.simplified_data()
			self.ui.helpButton.setToolTip(pprint.pformat(data))
		if debug.DEBUGTIPS.qclock_date:
			self.ui.reloadButton.setText(
				context.date.strftime('%a, %b %d')
			)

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
