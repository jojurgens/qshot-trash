#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import print_function
from __future__ import division
import six

import os, sys, time
import socket
import datetime as dt
import pprint
import qshot
from qshot.qt import QtGui, QtCore, Qt, NoCrashThread
from qshot import Path
from qshot.qsix import basestring
from qshot.qsix import reload

SHOW_POPUP = False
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
				    % (env['qshot_version'],
		               env['username'],
		               env['hostname'],
		               str(dt.datetime.now()).split('.')[0]))

		try:
			tm = time.time()
			reload(api_note)
			note = api_note.create(
				            subject = 'Qshot: ' + what,
				            content = '\n'.join(text),
				            data = '\n'.join(data),
				            author = qshot.LoggedInUser.name.capitalize(),
				            type = 'bug',
				            ticket = True
			)
			note.commit()
			print( 'Created ticket in database in %s seconds' % round(time.time()-tm, 3))

			if screengrab_file:
				tm = time.time()
				note_attach_image(note, screengrab_file)
			print( 'Attached image in %s seconds' % round(time.time()-tm, 3))
			if SHOW_POPUP:
				show_info_popup(self, 'Submitted bug report')
				QtGui.QApplication.processEvents()

			self.signal_saved_report.emit(note.id)
			note_id = note.id
		except:
			qshot.report_exception()
			note_id = None

		self.setCursor(QtCore.Qt.ArrowCursor)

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
		    'note_id':     note_id
		}

		self.send_mail_thread = SendMailThread(self,
		                                       connection=self._gmailConnection,
		                                       **mail)
		if SHOW_POPUP:
			self.send_mail_thread.mailSent.connect(
				lambda: show_info_popup2(self, 'Sent email'))
		else:
			def showMessage():
					QtGui.QMessageBox.information(self, 'Happy Bongo', "Bug report email sent",
						                          QtGui.QMessageBox.Ok)
			self.send_mail_thread.mailSent.connect(showMessage)
		self.send_mail_thread.run()


	def show_info_popup(self, message, timeout=2000):
		if timeout<100:
			print( 'timeout is in microseconds, you donkey')
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if not self.popup:
			self.popup = PopupMessageWidget(self)
		self.popup.showMessage(message, timeout=timeout)

		left_pos = (self.sendButton.width()//2) - (self.popup.width()//2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, self.sendButton.y()+self.sendButton.height()+10))

		self.popup.show()
		QtGui.QApplication.processEvents() # ok
		return self.popup

	def show_info_popup2(self, message, timeout=2000):
		if timeout<100:
			print( 'timeout is in microseconds, you donkey')
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if self.popup:
			self.popup.hide()
		if not self.popup2:
			self.popup2 = PopupMessageWidget(self)
		self.popup2.showMessage(message, timeout=timeout)

		left_pos = (self.sendButton.width()//2) - (self.popup2.width()//2)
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
	             note_id = None,
	             connection = None):
		super(SendMailThread, self).__init__(parent)
		self.__dict__.update(locals())
		del(self.self)
		self.running = False
		self.connection = connection

	def run(self):
		TM = tm = time.time()
		print( 'Running SendMailThread')
		from email.mime.text import MIMEText
		from qshot.lib.gmail import GMail, Message
		print( 'Imported modules in %s seconds' % round(time.time()-tm, 3))
		tm = time.time()
		self.running = True

		if not self.connection:
			self.connection = _connectToGmail()
			print( 'Connected to Gmail in %s seconds' % round(time.time()-tm, 3))

		tm = time.time()
		text = MIMEText(self.data, 'plain', _charset='utf-8')

		self.sendingMail.emit()
		message = Message(to = self.recipient,
			              subject = self.subject,
			              text = self.text,
			              html = self.text,
			              attachments = self.attachments,
			              sender = 'Qshot <%s>' % qshot.config.MAIL[0])
		self.connection.send(message)
		self.done = True
		print( 'Sent mail in %s seconds' % round(time.time()-tm, 3))
		print( 'Total: %s seconds' % round(time.time()-TM, 3))

		self.mailSent.emit()
		self.running = False



class ConnectToGmailThread(NoCrashThread):
	connected = QtCore.Signal(object)

	def run(self):
		tm = time.time()
		connection = _connectToGmail()
		print( 'Connected to Gmail in %s seconds' % round(time.time()-tm, 3))
		self.connected.emit(connection)

def _connectToGmail():
	from qshot.lib.gmail import GMail, Message
	gmail = GMail('Qshot <%s>' % qshot.config.MAIL[0], qshot.config.MAIL[1])
	gmail.connect()
	return gmail


def note_attach_image(note, path):
	"""Only used by BugReport. Overlaps with normal attach function. Deprecating"""
	#if not filepath_unicode_check(self, path):
	#	return
	attachment = note.attachment or []
	if attachment:
		if isinstance(attachment, basestring):
			attachment = eval(attachment)

	for i, attach in enumerate(attachment):
		if Path(attach[0]['thumbnail_origin']).exists():
			if Path(path).same(attach[0]['thumbnail_origin']):
				print( 'Image already added:',path)

	try:
		thumb = save_note_thumbnail(note, path)
		attachment.append([thumb])
		note.attachment = str(attachment)
	except Exception as err:
		note.content += 'ATTACH IMAGE FAILED: '+repr(err)
		note.commit()
		six.reraise(*sys.exc_info())
	note.commit()
	return thumb


def save_note_thumbnail(note, path): # bitch2
	# called by bug_report_scratch > api_note.attach_image
	import qshot.thumbnail_party as thumbnail
##	if not note.id:
##		import uuid
##		note.id = str(uuid.uuid1())#'%s-%s' % (datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S'), uuid.uuid1())[
##	thumb = thumbnail.create_note_thumbnail(None, 'Note', note['projectname'],
##	                                 note['id'], path,
##	                                 fit='none', fancy_return=True,
##	                                 save_to_database = False)
	thumb = thumbnail.create_note_thumbnail(note, path)

	# copy sourcefile
	# todo: handle cases where sourcefiles have same stem
	source_copy = thumbnail.copy_source_image_th25('Note',
	                                               note.project, note.id,
	                                               thumb['thumbnail_origin'])
	thumb['thumbnail_source'] = str(source_copy).replace('//','/')

	# hacky rename thumbnail - fix in thumbnail function
	thumbfile = Path(thumb['thumbnail_path'])
	sourcename = Path(thumb['thumbnail_source']).stem

	thumbfile_modified = thumbfile.modified()
	new_name = ('%s_%s.%s' % (sourcename, thumbfile_modified, thumbfile.ext[1:]))
	import qshot.lib.helpers as h
	new_name = h.str_safe(new_name)
	thumbfile_new_name = thumbfile.parent / new_name

	if thumbfile_new_name.exists():
		try:
			thumbfile_new_name.delete()
		except Exception as err:
			print( err)
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print( err)
	return thumb


# two more email fundtions from old qshot.lib.error_reporting
_DEFAULT_RECIPIENTS = ['jo@qvisten.no']
def send_error_mail(subject='', recipients='', print_=True):
	stack = traceback.extract_stack()
	filename = os.path.basename(stack[-1][0])
	formatted_exception =  traceback.format_exception(*sys.exc_info())
	if not subject:
		subject = '%s: %s' % (filename, formatted_exception[-1])
	text = ['<pre>']
	text.extend(formatted_exception)
	text.extend(['</pre>','<br><br>'])

	import qshot
	text.append(qshot.get_environment()['html'])
	_send_mail(subject, message= '\n'.join(text),
	          recipients=recipients, print_=print_)

def _send_mail(subject='', message='', recipients='',
              mail_server=None, print_=True):
	tm = time.time()
	from gmail import GMail
	from email.mime.text import MIMEText
	import qshot
	from qshot.lib.gmail import GMail, Message

	recipients = recipients or _DEFAULT_RECIPIENTS
	if isinstance(recipients, (list, tuple)):
		recipients = ','.join(recipients)

	TM = tm = time.time()
	gmail = GMail('Qshot <%s>' % qshot.config.MAIL[0], qshot.config.MAIL[1])
	connection = gmail.connect()
	if print_:
		print('Connected to Gmail in %s seconds' % round(time.time()-tm, 3))

	tm = time.time()
	mimetext = MIMEText(message, 'plain', _charset='utf-8')
	msg_obj = Message(to = recipients,
	                  subject = subject,
	                  text = message,
	                  html = message,
	                  sender = 'Qshot <%s>' % qshot.config.MAIL[0])
	gmail.send(msg_obj)
	print('Sent mail in %s seconds' % round(time.time()-tm, 3))
	print('Send mail total: %s seconds' % round(time.time()-TM, 3))