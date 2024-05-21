# -*- coding: utf-8 -*-

from __future__ import print_function, absolute_import, division
from qshot.qsix import unicode, reload
import sys

if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	import qshot
	from qshot.apps.qclock import app
	app.window_factory()
	sys.exit(0)

import time
_total_time = time.time()

import qshot
from qshot import icons2 as qicons
from qshot.qt import QtGui, QtCore, set_windows_app_id, window
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.gpl.message as msg
from qshot.core.credentials import rest_credentials
from qshot.gui.widgets import loginWidget

from .. import app as qclock_app
from ..config import constants as const
from . import panels, widgets


from qshot import loggers
LOG = loggers.getLogger(__name__)

class QClockWindow(window.FunkyWindow):
	dateChangedSignal = QtCore.Signal(object)
	userChangedSignal = QtCore.Signal(object)
	submitSignal = QtCore.Signal(dict)
	somethingHappened = QtCore.Signal(str, object)

	def __init__(self, parent, app):
		super(QClockWindow, self).__init__(parent, windowId='qclock',
										   autoSaveSettings = True,
										   autoRestoreSettings = True)
		set_windows_app_id('QClock-beta')

		self.app = app._app_connect(self) # type: qclock_app.QClock
		self._popup = None
		self._activitiesDialog = None

		self._buildGui()
		if sys.platform!='darwin':
			self.setWindowIcon(qicons.launcher.clock.QIcon)
		py3 = ' - (Python 3)' if qshot._PY3 else ''

		if qshot.REST:
			url = rest_credentials().api_url
		elif qshot.database_config().test_db:
			url = ' TEST DATABASE '
		else:
			url = ''

		self.setWindowTitle(u'QClock %s %s %s'
							% (qshot.__version__, py3, url))

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

		self._hotkeys = HotKeys(self)
		self._hotkeys.setup()

	def _buildGui(self):
		with qtw.Widget(self, contentsMargins=(0,0,0,0)) as w:
			self.setCentralWidget(w)
			with qtw.VBoxLayout(contentsMargins=(0, 0, 0, 0)) as self.mainLayout:
				self.header = self._buildHeader()
				self.mainLayout.addWidget(self.header)
				self.newGui = self._setupQshotFrame(panels.ShinyNewGui,
													self.mainLayout)
				self.mainLayout.addWidget(self.newGui)

		loginWidget.unknownUserWarning(self)

	def _buildHeader(self):
		header = widgets.Header(self, self.app.user, self.app.date)
		header.userChanged.connect(self.userChangedSignal)
		header.reloadClicked.connect(
			lambda *x: self.app._set_qclock_context(why='reloadClicked', force=True))
		header.ui.widget.setFixedHeight(70)
		return header

	def _setupQshotFrame(self, cls, layout):
		widget = cls(self, self.app, self.app.user, self.app.date)
		layout.addWidget(widget)
		return widget # type: qshot.apps.qclock.gui.panels.ShinyNewGui

	def contextChanged(self, context):
		#qshot.RAISE_HELL('Yeah okay, this IS used') # yep!
		self.context = context

	def showPopupMessage(self, text, timeout=1500):
		#qshot.RAISE_HELL('Yeah okay, this IS used') # qclock CopyPrevious uses it at least
		if self._popup:
			self._popup.hide()
			self._popup.deleteLater()
		self._popup = msg.PopupMessageWidget(self)
		self._popup.showMessage(text, timeout=1500)
		self._popup.updatePosition(QtCore.QPoint((self.width()//2), 20))

	def showAddActivitiesDialog(self):
		if not self._activitiesDialog or 'dev' in __file__.lower():
			from . activity_panel import activity_panel
			self._activitiesDialog = activity_panel.make_dialog(
				self, self.app, dont_close=True
			)
			self._windowChildren.append(self._activitiesDialog)

			# Move dialog away from main QClock window, so that we can see it
			# behind the ActivityDialog. Makes it clearer to user that activities are added t main gui
			# when doing it in ActivityDialog
			x, y = self.pos().x() + 200, self.pos().y() + 200
			resolution = QtGui.QDesktopWidget().screenGeometry()
			if resolution.width() < (x + self._activitiesDialog.width()):
				x = resolution.width() - self._activitiesDialog.width() - 50
			if resolution.height() < y + self._activitiesDialog.height():
				y = resolution.height() - self._activitiesDialog.height() - 50
			self._activitiesDialog.move(x, y)

		self._activitiesDialog.show()

	def showCreateActivitiesDialog(self):
		if not self._activitiesDialog or 'dev' in __file__.lower():
			from . activity_panel import activity_panel
			self._activitiesDialog = activity_panel.make_dialog(
				self, self.app, dont_close=True
			)
			# Move dialog away from main QClock window, so that we can see it
			# behind the ActivityDialog. Makes it clearer to user that activities are added t main gui
			# when doing it in ActivityDialog
			x, y = self.pos().x() + 200, self.pos().y() + 200
			resolution = QtGui.QDesktopWidget().screenGeometry()
			if resolution.width() < (x + self._activitiesDialog.width()):
				x = resolution.width() - self._activitiesDialog.width() - 50
			if resolution.height() < y + self._activitiesDialog.height():
				y = resolution.height() - self._activitiesDialog.height() - 50
			self._activitiesDialog.move(x, y)

		self._activitiesDialog.show()

	def _command_delegator(self, what, args):
		#qshot.RAISE_HELL('Yeah okay, this IS used')
		#self.app.message_from_child(what, args)
		if hasattr(self.newGui, 'editorPopup'):
			pop = self.newGui.editorPopup
			day = args['entry']['qr_days'][args['day']]
			pop.setText(day.get('comment') or '')
			pop.setDebugText(u'{date}: {activity_label}'.format(**day))
			pop.popup()
			pop.resize(120, 75)
			# Popup sometimmes pops up in wrong place on first show,
			#so do this twice
			pop.popup()
			pop.textEdit.setFocus()

	def _formBuilt(self, tabLayout, tabWidget, **kwargs):
		if hasattr(tabWidget, 'widget'):
			tabPanelWidth = tabWidget.widget.width() - 50
			self.resize(self.width()+tabPanelWidth, self.height())


class HotKeys(object):
	# FixMe: this class accesses too much on window
	def __init__(self, window):
		self.window = window

	def setup(self):
		window = self.window
		self._hotkeyActions = [
			('Ctrl+Left',  lambda: self.setWeek('previous'),  'Go to previous week'),
			('Ctrl+Right', lambda: self.setWeek('next'),      'Go to next week'),
			('Ctrl++',     lambda: self.showActivityWindow(), 'Show Add Activities window'),
			('Ctrl+N',     lambda: self.showActivityWindow(), 'Show Add Activities window'),
			('F1',         lambda: self.showHelp(),           'This window here'),
		]
		if qshot.USERNAME in qshot.config.Permissions.switch_qclock_user:
			self._hotkeyActions.extend((
				('Ctrl+Up',    lambda: self.setUser('previous'),  'Go to previous user'),
				('Ctrl+Down',  lambda: self.setUser('next'),      'Go to next user'),
		))
		# hotkey actions
		for hotkey, callback, x in self._hotkeyActions:
			if hotkey != '-' and callback is not None:
				action = QtGui.QAction(window)
				action.setShortcut(hotkey)
				action.triggered.connect(callback)
				window.addAction(action)

	# These call app directly and generally do stuff that this class
	# shouldn't have any knowledge of. But I seriously don't have time to
	# do this correctly right now
	@property
	def app(self):
		return qshot.get_app(self.window)

	def setWeek(self, direction):
		app = self.app
		# hackety
		currentWeek = app.week
		if direction=='previous':
			app._set_qclock_context(why='prev week', week=currentWeek-1)
		else:
			app._set_qclock_context(why='next week', week=currentWeek+1)

	def setUser(self, direction):
		combo = self.window.header.ui.userCombo
		if direction=='previous':
			combo.setPreviousUser()
		else:
			combo.setNextUser()

	def showActivityWindow(self):
		self.app.message_from_child(const.SHOW_ADD_ACTIVITIES_DIALOG, {})

	def showCreateActivityWindow(self):
		self.app.message_from_child(const.SHOW_CREATE_ACTIVITIES_DIALOG, {})

	def showHelp(self, *x):
		LOG.debug('')
		text = '<b>HotKeys:</b><br><table>'
		for hotkey, x, tip in self._hotkeyActions:
			if hotkey=='-':
				text += '</table><hr color=grey><table>'
			else:
				text += '<tr><td width=100>%s</td><td>%s</td></tr>' % (hotkey, tip)
		text += '</table>'
		from qshot.qt.widgets.dialogs import TextDialog
		self.textWindow = TextDialog(self.window, 'Help', text, html=True)
		self.textWindow.resize(300, 300)
		self.textWindow.show()
