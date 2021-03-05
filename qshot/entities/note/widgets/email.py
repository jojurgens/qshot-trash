from __future__ import print_function
import weakref
import qshot
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt

SG_TAG_WIDGET = True

class EmailForm(QtGui.QWidget):
	sig2018_sendMail = QtCore.Signal(dict) # @093 Signals to App experiment
	sentMail = QtCore.Signal()

	def __init__(self, parent, noteApp2018):
		super(EmailForm, self).__init__(parent)
		self.noteApp2018 = qshot.connect_app2018(self, noteApp2018)
		self.noteApp2018.connect_signals_2018('send_note_mail', self.sig2018_sendMail)

		import qshot.entities.note.ui.mailwidget_ui as ui
		#if not qshot.qt._AVOID_QT5_ERRORS:
		self.ui = ui.Ui_Form()
		self.ui.setupUi(self)
		self.ui.button_send_mail.clicked.connect(self.sendMail)
		self.ui.button_cancel_mail.clicked.connect(self.cancelMail)
		self.ui.spinnerWidget.hide()

		from spinner_overlay import Overlay
		self.overlay = Overlay(self)
		self.overlay.hide()

	def resizeEvent(self, event):
		self.overlay.resize(event.size())
		event.accept()

	def currentNoteId(self):
		return self.noteApp2018.context.current_note['id']

	def showMailWidget(self):
		self.show()
		self.setEnabled(True)

		from qshot.api._base import resolve_one
		note = resolve_one('Note', self.currentNoteId())
		recipients = {}
		for t in note.tasks:
			recipients.update(dict((usr.id,usr) for usr in t.users))
		recipients = sorted(recipients.values(), key=lambda x: x.shortname)
		names = [usr.shortname for usr in recipients if usr.email]

		# Add current user to list of recipients
		if qshot.LoggedInUser.user.shortname not in names:
			names.append(qshot.LoggedInUser.user.shortname)

		if SG_TAG_WIDGET:
			[self.ui.email_recipients.add_tag(x) for x in names]
		else:
			self.ui.email_recipients.setValue(names)

	def sendMail(self):
		"""
		Send a mail to given recipients containing the current note's contents,
		and (optionally) an extra `comment`.

		A similar method exists on the Note App, but this adds additional gui
		feedback, and uses QThread to avoid gui hangs - plus success and error
		callbacks."""
		try:
			recipients = self.ui.email_recipients.getValue(error_level='critical')
		except Exception as err:
			QtGui.QMessageBox.warning(self, 'Error', err.message,
			                          QtGui.QMessageBox.Ok)
			return

		if not recipients: # merge to notes
			QtGui.QMessageBox.critical(self, 'Error', 'Please add recipients',
				                       QtGui.QMessageBox.Ok)
			return

		self.setSendingMailState(True)
		##recipients = [{'email':'jo@qvisten.no'},
		##              {'email':'jojurgens@gmail.com'}]

		args = {
		    #'note_id': self.currentNoteId(),
		    'recipients': recipients,
		    'comment': self.ui.email_comment.text(),
		    'qt_widget': self,
		    'callback': lambda: self.setSendingMailState(False),
		    'error_callback': self._onMailSendError
		}
		import qshot.api.mail as mail
		##thread = mail.send_note_mail(**args)
		##self.noteApp2018._threads.append(weakref.proxy(thread))

		# @093 Signals to App experiment
		self.sig2018_sendMail.emit(args)
	def cancelMail(self):
		self.setSendingMailState(False)

	def setSendingMailState(self, state):
##		self._restoreTimer = \
##		    QtCore.QTimer.singleShot(10000, lambda: self.setSendingMailState(False))
####		for widget in ('label_email_to', 'email_recipients', 'email_comment',
####				       'button_send_mail'):
####			getattr(self.ui, widget).setDisabled(state)

		if state:
			self.overlay.show()
			#self.ui.spinnerWidget.show()
			#self.ui.spinnerWidget.startAnimation()
		else:
			self.hide()
			self.overlay.hide()
			if hasattr(self.overlay, 'timer'):
				self.overlay.killTimer(self.overlay.timer)
			self.ui.email_comment.setText('')
			self.ui.email_recipients.clear()
			#self.ui.spinnerWidget.hide()
			#self.ui.spinnerWidget.stopAnimation()

	def _onMailSendError(self, error): # merge to notes
		self.setSendingMailState(False)
		QtGui.QMessageBox.critical(self, 'Error', repr(error),
		                           QtGui.QMessageBox.Ok)

		print(repr(error))
		qshot.report_exception()

	def clear(self):
		#if not qshot.qt._AVOID_QT5_ERRORS:
		recipients = self.ui.email_recipients.clear()
		self.ui.email_comment.setText('')