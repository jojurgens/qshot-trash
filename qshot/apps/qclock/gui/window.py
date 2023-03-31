# -*- coding: utf-8 -*-
# pyright: reportGeneralTypeIssues=false

from __future__ import print_function, absolute_import, division
from qshot.qsix import unicode, reload

if __name__ == '__main__':
	# Python 3 absolute imports go to hell
	import qshot
	from qshot.apps.qclock import app
	app.window_factory()
	import sys
	sys.exit(0)

import time
_total_time = time.time()

import qshot
from qshot import icons2 as qicons
from qshot.qt import QtGui, QtCore, set_windows_app_id, window
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.gpl.message as msg
from qshot.lib import qdebug
from qshot.lib.qdebug.widgets import showTracebackDialog

from .. import app as qclock_app
from .. import config
from . import panels, widgets


from qshot import loggers
LOG = loggers.getLogger(__name__)

class QClockWindow2(window.FunkyWindow):
	dateChangedSignal = QtCore.Signal(object)
	userChangedSignal = QtCore.Signal(object)
	submitSignal = QtCore.Signal(dict)

	def __init__(self, parent, app):
		super(QClockWindow2, self).__init__(parent, windowId='qclock',
											autoSaveSettings = True,
											autoRestoreSettings = True)
		set_windows_app_id('QClock-beta')

		isinstance(app, qclock_app.QClock)
		self.app = app._app_connect(self)
		self._popup = None
		self._activitiesDialog = None

		if qshot._SHOW_OLD_QCLOCK_PAGE:
			self.buildOldGui()
		else:
			self.buildNewGui()

		self.setWindowIcon(qicons.launcher.clock.QIcon)
		py3 = ' (Python 3)' if qshot._PY3 else ''
		self.setWindowTitle(u'QClock %s-beta%s%s'
							% (app._version, app._minor_version, py3))

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

		self._hotkeys = HotKeys(self)
		self._hotkeys.setup()

	def buildOldGui(self):
		with qtw.Widget(self,
						styleSheet = "QToolTip {color: black}",
						contentsMargins = (0,0,0,0)) as self.centralWidget:
			self.setCentralWidget(self.centralWidget)

			with qtw.HBoxLayout(contentsMargins=(0,0,0,0)) as self.mainLayout:
				with qtw.Widget(self,
								contentsMargins = (0,0,0,0),
								maximumWidth=550):
					w = 15
					with qtw.VBoxLayout(contentsMargins=(0,0,0,0)) as self.oldGuiLayout:
						self.header = self._buildHeader()
						self.oldGuiLayout.addWidget(self.header)

						with qtw.VBoxLayout(contentsMargins = (w,w,w,w)):
							self.taskFrame = self._setupQshotFrame(panels.TaskWorkFrame,
																   self.oldGuiLayout)
							self.workFrame = self._setupQshotFrame(panels.WorkFrame,
																   self.oldGuiLayout)
							self.workFrame.showPopupMessageSignal.connect(self.showPopupMessage)
							self.workFrame.setMaximumHeight(200)

						self.summaryWidget = widgets.SummaryWidget(self)
						self.oldGuiLayout.addWidget(self.summaryWidget)

						self.contextLabel = widgets.ContextLabel(self, self.app)
						self.oldGuiLayout.addWidget(self.contextLabel)

				if qshot._SHOW_NEW_QCLOCK_PAGE:
					self.newGui = self._setupQshotFrame(panels.ShinyNewGui,
														self.mainLayout)

		if config.ADD_WIDGET_TOOLTIPS:
			from qshot.qt.qthelpers import addWidgetToolTips
			addWidgetToolTips(self)

	def buildNewGui(self):
		with qtw.Widget(self,
						styleSheet = "QToolTip {color: black}",
						contentsMargins = (0,0,0,0)) as w:
			self.setCentralWidget(w)
			with qtw.VBoxLayout(contentsMargins=(0,0,0,0)) as self.mainLayout:
				self.header = self._buildHeader()
				self.mainLayout.addWidget(self.header)
				self.newGui = self._setupQshotFrame(panels.ShinyNewGui,
													self.mainLayout)
				self.mainLayout.addWidget(self.newGui)

	def _buildHeader(self):
		header = widgets.Header(self, self.app.user, self.app.date)
		header.userChanged.connect(self.userChangedSignal)
		header.reloadClicked.connect(
			lambda *x: self.app.set_context(force=True))

		if qshot._SHOW_OLD_QCLOCK_PAGE:
			header.dateChanged.connect(self.dateChangedSignal)
			header.submitClicked.connect(self.submit)
			header.ui.widget.setFixedHeight(80)
		else:
			header.ui.widget.setFixedHeight(70)

		return header

	def _setupQshotFrame(self, cls, layout):
		widget = cls(self, self.app, self.app.user, self.app.date)
		layout.addWidget(widget)
		return widget

	def contextChanged(self, context):
		self.context = context
		if not config.SUBSCRIBE:
			if hasattr(self, 'summaryWidget'): # old gui only
				self.summaryWidget.refresh(tasks = context.tasks,
										   tasksSelected = None, #self.taskFrame.page.selectedEntities(),
										   activities = context.activities,
										   activitiesSelected = None, #self.workFrame.page.selectedEntities(),
										   date = context.date)

	def showPopupMessage(self, text, timeout=1500):
		if self._popup:
			self._popup.hide()
			self._popup.deleteLater()
		self._popup = msg.PopupMessageWidget(self)
		self._popup.showMessage(text, timeout=1500)
		self._popup.updatePosition(QtCore.QPoint((self.width()//2), 20))

	def submit(self):
		LOG.debug('Submit Qshot tasks to Qore')
		all_work = list(self.context.tasks) + self.context.activities
		total = sum([float(t['hours'] or 0) for t in all_work])

		if total >= 9:
			reply = QtGui.QMessageBox.question(self,
		                                       'Working too hard?',
		                                       ("You have logged %.1f hours today."
		                                        "\nAre you sure this number is correct?" % total),
		                                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                       QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				return

		self.submitSignal.emit({
		    'success': self._submitSuccessCallback,
		    'warn': self._submitWarningCallback,
		    'error': self._submitErrorCallback
		})

	def _submitSuccessCallback(self, message=''):
		self.showPopupMessage('Synced hours')

		from qshot.qt.widgets.dialogs import TextDialog
		reply = TextDialog(self, 'Synced to Qore',
						   headerText = '',
						   text = '<pre>%s</pre>' % message,
						   html=True)
		reply.resize(666, 330)
		reply.exec_()

	def _submitWarningCallback(self, message):
		from qshot.qt.widgets.dialogs import TextDialog
		dlg = TextDialog(self, 'Sync to Qore',
		                 headerText = 'Syncing at least some of the tasks failed',
		                 text='<pre>%s</pre>' % message,
		                 html=True)
		dlg.resize(1000, 300)
		dlg.exec_()

	def _submitErrorCallback(self, exception):
		if exception.message=='Duplicate rows error':
			msg = ("Failed to sync hours. This might be because you have duplicate"
		           " rows for the same activity in Qore. Please go to the"
		           " Qore web page and delete any extra rows there.")
			QtGui.QMessageBox.critical(self, 'Sync Error', msg)
		else:
			from qshot.lib.qdebug.widgets import showTracebackDialog2
			showTracebackDialog2(self, exception, True)

	def showAddActivitiesDialog(self):
		if not self._activitiesDialog or 'dev' in __file__.lower():
			from . activity_panel import activity_panel
			self._activitiesDialog = activity_panel.make_dialog(self, self.app,
																dont_close=True)
			#self._activitiesDialog._restoreSelectionOnLoad()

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
		#self.app.message_from_child(what, args)
		pop = self.newGui.editorPopup
		day = args['entry']['days'][args['day']]
		pop.setText(day.get('comment') or '')
		pop.setDebugText(u'{date}: {activity_label}'.format(**day))
		pop.popup()
		pop.resize(120, 75)
		# Popup sometimmes pops up in wrong place on first show,
		#so do this twice
		pop.popup()
		pop.textEdit.setFocus()

	def _formBuilt(self, tabLayout, tabWidget, **kwargs):
		tabPanelWidth = tabWidget.widget.width() - 50
		self.resize(self.width()+tabPanelWidth, self.height())



def submit_to_core(parent, user_id, date, taskwork_rows, callback, message=''):
	LOG.debug('submit_to_core user_id={user_id}, date={date} - {count} rows'
	          .format(count=len(taskwork_rows), **locals()))
	from qshot.qt.widgets.dialogs import TextDialog
	from qshot.apps.qclock_old import sync_hours

	if not taskwork_rows:
		import qshot.reader2 as read2
		cond = {'conditions': {'conditions': [{'_hello': u'qcock/submit_to_core',
		                                       'conditions': [['user_id', 'is', user_id],
                                                ['date', 'is', date]],
                                 'operator': 'all'}]}}
		taskwork_rows = read2.GET_FUCKSHIT('TaskWork', None, cond)

	total = sum([(t['hours'] or 0) for t in taskwork_rows])

	if total >= 9:
		reply = QtGui.QMessageBox.question(parent,
										   'Working too hard?',
										   ("You have logged %.1f hours today."
											"\nAre you sure this number is correct?" % total),
										   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
										   QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.No:
			return
	try:
		syncer = sync_hours.ShitShakerSync(user_id, date)
	except Exception as err:
		if str(err)=='Duplicate rows error':
			msg = ("Failed to sync hours. This might be because you have duplicate"
				   " rows for the same activity in Qore. Please go to the"
				   " Qore web page and delete any extra rows there.")
			QtGui.QMessageBox.critical(parent, 'Sync Error', msg)
			return
		else:
			showTracebackDialog(parent, err, True)

	if not syncer.qs_hours:
		QtGui.QMessageBox.information(parent, 'Nada', 'Nothing to do here')
		return

	text = syncer.report()
	qdebug.stupid_unicode_printer(text)

	def dialog_callback(*x):
		try:
			syncer.sync()
			callback()
		except Exception as err:
			showTracebackDialog(parent, err, True)

	reply = TextDialog(parent, 'Sync to Qore',
					   headerText=message or ('Do you want to submit the following changes?'),
					   text='<pre>%s</pre>' % unicode(syncer.report()),
					   html=True,
					   acceptedCallback=dialog_callback)
	reply.resize(666, 330)
	reply.exec_()



from ..config import constants as const

class HotKeys(object):
	# FixMe: this class accesses too much on window
	def __init__(self, window):
		self.window = window

	def setup(self):
		window = self.window
		self._hotkeyActions = [
			('Ctrl+Left',  lambda: self.setWeek('previous'),  'Go to previous week'),
			('Ctrl+Right', lambda: self.setWeek('next'),      'Go to next week'),
			('Ctrl+Up',    lambda: self.setUser('previous'),  'Go to previous user'),
			('Ctrl+Down',  lambda: self.setUser('next'),      'Go to next user'),
			('Ctrl++',     lambda: self.showActivityWindow(), 'Show Add Activities window'),
			('Ctrl+N',     lambda: self.showActivityWindow(), 'Show Add Activities window'),
			('F1',         lambda: self.showHelp(),           'This window here'),
		]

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
			app.set_context(week=currentWeek-1)
		else:
			app.set_context(week=currentWeek+1)

	def setUser(self, direction):
		combo = self.window.header.ui.userCombo
		if direction=='previous':
			combo.setPreviousUser()
		else:
			combo.setNextUser()

	def showActivityWindow(self):
		self.app.message_from_child(const.SHOW_ADD_ACTIVITIES_DIALOG, {})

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
