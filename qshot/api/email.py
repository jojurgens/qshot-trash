# -*- coding: utf-8-*-
print 2929
import qshot
import pprint
import datetime
print 30938398


##	from qshot.apps.bug_report.bug_report_scratch import SendMailThread
##	widget.send_mail_thread = SendMailThread(widget, **mail)
##	widget.send_mail_thread.start()
from qshot.api._base import resolve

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

		message = Message(to = mail_data['to'],
			              subject = mail_data['subject'],
			              text = mail_data['text'],
			              html = mail_data['text'],
			              attachments = mail_data['attachments'],
			              sender = 'Qshot <qshotmail@gmail.com>')
		gmail.send(message)


class ReplyMail(MailBase):
	""" Send a message to Note author when someone replies to note"""
	def __init__(self, reply, qt_widget):
		self.reply = resolve('Reply', reply)
		super(ReplyMail, self).__init__(self.reply.note, qt_widget)

		self.older_replies = [x for x in self.note.replies if x.id != self.reply.id]

		self.data = self._collect_data(self.reply.id)
		self.mail_data = self._create_mail(self.data)


	def subject(self, data):
		text = "{0} replied to note on {1} {2} - '{3}' ({4})"\
			.format(qshot.LoggedInUser.name.capitalize(),
			        data['linked_entity_type'],
			        data['link_code'],
			        data['subject'],
			        data['id'])
		return text


	def body(self, data):
		import qshot.api.email_templates as tmpl
		text = tmpl.REPLY_TEMPLATE.format(**data)
		return text, text


	def _collect_data(self, reply_id):
		self.note_author = self.users.get(self.note.author)
		if not self.note_author:
			return
		self.note_author_mail = 'jojurgens@gmail.com'
		self.note_author_mail = 'jo@qvisten.no'

		self.data = self.note.extract()
		#reply = note.replies[-1].extract()
		self.data.update({
		    'reply_author': 'Jo',
		    'reply_code': '2016-01-14 21:55:35.180000',
		    'reply_content': 'asdasdasd',
		    'reply_created_at': datetime.datetime(2016, 1, 14, 21, 55, 35),
		    'reply_id': self.reply.id})
		return data


	def _create_mail(self, data):
		note_author_mail = 'jo@qvisten.no'
		subject = self.subject(data)
		body_text, body_html = self.body(data)

		mail = {
			'to':         note_author_mail,
			'author':     'Bobby Bang',#qshot.LoggedInUser.name.capitalize(),
			'subject':    subject,
			'text':       body_text,
			'html':       body_html,
		    'attachments': None,
			#'data':       body
		}
		pprint.pprint(mail)
		return mail



def reply_added_message(reply_id, qt_widget=None):
	mail = ReplyMail(reply_id, qt_widget)
	mail.send()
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
##	app = QtGui.QApplication([])
##	widget = QtGui.QWidget()
	reply_added_message(749)
	print 'Did dingdang'