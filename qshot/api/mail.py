# -*- coding: utf-8-*-
print 2929
import pprint
import datetime
import time
import sys
import qshot
from qshot import Path


##	from qshot.apps.bug_report.bug_report_scratch import SendMailThread
##	widget.send_mail_thread = SendMailThread(widget, **mail)
##	widget.send_mail_thread.start()
from qshot.api._base import resolve
# os.system(r'rv -play "S:\pipeline\qube\temp\rv_jo\2016-01-16\13\baa4a9e1-bc4f-11e5-957e-d4bed993c8ff.rv"  -encodeURL')
class Email(object):
	_users = None
	def __init__(self, qt_widget=None):
		self.qt_widget = qt_widget

	@property
	def users(self):
		if not self._users:
			import qshot.entities.user.find as find_user
			self.__class__._users = dict((usr['shortname'], usr)
			                             for usr in find_user.CachedQueries().users)
		return self._users

	def send(self, mail_data=None, qthread=False, callback=None):
		mail_data = mail_data or self.mail_data
		from qshot.lib.gmail import GMail, Message
		from email.mime.text import MIMEText

		gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
		#text = MIMEText(data['text'], 'plain')

		mail_data.update(
		    {'to': ','.join(['"JoHo Jo" <jo@qvisten.no>',
		                     '"Sugah Daddy" <jojurgens@gmail.com>']),
		     #'subject': mail_data['subject'],
		     #text = mail_data['text'],
			 'html': mail_data['text'],
		     #'attachments': None,
			 'sender':('%s/Qshot <qshotmail@gmail.com>'
		               % mail_data['sender'])})

		if qthread:
			self.thread = QtMailThread().send_mail(self.qt_widget, mail_data)
			if callback:
				self.thread.mailSent.connect(callback)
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
		self.recipients = recipients or self.get_recipients()
		self.data = self._collect_data(None, False, comment)
		self.mail_data = self._create_mail(self.data)

		#self.note = resolve('Note', note)#Note.find_one(Note.id==self.reply.note_id, joinedload=['replies'])

	def get_recipients(self):
		return [{'email':'jo@qvisten.no'}]

	def subject(self, data):
		text = u"{0}'s note on {1} {2} - '{3}' (id: {4})"\
			.format(data['author'],
			        data['linked_entity_type'],
			        data['link_code'],
			        data['subject'] or '',
			        data['id'])
		return text

	def body(self, data):
		import mail_templates as tmpl
		reload(tmpl)
		text = tmpl.NOTE_TEMPLATE.format(**data)
		return text, text

	def _collect_data(self, reply_id, reply=False, comment=''):
		if reply and not self.note_author:
			raise Exception('Dont know who wrote this note')

		data = self.note.extract()
		if data['subject'] is None:
			data['subject'] = ''
		if data['content'] is None:
			data['content'] = ''
		data['comment'] = ('<i>%s</i><br><br>' % comment) if comment else ''

		#reply = note.replies[-1].extract()
		recipient_addresses = [usr['email']
		                       for usr in self.recipients if usr['email']]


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

##		except:
##			pass

		data.update({
		    'created_at':    data['created_at'].strftime('%A, %b %d - %H:%M'),
		    'random':        time.time(),
		    'recipient':     ','.join(recipient_addresses),
		    'task_html':     ''
		})

		if reply:
			data.update({'reply_author':  self.reply.author,
				         'reply_code':    self.reply.code,
				         'reply_content': self.reply.content,
				         'reply_created_at': self.reply.created_at.strftime('%A, %b %d - %H:%M'),
				         'reply_id':      self.reply.id,
				         'previous_reply_id': None,})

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

	def _create_mail(self, data):
		subject = self.subject(data)
		body_text, body_html = self.body(data)

		mail = {
			'to':         self.recipients,
			#@'sender2':     '<%s> %s' % (qshot.LoggedInUser.user.shortname.capitalize(),
		    #@                          qshot.LoggedInUser.user.email),
		    'sender': '"FleskeBolla/Qshot" <carl@qvisten.no>',
			'subject':    subject,
			'text':       body_text,
			'html':       body_html,
		    'attachments': data['attachments'],
			#'data':       body
		}
		pprint.pprint(mail)
		return mail



class ReplyMail(NoteMail):
	""" Send a message to Note author when someone replies to note"""
	def __init__(self, reply, qt_widget):
		self.reply = resolve('Reply', reply)
		super(ReplyMail, self).__init__(self.reply.note, qt_widget)
		self.recipients = self.get_recipients()
		#self.older_replies = [x for x in self.note.replies if x.id != self.reply.id]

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


def send_note_mail(note_id, recipients=None, callback=None, qt_widget=None, comment=''):
	tm = time.time()
	mail = NoteMail(note_id, recipients, qt_widget, comment=comment)
	mail.send(qthread=True, callback=callback)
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
				sendingMail = QtCore.pyqtSignal()
				mailSent = QtCore.pyqtSignal()

				def __init__(self, parent, mail_data):
					super(SendMailThread, self).__init__(parent)
					self.mail_data = mail_data.copy()
					self.running = False

				def run(self):
					from qshot.lib.gmail import GMail, Message
					from email.mime.text import MIMEText
					self.running = True
					data = self.mail_data

					#data['attachments'] = r'E:\sync\OneDrive\Pictures\10918997_10152575975685950_5222002616019952204_n.jpg'
					if data.get('attachments'):
						from email.mime.image import MIMEImage
						if isinstance(data['attachments'], basestring):
							data['attachments'] = [data['attachments']]
						for i, attach in enumerate(data['attachments']):
							fp = open(attach, 'rb')
							subtype = Path(attach).ext[1:]
							img = MIMEImage(fp.read(), _subtype=subtype)
							fp.close()
							data['attachments'][i] = img

					gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
					#text = MIMEText(self.data['text'], 'plain', _charset='utf8')

					self.sendingMail.emit()
					message = Message(**data)
					self.result = gmail.send(message)
					self.done = True
					self.mailSent.emit()
					self.running = False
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