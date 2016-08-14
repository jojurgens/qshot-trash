#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys, time
import socket
import datetime as dt
import pprint
import qshot
from qshot.qt import QtGui, QtCore, Qt, NoCrashThread
from qshot import Path

if 1:
	def send(self):
		self.setCursor(Qt.BusyCursor)
		import qshot.api.note as api_note
		attachments = []

		what = self.f_what.text()
		where = self.f_where.toPlainText()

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
		                        'Duplicate report?',
			                    ('This looks similar to the report you just sent.\n'
			                     'Are you sure you want to send again?'),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				return

		self.previous = {'what':what,'where':where}

		text, data = [], []
		if where:
			text.append(where.replace('\n','<br>'))
		#if when:
		#	text.append('\nWhen:\n'+when)

		env = qshot.get_environment()
		text.append('<br><hr><br>')
		text.append(env['text'].replace('\n','<br>'))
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

		note = api_note.create(
		                subject = 'Qshot: ' + what,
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

		self.send_mail_thread = SendMailThread(self, **mail)
		self.send_mail_thread.mailSent.connect(
		    lambda: show_info_popup2(self, 'Sent email'))
		self.send_mail_thread.startOrRun()


	def show_info_popup(self, message, timeout=2000):
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if not self.popup:
			self.popup = PopupMessageWidget(self)
		self.popup.showMessage(message, timeout=timeout)

		left_pos = (self.sendButton.width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, self.sendButton.y()+self.sendButton.height()+10))

		self.popup.show()
		QtGui.QApplication.processEvents() # ok
		return self.popup

	def show_info_popup2(self, message, timeout=2000):
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if self.popup:
			self.popup.hide()
		if not self.popup2:
			self.popup2 = PopupMessageWidget(self)
		self.popup2.showMessage(message, timeout=timeout)

		left_pos = (self.sendButton.width()/2) - (self.popup2.width()/2)
		self.popup2.updatePosition(QtCore.QPoint(left_pos, self.sendButton.y()+self.sendButton.height()+10))

		self.popup2.show()
		QtGui.QApplication.processEvents() # ok
		return self.popup2



class SendMailThread(NoCrashThread):
	sendingMail = QtCore.pyqtSignal()
	mailSent = QtCore.pyqtSignal()

	def __init__(self, parent,
	             recipient = '',
	             author = '',
	             attachments = None,
	             subject = '',
	             text = '',
	             data = None,
	             note_id = None):
		super(SendMailThread, self).__init__(parent)
		self.__dict__.update(locals())
		del(self.self)
		self.running = False

	def run(self):
		from qshot.lib.gmail import GMail, Message
		from email.mime.text import MIMEText
		self.running = True

		gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
		text = MIMEText(self.data, 'plain', _charset='utf-8') # note branch

		self.sendingMail.emit()
		message = Message(to = self.recipient,
			              subject = self.subject,
			              text = self.text,
			              html = self.text,
			              attachments = self.attachments,
			              sender = 'Qshot <qshotmail@gmail.com>')
		gmail.send(message)
		self.done = True
		self.mailSent.emit()
		self.running = False