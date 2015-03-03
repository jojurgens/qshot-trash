#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys, time
import socket
import datetime as dt
import pprint
import qshot
from qshot.qt import QtGui, QtCore
from qshot import Path

if 1:
	def send(self):
		import qshot.api.note as api_note
		attachments = []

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
			text.append(where.replace('\n','<br>'))
		#if when:
		#	text.append('\nWhen:\n'+when)

		env = qshot.get_environment()
		#text.append('<br><hr><br>')
		#text.append('%s - %s' % (socket.gethostname(), str(dt.datetime.now()).split('.')[0]))
		text.append('<br><hr><br>')
		text.append(env['text'].replace('\n','<br>'))
##		if self.qshot_instance and self.qshot_instance.config_global.error_log:
##			log = Path(self.qshot_instance.config_global.error_log)
##			text.append(log)
##			error_log = Path().tempdir().mkfile(log.name)
##			error_log.write(log.read())
##			attachments.append(error_log)

		screengrab_file = None
		if self.qshot_instance:
			screenGrab = QtGui.QPixmap.grabWindow(self.qshot_instance.winId())
			screengrab_file = Path().tempfile(suffix='.png')
			screenGrab.save(screengrab_file)
			attachments.append(screengrab_file.str)

		data.append(('<br><br>'
		             '<b>Qshot:</b> %s<br>'
		             '<b>User:</b> %s<br>'
		             '<b>Hostname: </b>%s<br>'
		             '<b>Date: </b>%s<br>') \
				    % (env['qshot_version_details'],
		               env['username'],
		               env['hostname'],
		               str(dt.datetime.now()).split('.')[0]))

		self.setCursor(QtCore.Qt.BusyCursor)
		note = api_note.create(
		                subject = 'qShot: ' + what,
		                content = '\n'.join(text),
		                data = '\n'.join(data),
		                author = qshot.LoggedInUser.name.capitalize(),
		                type = 'bug',
		                ticket = True
		)
		note.commit()
		print 'COMMIT DONE'

		if screengrab_file:
			api_note.attach_image(note, screengrab_file)
		print 'ATTACH DONE'
		self.setCursor(QtCore.Qt.ArrowCursor)

		show_info_popup(self, 'Submitted bug report')
		self.signal_saved_report.emit(note.id)

		#print note.id

		data.append(env['text'])
		data.append('-'*100)
		data.append('\n'.join(sys.path))
		data.append('-'*100)
		data.append(pprint.pformat(os.environ.__dict__))

		env_txt = Path().tempfile(suffix='.txt').write('\n'.join(data))
		attachments.append(env_txt.str)

		mail = {
		    'recipient': 'jo@qvisten.no',
		    'author':     qshot.LoggedInUser.name.capitalize(),
		    'attachments': attachments,
		    'subject':    'Qshot: ' + what,
		    'text':       '\n'.join(text),
		    'data':       '\n'.join(data),
		    'note_id':     note.id
		}
		tempfile = Path().tempfile(suffix='.qshot_bug_report').write(mail, pickle=True)
		#import subprocess

		#import qshot.lib.gmail.send_pickled_mail as mail
		#mail_py = mail.__file__.replace('.pyc','.py')
		mail_py = qshot.ROOT + '/lib/gmail/send_pickled_mail.py'
		cmd = 'C:/python26/python.exe "%s" "%s"'%(mail_py, tempfile)

		self.send_mail_thread = SendMailThread(self, cmd)
		self.send_mail_thread.mail_sent.connect(
		    lambda: show_info_popup(self, 'Sent email'))
		self.send_mail_thread.run()


	def show_info_popup(self, message, timeout=2000):
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if self.popup:
			self.popup.hide()
		self.popup = PopupMessageWidget(self)
		self.popup.showMessage(message, timeout=timeout)

		left_pos = (self.sendButton.width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, self.sendButton.y()+self.sendButton.height()+10))

		QtGui.QApplication.processEvents()
		print 'SHITBANG', self.popup
		self.popup.show()
		return self.popup



class SendMailThread(QtCore.QThread):
	mail_sent = QtCore.pyqtSignal()
	def __init__(self, parent, command):
		super(SendMailThread, self).__init__(parent)
		self.command = command
		self.running = False

	def run(self):
		self.running = True
		import subprocess
		process = subprocess.Popen(self.command,
		                           stdin=subprocess.PIPE,
		                           stdout=subprocess.PIPE,
		                           stderr=subprocess.STDOUT,
		                           creationflags=0x08000000)
		#print process.communicate()
		for i in range(100):
			time.sleep(0.1)
			stdout = process.stdout.readline().strip()
			print i, str(stdout)
			if stdout.startswith('Sent mail in'):
				break
		self.done = True
		self.mail_sent.emit()
		self.running = False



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