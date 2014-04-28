import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.gui.toolbar3
import qshot.gui.misc
import qshot.config as CONFIG
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class ToolBar(qshot.gui.toolbar3.ToolBar):
	__name__ = 'TicketToolbar'
	page_type = 'Ticket'
	sig_note_filters_changed = QtCore.pyqtSignal()

	#signal_mark_notes_as_read = QtCore.pyqtSignal()

	__debug  = register_logger(_LOGNAME+'.ToolBar').debug


	def add_items(self):
		self.__debug('')
		self.button_create = QtGui.QPushButton(self)
		self.button_create.setText('  Create Bug report  ')
		self.button_create.clicked.connect(self.report_bug)

		self.mainLayout.addWidget(self.button_create)

	def report_bug(self):
		import qshot.apps.bug_report.bug_report as bug_report
		reload(bug_report)
		window = self.config_global.mainwindow_instance
		#if not self.report_window:
		self.report_window = bug_report.MainWindow(window, window)
		self.report_window.show()
		self.report_window.signal_saved_report.connect(
		    lambda note_id: qshot.gui.misc.on_saved_bug_report(window, note_id))

##		STYLESHIT = """
##		QPushButton {
##			padding: 4px;
##			background: rgb(80,80,80);
##			color: #FFF;
##			border: 1px solid rgb(40,40,40);
##			border-radius: 4px;
##		 }
##		QPushButton::clicked {
##			background: #4479BA;
##			color: white;
##		}
##		QPushButton::hover {
##			background: orange;
##			color: black;
##		 }"""
##		self.button_mark_as_read = QtGui.QPushButton(self)
##		self.button_mark_as_read.setText('  Mark All as Read  ')
##
##		self.button_mark_as_read.clicked.connect(
##		    lambda *x: self.topLevelWidget().gui.mark_notes_as_read()
##		)
##
##		self.mainLayout.addWidget(self.button_mark_as_read)
