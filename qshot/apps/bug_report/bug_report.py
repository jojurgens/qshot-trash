import os, sys
import datetime as dt

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.qt import QtCore, QtGui, set_windows_app_id
#import qlib.mail
#from qshot import LoggedInUser
import qshot.qt.window
import qshot.icons2 as qicons
import qshot
#import qshot.api.note as api_note
import qshot.apps.bug_report.ui.bug_report_ui as bug_report_ui
import qshot.apps.bug_report.bug_report_scratch as bug_report_scratch

##if os.getenv('USERDOMAIN', os.getenv('DOMAIN', '')).lower() != 'qvisten':
##	import database_config
##	database_config.force_qvisten()


class MainWindow(qshot.qt.window.MainWindow, bug_report_ui.Ui_MainWindow):
	#windowIcon = "ui/icons/mail.png"
	_app_id = ('qScripts','MailWindow_%s' % qshot.__version__)
	signal_saved_report = QtCore.pyqtSignal(int)

	def __init__(self, parent, qshot_instance=None):
		assert parent is not None
		super(MainWindow, self).__init__(parent)
		set_windows_app_id('BugReport')
		self.DICT = self.__dict__
		self.qshot_instance = qshot_instance
		self.previous = {'what':'','where':'', 'when':''}
		self.send_mail_thread = None
		self.built = False
		self.popup = None
		self.popup2	= None
		self._gmailConnection = None
		self.setWindowIcon(qicons.icons.bug.getQIcon())
		self.raise_()
		self.connectToGmail()

	def connectToGmail(self):
		self._gmailConnectionThread = bug_report_scratch.ConnectToGmailThread(self)
		def onConnected(connection):
			self._gmailConnection = connection
		self._gmailConnectionThread.connected.connect(onConnected)
		self._gmailConnectionThread.start()


	def setupUi(self, parent):
		self.built = True
		bug_report_ui.Ui_MainWindow.setupUi(self, parent)
		self.sendButton.clicked.connect(self.send)

	def refresh(self, subject):
		self.subject = subject
		self.setValue(self.field_subject, subject)

	def send(self):
		reload(bug_report_scratch)
		bug_report_scratch.send(self)


	def closeEvent(self, event):
		self.settingsWrite()
		self._gmailConnection.close()



if __name__=='__main__':
	import sys
	args = sys.argv
	if len(args)>1:
		MainWindow.launch(None, dark=True, *args[1:])
	else:
		MainWindow.launch(dark=True)
