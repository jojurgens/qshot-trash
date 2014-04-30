import os, sys
import socket
import datetime as dt
import pprint
import qshot
from qshot.qt import QtGui, QtCore

if 1:
	def send(self):
		import qshot.api.note as api_note

		#who = self.f_who.text()
		what = self.f_what.text()
		where = self.f_where.toPlainText()
		#when = self.f_when.toPlainText()

		if not what:
			QtGui.QMessageBox.critical(self,
		                              'Error',
		                              'Please fill the first field',
		                              QtGui.QMessageBox.Ok)
			self.f_what.setFocus()
			return

		if what==self.previous['what'] \
		   and where==self.previous['where'] :

			reply = QtGui.QMessageBox.question(self,
		                        'Your report has a bug',
			                    ('Me thinks you sent that report already. \n'
			                     'You sure you wanna send again?'),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)
			if reply==QtGui.QMessageBox.No:
				return

		self.previous = {'what':what,'where':where}


		text, data = [], []
		if where:
			text.append(where)
		#if when:
		#	text.append('\nWhen:\n'+when)

		env = qshot.get_environment()
		text.append('\n--------------------------------\n')
		text.append(env.split('\n')[0])
		text.append('%s - %s' % (socket.gethostname(), str(dt.datetime.now()).split('.')[0]))
		if self.qshot_instance:
			text.append(self.qshot_instance.config_global.error_log)

		data.append('\n--------------------------------\n')
		data.append('%s - %s' % (socket.gethostname(), str(dt.datetime.now()).split('.')[0]))
		if self.qshot_instance:
			data.append('Error Log: %s' % self.qshot_instance.config_global.error_log)
##		values = {
##		    #'to': 'jo',
##		    'sender': self.getValue(self.f_who),
##		    'subject': 'Bug: ' + self.getValue(self.f_who),
##		    'text': '\n'.join(text)
##		}
		note = api_note.create(
		    subject = 'qShot: ' + what,
		    content = '\n'.join(text),
		    data = '\n'.join(data),
		    author = qshot.LoggedInUser.name.capitalize(),
		    type = 'bug',
		    ticket = True
		)
		note.commit()
		show_info_popup(self, 'Submitted bug report')
		self.signal_saved_report.emit(note.id)

		print note.id

		data.append('\n--------------------------------\n')
		data.append(qshot.get_environment())
		data.append('\n--------------------------------\n')
		data.append('\t' + '\n\t'.join(sys.path))
		data.append('\n--------------------------------\n')
		data.append(pprint.pformat(os.environ.__dict__))


		mail = {
		    'recipient': 'jo@qvisten.no',
		    'author': qshot.LoggedInUser.name.capitalize(),
		    'subject': 'qShot: ' + what,
		    'text': '\n'.join(data),
		    'note_id': note.id
		}
		from qshot import Path
		tempfile = Path().tempfile(suffix='.qshot_bug_report').write(mail, pickle=True)
		import subprocess
		#import qlib.mail
		mail_py = Path(__file__).parent / 'mail.py'
		cmd = '"%s" "%s"'%(mail_py, tempfile)
		#print cmd
		#process = subprocess.Popen(['"%s\\qmail.py"'%qlib.mail.__path__[0], tempfile.str], shell=0)
		#process.communicate()
		bat = Path().tempfile(suffix='.bat').write(cmd)
		os.startfile(bat)
		#process = subprocess.Popen(bat, shell=1)
		print bat

	def show_info_popup(self, message, timeout=2000):
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		self.popup = PopupMessageWidget(self)
		self.popup.showMessage(message, timeout=timeout)

		left_pos = (self.sendButton.width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, self.sendButton.y()+self.sendButton.height()+10))

		QtGui.QApplication.processEvents()
		return self.popup


##		self.sendButton.setEnabled(False)
##		self.setCursor(QtCore.Qt.BusyCursor)
##		QtGui.QApplication.processEvents()
##		try:
##			qlib.mail.send_mail(**values)
##			QtGui.QMessageBox.information(self, 'Done',
##				        'Mail sent', QtGui.QMessageBox.Ok)
##		except Exception as err:
##			QtGui.QMessageBox.critical(self, 'Error',
##				        'Failed to send mail. Got error:\n'+str(err),
##				        QtGui.QMessageBox.Ok)
##
##		self.sendButton.setEnabled(True)
##		self.setCursor(QtCore.Qt.ArrowCursor)