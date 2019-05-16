# -*- coding: utf-8-*-
print 2929
import pprint
import datetime
import time
import sys
import qshot
from qshot import Path
import mail_templates as tmpl


##	from qshot.apps.bug_report.bug_report_scratch import SendMailThread
##	widget.send_mail_thread = SendMailThread(widget, **mail)
##	widget.send_mail_thread.start()
from qshot.api._base import resolve
# os.system(r'rv -play "S:\pipeline\qube\temp\rv_jo\2016-01-16\13\baa4a9e1-bc4f-11e5-957e-d4bed993c8ff.rv"  -encodeURL')
class Email(object):
	_users = None
	def __init__(self, qt_widget=None):
		self.qt_widget = qt_widget
		usr = qshot.LoggedInUser.user
		self.sender = '%s <%s>' % (usr.name, usr.email)

	@property
	def users(self):
		if not self._users:
			import qshot.entities.user.find as find_user
			self.__class__._users = dict((usr['shortname'], usr)
			                             for usr in find_user.CachedQueries().users)
		return self._users


	def _create_mail(self, data):
		"""
		subject         : Subject field
		to              : To recipients (as string - eg. "A <a@xyz.com>, B <b@xyz.com>")
		cc              : Cc recipients (same format as to)
		bcc             : Bcc recipients (same format as to)
		text            : Plain text body
		html            : HTML body ('text' will be included as alternative)
		attachments     : List of attachments - if the item is a subclass of MIMEBase
						  this is inserted directly, otherwise it is assumed to be
						  a filename and a MIME attachment craeted guessing the
						  content-type (for detailed control of the attachment
						  parameters create these separately)
		sender          : Value for the 'From' header (e.g. Foo Barr <info@example.com>).
						  If specified, 'Reply-To' header is also set to this address.
		reply_to        : Value for the 'Reply-To' header.

		"""
		subject = self.subject(data)
		body_text, body_html = self.body(data)

		mail = {
		    'to':         ', '.join(self.recipient_addresses),
		    'sender':     '%s/Qshot <qshotmail@gmail.com>' % qshot.LoggedInUser.user.name,
		    'reply_to':   self.sender,
		    'subject':    subject,
		    'text':       body_text,
		    'html':       body_html,
		    'attachments': data['attachments'],
		}
		#pprint.pprint(mail)
		return mail

	def send(self, mail_data=None, qthread=False, callback=None, error_callback=None):
		mail_data = mail_data or self.mail_data
		from qshot.lib.gmail import GMail, Message
		from email.mime.text import MIMEText

		if qthread:
			self.thread = QtMailThread().send_mail(self.qt_widget, mail_data)
			if callback:
				self.thread.mailSent.connect(callback)
			if error_callback:
				self.thread.error.connect(error_callback)
		else:
			self.gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
			self.text = MIMEText(self.mail_data['text'], 'plain', _charset='utf8')
			self.message = Message(**mail_data)
			self.gmail.send(self.message)
			if callback:
				callback(self)

class NoteMail(Email):
	def __init__(self, note, recipients=None, qt_widget=None, comment=''):
		super(NoteMail, self).__init__(qt_widget)

		self.note = resolve('Note', note)
		#Note.find_one(Note.id==self.reply.note_id, joinedload=['replies'])
		self.get_recipients(recipients)
		self.data = self._collect_data(None, False, comment)
		self.mail_data = self._create_mail(self.data)

		#self.note = resolve('Note', note)#Note.find_one(Note.id==self.reply.note_id, joinedload=['replies'])

	def get_recipients(self, recipients):
		#reply = note.replies[-1].extract()
		self.recipients = recipients
		self.recipient_addresses = []
		self.recipients_unresolved = []
		for usr in recipients:
			if isinstance(usr, basestring):
				self.recipient_addresses.append(usr)
			elif usr.get('shortname') and usr.get('email'):
				self.recipient_addresses.append('"{shortname}" <{email}>'.format(**usr))
			elif usr.get('email'):
				self.recipient_addresses.append(usr['email'])
			else:
				self.recipients_unresolved.append(usr)

	def subject(self, data):
		text = u"{0}'s note on {1} {2} - '{3}' (id: {4})"\
			.format(data['author'],
			        data['linked_entity_type'],
			        data['link_code'],
			        data['subject'] or '',
			        data['id'])
		return text

	def body(self, data):
		reload(tmpl)
		text = tmpl.NOTE_TEMPLATE.format(**data)
		return text, text

	def _collect_data(self, reply_id, reply=False, comment=''):
		if reply and not self.note_author:
			raise Exception('Dont know who wrote this note')

		data = self.note.extract()
		data['projectname'] = data['project']['name']
		if data['subject'] is None:
			data['subject'] = ''
		if data['content'] is None:
			data['content'] = ''
		data['comment'] = ('<i>%s</i><br><br>' % comment) if comment else ''

		# Add any attachments to note
		data['attachments'] = []

		if self.note.attachment:
			note_attachments = eval(self.note.attachment)
			for attach in note_attachments:
				attach_source = Path(attach[-1]['thumbnail_source'])
				if attach_source.exists() and attach_source.size_kb() < 10000:
					data['attachments'].append(attach_source.str)
				else:
					data['attachments'].append(attach[-1]['thumbnail_path'])

		task_thumbnail = self._attach_task_thumbnail()
		if task_thumbnail:
			data['attachments'].append(task_thumbnail)

		data.update({
		    #'author_email':  qshot.LoggedInUser.user.email,
		    'created_at':    data['created_at'].strftime('%A, %b %d - %H:%M'),
		    'random':        time.time(),
		    'recipient':     ','.join(self.recipient_addresses),
		    'task_html':     '',
		    'replies_html':     ''
		})

		if reply:
			data.update({'reply_author':  self.reply.author,
				         'reply_code':    self.reply.code,
				         'reply_content': self.reply.content,
				         'reply_created_at': self.reply.created_at.strftime('%A, %b %d - %H:%M'),
				         'reply_id':      self.reply.id,
				         'previous_reply_id': None,})
		else:
			replies_html = []
			for reply in self.note.replies: # reply = self.note.replies[0]
				template_values = {'previous_reply_content':    reply['content'],
				                   'previous_reply_author':     reply['author'],
				                   'previous_reply_created_at': reply['created_at'].strftime('%A, %b %d - %H:%M') }
				replies_html.append(tmpl.PREVIOUS_REPLY.format(**template_values))

			if replies_html:
				data['replies_html'] = ('<br><br><b>REPLIES:</b><br>'
				                        '<hr> %s') % '\n'.join(replies_html)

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
			          <!--<font color=darkgrey>qshot://{projectname}/Task/id={task_id}</font>-->
			        </td>
			    </tr>""".format(**data)
		return data

	def _attach_task_thumbnail(self):
		if self.note.tasks and self.note.tasks[0].thumbnail:
			thumbnail = self.note.tasks[0].thumbnail
			thumbpath = ''
			if '%' in thumbnail['thumbnail_path']:
				sizes = thumbnail['thumbnail_sizes'][::-1]
				for i in sizes:
					thumbpath = thumbnail['thumbnail_path'] % i
					if Path(thumbpath).exists():
						break
			elif Path(thumbnail['thumbnail_path']).exists():
				thumbpath = thumbnail['thumbnail_path']

			return thumbpath



class ReplyMail(NoteMail):
	""" Send a message to Note author when someone replies to note"""
	def __init__(self, reply, qt_widget):
		self.reply = resolve('Reply', reply)
		super(ReplyMail, self).__init__(self.reply.note, qt_widget)
		self.recipients = self.get_recipients()
		#self.older_replies = [x for x in self.note.replies if x.id != self.reply.id]

	def body(self, data):
		reload(tmpl)
		data['previous_reply'] = ''
		if data['previous_reply_id']:
			data['previous_reply'] = tmpl.PREVIOUS_REPLY.format(**data)

		text = tmpl.REPLY_TEMPLATE.format(**data)
		return text, text

	def get_recipients(self):
		self.note_author = self.users.get(self.note.author)
		self.reply_author = self.users.get(self.reply.author)
		if self.note_author == self.reply_author:
			return []
		# Author replied to self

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
		#return cleaned_recipients
		return [{'email':'jo@qvisten.no'}]


	def _collect_data(self, reply_id):
		return super(ReplyMail, self)._collect_data(reply_id, reply=True)



def send_mail_when_reply_added(reply_id, qt_widget=None):
	tm = time.time()
	mail = ReplyMail(reply_id, qt_widget)
	mail.send()
	return mail


def send_note_mail(note_id, recipients=None,  comment='',
                   callback=None, error_callback=None, qt_widget=None,):
	tm = time.time()
	mail = NoteMail(note_id, recipients, qt_widget, comment=comment)
	mail.send(qthread=qt_widget is not None,
	          callback=callback,
	          error_callback=error_callback)
	return mail


class QtMailThread(object):
	"""Wraps QThread class, so that we don't have to import Qt in order to
	import this module"""
	_qthread = None
	

	def send_mail(self, parent, mail_data):
		thread = self.qthread(parent, mail_data)
		thread.start()
		return thread

	@property
	def qthread(self):
		if not self.__class__._qthread:
			from qshot.qt import QtCore,QtGui,Qt
			from qshot.lib.gmail import GMail, Message
			from email.mime.text import MIMEText

			class SendMailThread(QtCore.QThread):
				sendingMail = QtCore.Signal()
				mailSent = QtCore.Signal()
				error = QtCore.Signal(object)

				def __init__(self, parent, mail_data):
					super(SendMailThread, self).__init__(parent)
					self.mail_data = mail_data.copy()
					self.running = False

				def run(self):
					try:
						from qshot.lib.gmail import GMail, Message
						from email.mime.text import MIMEText
						self.running = True
						data = self.mail_data.copy()

<<<<<<< HEAD
					if data.get('attachments'):
						attachments = []
						if isinstance(data['attachments'], basestring):
							qshot.RAISE_HELL('attachments not list')
							data['attachments'] = [data['attachments']]
						for attach in data['attachments']:
							if Path(attach).exists():
								attachments.append(attach)
						if attachments:
							data['attachments'] = self._encodeAttachments(attachments)
						else:
							del data['attachments']
						
					gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
					#text = MIMEText(self.data['text'], 'plain', _charset='utf8')
=======
						if data.get('attachments'):
							data['attachments'] = self._encodeAttachments(data)

						gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
						#text = MIMEText(self.data['text'], 'plain', _charset='utf8')
>>>>>>> master

						self.sendingMail.emit()
						message = Message(**data)
						self.result = gmail.send(message)

						self.done = True
						self.mailSent.emit()
						self.running = False
					except Exception as err:
						import qshot.lib.error_reporting as rep
						rep.report_exception()
						self.error.emit(err)

<<<<<<< HEAD
					self.done = True
					self.mailSent.emit()
					self.running = False

				def _encodeAttachments(self, attachments):
					from email.mime.image import MIMEImage
					for i, attach in enumerate(attachments):
						fp = open(attach, 'rb')
						subtype = Path(attach).ext[1:]
						img = MIMEImage(fp.read(), _subtype=subtype)
						fp.close()
						attachments[i] = img
					return attachments
=======
				def _encodeAttachments(self, attachments):
					from email.mime.image import MIMEImage
					if isinstance(attachments, basestring):
						attachments = [attachments]
					encoded = []
					for i, attach in enumerate(attachments):
						if Path(attach).exists():
							fp = open(attach, 'rb')
							subtype = Path(attach).ext[1:]
							img = MIMEImage(fp.read(), _subtype=subtype)
							fp.close()
							encoded.append(img)
					return encoded
>>>>>>> master

			self.__class__._qthread = SendMailThread
		return self.__class__._qthread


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

####	from qshot.qt import QtGui
####	app = QtGui.QApplication([])
####	widget = QtGui.QWidget()
##	try:
##		send_mail_when_reply_added(sys.argv[1])
##	except:
##		send_mail_when_reply_added(421)
##	print 'Did dingdang'

if __name__=='__main__':
	send_note_mail(13685)