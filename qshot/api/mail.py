# -*- coding: utf-8-*-
print 2929
import pprint
import datetime
import time
import sys
import qshot


##	from qshot.apps.bug_report.bug_report_scratch import SendMailThread
##	widget.send_mail_thread = SendMailThread(widget, **mail)
##	widget.send_mail_thread.start()
from qshot.api._base import resolve
# os.system(r'rv -play "S:\pipeline\qube\temp\rv_jo\2016-01-16\13\baa4a9e1-bc4f-11e5-957e-d4bed993c8ff.rv"  -encodeURL')
class MailBase(object):
	_users = None
	def __init__(self, note, qt_widget=None):
		self.qt_widget = qt_widget
		self.note = resolve('Note', note)#Note.find_one(Note.id==self.reply.note_id, joinedload=['replies'])

	@property
	def users(self):
		if not self._users:
			import qshot.entities.user.find as find_user
			self.__class__._users = dict((usr['shortname'], usr)
			                             for usr in find_user.CachedQueries().users)
		return self._users

	def send(self, mail_data=None):
		mail_data = mail_data or self.mail_data
		from qshot.lib.gmail import GMail, Message
		from email.mime.text import MIMEText

		gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
		#text = MIMEText(data['text'], 'plain')

		mail_data.update(
		    {'to': 'jojurgens@gmail.com, jo@qvisten.no',
		     #'subject': mail_data['subject'],
		     #text = mail_data['text'],
			 'html': mail_data['text'],
		     'attachments': None,
			 'sender':('%s/Qshot <qshotmail@gmail.com>'
		               % mail_data['sender'])})

		self.thread = send_qthread_mail(self.qt_widget, mail_data)


def send_qthread_mail(parent, mail_data):
	from qshot.qt import QtCore,QtGui,Qt
	from qshot.lib.gmail import GMail, Message
	from email.mime.text import MIMEText

	class SendMailThread(QtCore.QThread):
		sendingMail = QtCore.pyqtSignal()
		mailSent = QtCore.pyqtSignal()

		def __init__(self, parent, mail_data):
			super(SendMailThread, self).__init__(parent)
			self.mail_data = mail_data.copy()
			self.running = False

		def run(self):
			self.running = True

			gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
			text = MIMEText(self.mail_data['text'], 'plain', charset='utf8')

			self.sendingMail.emit()
			message = Message(**mail_data)
			gmail.send(message)
			self.done = True
			self.mailSent.emit()
			self.running = False
	thread = SendMailThread(parent, mail_data)
	#if not hasattr(parent, '_threads'):

	thread.start()
	return thread


class ReplyMail(MailBase):
	""" Send a message to Note author when someone replies to note"""
	def __init__(self, reply, qt_widget):
		self.reply = resolve('Reply', reply)
		super(ReplyMail, self).__init__(self.reply.note, qt_widget)

		self.older_replies = [x for x in self.note.replies if x.id != self.reply.id]
		self.recipients = self.get_recipients()

		self.data = self._collect_data(self.reply.id)
		self.mail_data = self._create_mail(self.data)


	def subject(self, data):
		text = "{0}'s note on {1} {2} - '{3}' ({4})"\
			.format(data['author'],
			        data['linked_entity_type'],
			        data['link_code'],
			        data['subject'],
			        data['id'])
		return text


	def body(self, data):
		import mail_templates as tmpl
		reload(tmpl)
		data['previous_reply'] = ''
		if data['previous_reply_id']:
			data['previous_reply'] = tmpl.PREVIOUS_REPLY.format(**data)

		text = tmpl.REPLY_TEMPLATE.format(**data)
		return text, text

	def get_recipients(self):
		self.note_author = self.users.get(self.note.author)
		self.reply_author = self.users.get(self.reply.author)

		# mail should go to original note author - but maybe not if reply is
		# written by original Note author
		recipients = [self.users.get(x.author) for x in self.note.replies]
##		recipients = [usr for usr in reply_users
##		              if usr not in (self.note_author, self.reply_author)]
		recipients.append(self.note_author)

##		if self.note_author != self.reply_author:
##			recipients.append(self.note_author)

		cleaned_recipients = []
		for usr in recipients:
			if usr != (self.reply_author) and usr not in cleaned_recipients:
				cleaned_recipients.append(usr)
		return cleaned_recipients


	def _collect_data(self, reply_id):
		if not self.note_author:
			return
		#self.note_author_mail = 'jojurgens@gmail.com'
		#self.note_author_mail = 'jo@qvisten.no'

		data = self.note.extract()
		#reply = note.replies[-1].extract()
		recipient_addresses = [usr['email'] for usr in self.recipients if usr['email']]
		data.update({
		    'created_at':    data['created_at'].strftime('%A, %b %d - %H:%M'),
		    'random':        time.time(),
		    'recipient':     ','.join(recipient_addresses),
		    'reply_author':  self.reply.author,
		    'reply_code':    self.reply.code,
		    'reply_content': self.reply.content,
		    'reply_created_at': self.reply.created_at.strftime('%A, %b %d - %H:%M'),
		    'reply_id':      self.reply.id,
		    'previous_reply_id': None,
		    'task_html':     ''
		})

		if self.note.tasks:
			data.update({
			    'task_code':  self.note.tasks[0].code,
			    'task_status':self.note.tasks[0].status,
			    'task_id':    self.note.tasks[0].id})
			data['task_html'] = """
<tr>
  <td>
    <strong>Task</strong></td>
  <td>
    {task_code} ({task_status})
    <a href="qshot://{projectname}/Task/id={task_id}" target="_blank">
	<font color=darkgrey>qshot://{projectname}/Task/id={task_id}</font>
  </td>
</tr>""".format(**data)

##		data['previous_reply_id'] = None
##		if len(self.note.replies) > 1:
##			data.update({
##			    'previous_reply_author':  self.note.replies[-2].author,
##			    'previous_reply_code':    self.note.replies[-2].code,
##			    'previous_reply_content': self.note.replies[-2].content,
##			    'previous_reply_id':      self.note.replies[-2].id,
##			    'previous_reply_created_at': self.note.replies[-2].created_at.strftime('%A, %b %d - %H:%M')})
##		else:
##			data['previous_reply_id'] = None
		return data


	def _create_mail(self, data):
		#note_author_mail = 'jo@qvisten.no,jojurgens@gmail.com,steven@qvisten.no,georg@qvisten.no,raymond@qvisten.no,it@qvisten.no'
		note_author_mail = 'jo@qvisten.no'
		subject = self.subject(data)
		body_text, body_html = self.body(data)

		mail = {
			'to':         note_author_mail,
			'sender':     self.reply_author['name'],
			'subject':    subject,
			'text':       body_text,
			'html':       body_html,
		    'attachments': None,
			#'data':       body
		}
		pprint.pprint(mail)
		return mail



def send_message_when_reply_added(reply_id, qt_widget=None):
	tm = time.time()
	mail = ReplyMail(reply_id, qt_widget)
	mail.send()
	print 'Sent mail in %s seconds' % round(time.time()-tm, 3)
	return mail

if __name__=='__main__':
	NOTE = {'attachment': None,
		    'author': 'Yaprak',
		    'code': 'both_sides',
		    'content': '- this door will be used both ways, can you be sure that the back side is nicely modelled too?',
		    'created_at': datetime.datetime(2015, 10, 21, 9, 30, 42),
		    'created_by_str': 'Yaprak',
		    'id': 14785,
		    'link_code': 'door_school',
		    'linked_entity_type': 'Asset',
		    'project_id': 977L,
		    'projectname': 'odd',
		    'retired': False,
		    'status': None,
		    'step': 'model',
		    'subject': 'both sides',
		    'type': 'todo',
		    'updated_at': datetime.datetime(2016, 1, 14, 21, 55, 35),
		    'updated_by_id': None,
		    'updated_by_str': 'Jo'}

	REPLIES = [{'author': 'Jo',
	                     'code': '2016-01-14 21:51:02.753000',
	                     'content': 'fuck yo',
	                     'created_at': datetime.datetime(2016, 1, 14, 21, 51, 2),
	                     'entity_type': 'Reply',
	                     'id': 747,
	                     'note_id': 14785},
		               {'author': 'Jo',
		                'code': '2016-01-14 21:53:35.113000',
		                'content': 'asdasd',
		                'created_at': datetime.datetime(2016, 1, 14, 21, 53, 35),
		                'entity_type': 'Reply',
		                'id': 748,
		                'note_id': 14785},
		               {'author': 'Jo',
		                'code': '2016-01-14 21:55:35.180000',
		                'content': 'asdasdasd',
		                'created_at': datetime.datetime(2016, 1, 14, 21, 55, 35),
		                'entity_type': 'Reply',
		                'id': 749,
		                'note_id': 14785}]


	data = {'author': 'Yaprak',
		    'code': 'both_sides',
	        'recipient': 'Your Grandomother',
		    'content': '- this door will be used both ways, can you be sure that the back side is nicely modelled too?',
		    'created_at': datetime.datetime(2015, 10, 21, 9, 30, 42),
		    'id': 14785,
		    'link_code': 'door_school',
		    'linked_entity_type': 'Asset',
		    'project_id': 977L,
		    'projectname': 'odd',
		    'status': None,
		    'step': 'model',
		    'subject': 'both sides',
		    'type': 'todo',

	        'reply_author': 'Jo',
	        'reply_code': '2016-01-14 21:55:35.180000',
	        'reply_content': 'asdasdasd',
	        'reply_created_at': datetime.datetime(2016, 1, 14, 21, 55, 35),
	        'reply_id': 749}

##	from qshot.qt import QtGui
##	qapp = QtGui.QApplication([])
##	widget = QtGui.QWidget()
	try:
		reply_added_message(sys.argv[1])
	except:
		reply_added_message(421)
	print 'Did dingdang'