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
import qshot
#import qshot.api.note as api_note
import qshot.apps.bug_report.ui.bug_report_ui as bug_report_ui

USERS = [
    'jo',
    'steven', 'raymond', 'frode', 'even', 'martin',
    'dani.s', 'hilde.d', 'will.a', 'yaprak', 'morten',
    'fredrik', 'rune', 'georg',
    'carl'
]

if os.getenv('USERDOMAIN', os.getenv('DOMAIN', '')).lower() != 'qvisten':
	import database_config
	database_config.force_qvisten()


class MainWindow(qshot.qt.window.MainWindow, bug_report_ui.Ui_MainWindow):
	#windowIcon = "ui/icons/mail.png"
	_app_id = ('qScripts','MailWindow_%s' % qshot.__version__)
	signal_saved_report = QtCore.pyqtSignal(int)

	def __init__(self, parent=None, qshot_instance=None):
		super(MainWindow, self).__init__(parent)
		set_windows_app_id('BugReport')
		self.DICT = self.__dict__
		self.qshot_instance = qshot_instance
		self.previous = {'what':'','where':'', 'when':''}
		self.built = False
		self.raise_()

	def setupUi(self, parent):
		#if self.built:
		#	return
		self.built = True
		bug_report_ui.Ui_MainWindow.setupUi(self, parent)

		#self.setValue(self.f_who, LoggedInUser.name.capitalize())
##		self.field_to.addItem('')
##		self.field_from.addItem('')
##		for i, user in enumerate(USERS):
##			self.field_to.addItem(user)
##			self.field_from.addItem(user)
##
##		try:
##			sender = self.getSetting('from')
##			sender = QtCore.toString(sender)
##			if sender:
##				self.setValue(self.field_from, sender)
##		except:
##			pass

		self.sendButton.clicked.connect(self.send)
		#self.setWindowSize(300, 350)

	def refresh(self, subject):
		self.subject = subject
		self.setValue(self.field_subject, subject)

	def send(self):
		import qshot.apps.bug_report.bug_report_scratch as bug_report_scratch
		bug_report_scratch.send(self)


	def closeEvent(self, event):
		self.settingsWrite()

##	def settingsWrite(self): # move to qtlib_window
##		settings = super(MailWindow, self).settingsWrite()
##		settings.beginGroup("MainWindow")
##		settings.setValue("from", self.getValue(self.field_from))
##		settings.endGroup()



##class PickerMail(MailWindow):
##	_app_id = ('qScripts','MailWindow_picker_%s' % qshot.__version__)



if __name__=='__main__':
	import sys
	args = sys.argv
	if len(args)>1:
		MainWindow.launch(None, dark=True, *args[1:])
	else:
		MainWindow.launch(dark=True)
