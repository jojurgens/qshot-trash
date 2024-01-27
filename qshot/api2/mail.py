from __future__ import print_function, absolute_import
from qshot.qsix import basestring

__all__ = ['Email', 'NoteMail', 'ReplyMail', 'send_reply_mail', 'send_note_mail']

if __name__ == '__main__':
	if qshot.config.USE_API2:
		import qshot.api2.mail as elektronisk_brev
	else:
		import qshot.api.mail as elektronisk_brev
	import qshot.api.mail as elektronisk_brev

	elektronisk_brev.send_mail({
        'attachments': [{
                'name': 'Asset thumbnail',
                'path': 'S:/pipeline/qshot_storage2/thumbnails/pipepath/Asset/12888/thumbnail_320.png'
                }],
            'body': 'foo!',
            'subject': '[QSHOT TEST] poofer',
            'to': '"BALLE" <jo@qvisten.no>'
    })
	import sys

	sys.exit(1)

import time
import textwrap
import qshot
from qshot import Path
from qshot.config.tasks import get_all_statuses
from . import mail_templates as tmpl
from ._base import resolve
from . import note as api_note

class Email(object):
	_users = None

	def __init__(self, recipients, data):
		self.recipients = self.get_recipients(recipients)
		addr, unres = self._extract_email_adresses(self.recipients)
		self.recipient_addresses = addr
		self.recipients_unresolved = unres

		self.data = data
		self.mail_data = self.create_mail(data)

	@property
	def users(self):
		if not self._users:
			import qshot.entities.user.find as find_user
			self.__class__._users = dict(
                (usr['shortname'], usr) for usr in find_user.CachedQueries().users
            )
		return self._users

	def get_recipients(self, recipients):
		return recipients

	def _extract_email_adresses(self, recipients):
		resolved = []
		unresolved = []
		for usr in recipients:
			if isinstance(usr, basestring):
				resolved.append(usr)
			elif usr.get('shortname') and usr.get('email'):
				resolved.append(u'"{shortname}" <{email}>'.format(**usr))
			elif usr.get('email'):
				resolved.append(usr['email'])
			else:
				unresolved.append(usr)
		return resolved, unresolved

	def create_mail(self, data):
		"""
		subject		  : Subject field
		to			  : To recipients (as string - eg. "A <a@xyz.com>, B <b@xyz.com>")
		cc			  : Cc recipients (same format as to)
		bcc			  : Bcc recipients (same format as to)
		"""
		# text			: Plain text body
		# html			: HTML body ('text' will be included as alternative)
		# attachments	 : List of attachments - if the item is a subclass of MIMEBase
		# 				  this is inserted directly, otherwise it is assumed to be
		# 				  a filename and a MIME attachment created guessing the
		# 				  content-type (for detailed control of the attachment
		# 				  parameters create these separately)
		# sender		  : Value for the 'From' header (e.g. Foo Bar <info@example.com>).
		# 				  If specified, 'Reply-To' header is also set to this address.
		# reply_to		: Value for the 'Reply-To' header.

		subject = self.subject(data)
		body_text, body_html = self.body(data)

		mail = {
            'to':      ', '.join(self.recipient_addresses),
            'subject': subject,
            'body':    body_html
        }
		if data.get('attachments'):
			print( NotImplementedError('mail attachments'))
			#mail['attachments'] = data['attachments']
		return mail

	def send(self, callback=None, error_callback=None):
		# type: (callable, callable) -> None
		if 0 and qshot.DEBUGMODE:
			result = send_mail(**self.mail_data)
			if result:
				error_callback(result)
		else:
			try:
				send_mail(**self.mail_data)
			except UnicodeEncodeError:
				error_callback(u'Failed to encode mail')
			except Exception as err:
				error_callback(err)
				qshot.report_exception()

		if callback:
			callback(self)

	def send_in_qthread(self, parent, callback=None, error_callback=None):
		self.thread = _QtMailThread().send_mail(parent, self.mail_data)
		if callback:
			self.thread.mailSent.connect(callback)
		if error_callback:
			self.thread.error.connect(error_callback)


class NoteMail(Email):
	_subject_prefix = '[QSHOT] '

	def __init__(self, note, recipients=None, comment=''):
			# type: (Note, list, str) -> NoteMail
		self.note = resolve(
            'Note', note,
            joinedload=['shots', 'assets', 'tasks', 'versions', 'assetfiles']
        )
		data = self._collect_data(comment=comment)
		super(NoteMail, self).__init__(recipients, data)

	def subject(self, data):
		text = u"{prefix}{subject} ({linked_entity_type} {link_code} id:{id}".format(
            prefix=self._subject_prefix, **data
        )
		text2 = []
		for t in text:
			try:
				text2.append(t)
			except:
				# unicode sorrows, deal with in Python 3
				text2.append('*')
		return u''.join(text2)

	def body(self, data):
		# type: (dict) -> tuple(str, str)
		text = tmpl.NOTE_TEMPLATE.format(**data)
		return text, _escape_html(text)

	def _collect_data(
        self, comment='', show_replies=True, attach_images=True, random_text=True
        ):
			# type: (str, bool, bool, bool) -> dict
		data = self.note.extract()
		data['subject'] = data['subject'] or ''
		data['content'] = data['content'] or ''
		data['comment'] = (u'<i>%s</i><br><br>' % comment) if comment else ''

		if attach_images:
			# Add any attachments to note
			data['attachments'] = []

			if self.note.attachment:
				note_attachments = api_note.extract_attachments(self.note.attachment)
				for attach in note_attachments:
					attach_source = Path(attach[-1]['thumbnail_source'])

					if attach_source.exists() and attach_source.size_kb() < 10000:
						data['attachments'].append(
                            {'path': attach_source.str, 'name': attach_source.name}
                        )
					else:
						data['attachments'].append({
                            'path': attach[-1]['thumbnail_path'],
							'name': attach_source.name
                        })

			if self.note.assetfiles:
				for assf in self.note.assetfiles:
					path = Path(assf.path)
					if not path.exists():
						path = Path(assf.path_origin)
					if path.exists():
						data['attachments'].append(
                            {'path': path.str, 'name': path.name}
                        )

			if attach_images:
				self._attach_thumbnail(data)

		data.update({
            'created_at':   data['created_at'].strftime('%A, %b %d - %H:%M'),
            'random':       time.time() if random_text else '',
            'task_html':    '',
            'replies_html': '',
            'project_name': self.note['project']['name']
        })

		if show_replies and self.note.replies:
			replies_html = []
			for reply in self.note.replies:  # reply = self.note.replies[0]
				template_values = {
                    'previous_reply_content':    reply['content'],
                    'previous_reply_author':     reply['author'],
                    'previous_reply_created_at': (
                        reply['created_at'].strftime('%A, %b %d - %H:%M')
                    )
                }
				replies_html.append(tmpl.PREVIOUS_REPLY.format(**template_values))

			if replies_html:
				data['replies_html'] = (
                    '<br><br><b>REPLIES:</b><br>' '<hr> %s'
                    ) % '\n'.join(replies_html)

		data['task_html'] = self._task_info(data)
		return data

	def _task_info(self, data):
		# type: (dict) -> str
		if self.note.tasks:
			statuses = {st.code: st for st in get_all_statuses()}
			if self.note.tasks[0].status in statuses:
				status = statuses[self.note.tasks[0].status].name
			else:
				status = self.note.tasks[0].status
			data.update({
                'task_code':   self.note.tasks[0].code,
                'task_status': status,
                'task_id':      self.note.tasks[0].id
            })

			return textwrap.dedent(
                """
                <tr>
                    <td>
                    <strong>Task</strong></td>
                    <td>
                    {task_code} ({task_status})
                    <!--<font color=darkgrey>qshot://{projectname}/Task/id={task_id}</font>-->
                    </td>
                </tr>""".format(
                            **data
                        )
            )
		return ''

	@qshot.catch_errors
	def _attach_thumbnail(self, data):
		if data['linked_entity_type'] == 'Asset':
			link_columns = ['assets']
		else:
			link_columns = ['versions', 'shots', 'sequences']
		thm = ''
		for link_column in link_columns:
			linked_entities = self.note[link_column]
			if linked_entities:  # and self.note.versions[0].thumbnail:
				thumbnails = [v.thumbnail for v in linked_entities if v.thumbnail]
				if thumbnails:
					if '%' in thumbnails[0]['thumbnail_path']:
						sizes = thumbnails[0]['thumbnail_sizes'][::-1]
						for size in sizes:
							if isinstance(size, (list, tuple)):
								size = size[0]
							thm = thumbnails[0]['thumbnail_path'] % size
							break
					else:
						thm = thumbnails[0]['thumbnail_path']

					if Path(thm).exists():
						enttype = link_column.capitalize()[:-1]
						data['attachments'].append(
						    {'path': thm, 'name': '%s thumbnail' % enttype}
						)
						return


class ReplyMail(NoteMail):
	"""Send a message to Note author when someone replies to note"""

	def __init__(self, reply, recipients=None, qt_widget=None):
		self.reply = resolve('Reply', reply, joinedload=['Note'])
		super(ReplyMail, self).__init__(self.reply.note, qt_widget)

	def body(self, data):
		data['previous_reply'] = ''
		if data['previous_reply_id']:
			data['previous_reply'] = tmpl.PREVIOUS_REPLY.format(**data)
		note_text = tmpl.NOTE_TEMPLATE.format(**data)

		text = tmpl.REPLY_TEMPLATE.format(rest_of_the_shit=note_text, **data)
		return text, text

	def get_recipients(self, recipients=None):
		# ToDo 2022: Better handling of who receives mails
		if recipients:
			qshot.RAISE_HELL('Not implemented: recipients')
		recipients = recipients or []

		# Reply should first and foremost go to original author of note
		note_author = self.users.get(self.note.author)
		# reply_author = self.users.get(self.reply.author)

		recipients.append(note_author)
		# if note_author != reply_author:
		# 	recipients.append(reply_author)
		return recipients

	def _collect_data(self, **swallow):
		# If this is the FIRST reply to a note we will include the thumbnail and attachments
		attach_images = not self.note.replies
		data = super(ReplyMail, self)._collect_data(
            show_replies=False, attach_images=attach_images, random_text=False
        )
		data.update({
            'reply_author':      self.reply.author,
            'reply_code':        self.reply.code,
            'reply_content':     self.reply.content,
            'reply_id':          self.reply.id,
            'reply_created_at':  self.reply.created_at.strftime('%A, %b %d - %H:%M'),
            'previous_reply_id': None
        })
		return data


def send_note_mail(
    note,
    recipients=None,
    comment='',
    callback=None,
    error_callback=None,
    qthread=False,
    qt_widget=None,
):
	# type: (Note, list, str, callable, callable, bool, QWidget) -> NoteMail
	qthread = False
	mail = NoteMail(note, recipients, comment=comment)
	if qthread and qt_widget:
		mail.send_in_qthread(qt_widget, callback, error_callback)
	else:
		mail.send(callback, error_callback)
	return mail


def send_reply_mail(
    reply,
    recipients=None,
    qthread=False,
    qt_widget=None,
    callback=None,
    error_callback=None,
):
	qthread = False
	mail = ReplyMail(reply, recipients=None, qt_widget=None)
	if qthread:
		mail.send_in_qthread(qt_widget, callback, error_callback)
	else:
		try:
			mail.send(callback, error_callback)
		except Exception as err:
			print(repr(err))
	return mail


'''
class _QtMailThread(object):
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
                    self.sendingMail.emit()
                    try:
                        send_email(self.mail_data)
                        self.mailSent.emit()
                    except Exception as err:
                        qshot.report_exception()
                        self.error.emit(err)

            self.__class__._qthread = SendMailThread
        return self.__class__._qthread
'''


def send_mail(to, subject, body, **kwargs):
	kwargs.update({
        'to':          to,
        'subject':     subject,
        'body':        body,
        'sender':     'Qshot <qshot@qvisten.no>',
        'sending_email_dont_swallow_errors_2023': True
    })
	url = (
        'email/send/qshotmail_azure'
        if kwargs.pop('azure', False)
        else 'email/send/qshotmail'
    )
	return qshot._api_request(url, **kwargs)

def _encode_attachments(attachments):
	from email.mime.image import MIMEImage

	if isinstance(attachments, basestring):
		attachments = [attachments]
	encoded = []
	for i, attach in enumerate(attachments):
		path, name = Path(attach['path']), attach['name']
		if path.exists():
			fp = open(path, 'rb')
			subtype = path.ext2
			img = MIMEImage(fp.read(), _subtype=subtype, name=name)
			fp.close()
			encoded.append(img)
	return encoded

def _escape_html(text):
	if qshot._PY3:
		return text
	else:
		return text.encode('ascii', 'xmlcharrefreplace')