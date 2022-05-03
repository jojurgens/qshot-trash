# -*- coding: utf-8 -*-

from __future__ import print_function, absolute_import, division

import time


_total_time = time.time()

import qshot
from qshot import icons2 as qicons
from qshot.qt import QtGui, QtCore, set_windows_app_id
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.gpl.message as msg
import qshot.lib.debug

from .. import app as qclock_app
from .panels import TaskWorkFrame, WorkFrame
from .widgets import Header, SummaryWidget, ContextLabel

if False:
	# the following imports aren't actually used here, but we include them to
	# make it easy to locate code that is used by various widgets in this gui
	import qshot.entities.taskwork.page.taskwork_page
	import qshot.entities.taskwork.page.taskwork_toolbar
	import qshot.entities.taskwork.page.taskwork_create
	import qshot.entities.work.page.work_page
	import qshot.entities.work.page.work_toolbar
	import qshot.entities.work.page.work_toolbar_qclock
	import qshot.apps.fmsync.filemaker
	import qshot.apps.qclock.sync_hours
	import qshot.apps.qclock.sync_hours_maintenance
	import qshot.apps.qclock.update_fm_activities
	import qshot.apps.qclock.qshot_readers
	import qshot.apps.qclock.qore_readers

SHOW_OTHER_TASKS = True
SEPARATE_HEADER_CLASS = qshot.DEBUGMODE
HIDE_QSHOT_TASKS = False #'dev' in __file__ # testing something

from qshot import loggers
LOG = loggers.getLogger(__name__)

class QClockWindow2(QtGui.QMainWindow):
	dateChangedSignal = QtCore.Signal(object)
	userChangedSignal = QtCore.Signal(object)
	submitSignal = QtCore.Signal(dict)

	def __init__(self, parent, app):
		super(QClockWindow2, self).__init__(parent)
		set_windows_app_id('QClock')
		self.setWindowIcon(qicons.launcher.tripleclock.QIcon)

		isinstance(app, qclock_app.QClockApp)
		self.app = app.connect(self)

		self.centralWidget = qtw.Widget(self,
		                                styleSheet = "QToolTip {color: black}",
		                                contentsMargins = (0,0,0,0))
		self.setCentralWidget(self.centralWidget)

		self.mainLayout = qtw.VBoxLayout(contentsMargins = (0,0,0,0))
		self.centralWidget.setLayout(self.mainLayout)

		self.header = Header(self, self.app.user, self.app.date)
		self.header.dateChanged.connect(self.dateChangedSignal)
		self.header.userChanged.connect(self.userChangedSignal)
		self.header.submitClicked.connect(self.submit)
		#self.header.reloadClicked.connect(self.reload)
		#self.mainLayout.addLayout(self.header.ui.mainLayout)
		self.header.ui.widget.setFixedHeight(80)
		self.mainLayout.addWidget(self.header)

		self.setWindowTitle(u'QKuk Beta (Qshot %s)' % qshot.__version__)
		self.setWindowIcon(qicons.stupid.clown.QIcon)

		self.innerLayout = QtGui.QVBoxLayout()
		w = 15
		self.innerLayout.setContentsMargins(w,w,w,w)
		self.mainLayout.addLayout(self.innerLayout)

		self.taskFrame = self._setupQshotFrame(TaskWorkFrame)
		self.workFrame = self._setupQshotFrame(WorkFrame)
		self.workFrame.showPopupMessageSignal.connect(self.showPopupMessage)
		if HIDE_QSHOT_TASKS:
			self.taskFrame.hide()
		else:
			self.workFrame.setMaximumHeight(200)

		self.summaryWidget = SummaryWidget(self)
		self.innerLayout.addWidget(self.summaryWidget)

		self.contextLabel = ContextLabel(self, self.app)
		self.innerLayout.addWidget(self.contextLabel)

		self.statusBar = QtGui.QStatusBar(self)
		self.setStatusBar(self.statusBar)

		##from qshot.qt.qthelpers import addWidgetToolTips
		##addWidgetToolTips(self)

	def _setupQshotFrame(self, cls):
		widget = cls(self, self.app, self.app.user, self.app.date)
		self.innerLayout.addWidget(widget)
		self.header.userChanged.connect(
	        lambda usr: widget._userChanged(usr))

		#widget.gridSelectionChangedSignal.connect(self.refreshSummary)
		return widget

	def contextChanged(self, context):
		self.context = context
		self.summaryWidget.refresh(tasks = context.tasks,
								   tasksSelected = None, #self.taskFrame.page.selectedEntities(),
								   activities = context.activities,
								   activitiesSelected = None, #self.workFrame.page.selectedEntities(),
		                           date = context.date)

	def _fuckFail(self):
		raise ArithmeticError('Hey ho')

	def showPopupMessage(self, text, timeout=1500):
		if self._popup:
			self._popup.hide()
			self._popup.deleteLater()
		self._popup = msg.PopupMessageWidget(self)
		self._popup.showMessage(text, timeout=1500)
		self._popup.updatePosition(QtCore.QPoint((self.width()//2), 20))

	def submit(self):
		LOG.debug('Submit Qshot tasks to Qore')
		#self.showPopupMessage('Synced hours')

		parent = self

		all_work = list(self.context.tasks) + self.context.activities
		total = sum([float(t['hours'] or 0) for t in all_work])

		if total >= 9:
			reply = QtGui.QMessageBox.question(parent,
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
		#QtGui.QMessageBox.information(self, 'Happy FuckMonkey', message)
		self.showPopupMessage('Synced hours')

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


def submit_to_core(parent, user_id, date, taskwork_rows, callback, message=''):
	LOG.debug('submit_to_core user_id={user_id}, date={date} - {count} rows'
	          .format(count=len(taskwork_rows), **locals()))
	from qshot.qt.widgets.dialogs import TextDialog
	from qshot.apps.qclock import sync_hours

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
		if 'dev' in __file__:
			reload(sync_hours)
		syncer = sync_hours.ShitShakerSync(user_id, date)
	except Exception as err:
		if err.message=='Duplicate rows error':
			msg = ("Failed to sync hours. This might be because you have duplicate"
				   " rows for the same activity in Qore. Please go to the"
				   " Qore web page and delete any extra rows there.")
			QtGui.QMessageBox.critical(parent, 'Sync Error', msg)
			return
		else:
			from qshot.lib.qdebug.widgets import showTracebackDialog
			showTracebackDialog(parent, err, True)

	if not syncer.qs_hours:
		QtGui.QMessageBox.information(parent, 'Nada', 'Nothing to do here')
		return

	text = syncer.report()
	print(text)

	def dialog_callback(*x):
		try:
			syncer.sync()
			callback()
		except Exception as err:
			showTracebackDialog2(parent, err, True)

	reply = TextDialog(parent, 'Sync to Qore',
					   headerText=message or ('Do you want to submit the following changes?'),
					   text='<pre>%s</pre>' % unicode(syncer.report()),
					   html=True,
					   acceptedCallback=dialog_callback)
	reply.resize(666, 330)
	reply.exec_()


