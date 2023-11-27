import qshot
from qshot.qt.window import FunkyDialog
from qshot.qt import QtGui, QtCore
from qshot.qsix import unicode
from qshot.config.projects import project_departments


class ProjectMail(object):
	default_recipients = 'jo@qvisten.no; raymond.kreppene@qvisten.no; qshotmail@gmail.com;'

	shitBalls = {
		'24/7': {
			'recipients': 'hans.kristian.lund@qvisten.no',
			'cc':         default_recipients,
			'shit_to_do': (
				'Please create the project in 24/7,'
				' then reply all to this mail with the id numnber'
			)
		},
		'it':   {
			'recipients': 'support@qvisten.no',
			'cc':         default_recipients,
			'shit_to_do': ''
		},
		'info': {
			'recipients': default_recipients,
			'shit_to_do': (
				'* Testing schmesting'
			)
		}
	}


	main_body = u"""
       {sender_name} has created a new project in Qshot: '{name}'.
	   <br><br>
       {shit_to_do}<br>
       <table>
           <tr><td align=right>  <b>Name:</b>        </td><td> {name}            </td></tr>
           <tr><td align=right>  <b>Code:</b>        </td><td> {code}            </td></tr>
           <tr><td align=right>  <b>Department:</b>  </td><td> {department_name} </td></tr>
           <tr><td align=right>  <b>Type:</b>        </td><td> {project_type}    </td></tr>
           <tr><td align=right>  <b>Technique:</b>   </td><td> {technique}       </td></tr>
           <tr><td align=right>  <b>Brand:</b>       </td><td> {brand}           </td></tr>
           <tr><td align=right>  <b>Year:</b>        </td><td> {year}            </td></tr>
           <tr><td align=right>  <b>FPS:</b>         </td><td> {fps}             </td></tr>
           <tr><td align=right>  <b>Resolution:</b>  </td><td> {resolution}      </td></tr>
           <tr><td align=right>  <b>Description:</b> </td><td> {description}     </td></tr>
       </table>""".strip()

	create_folders = u"""
	    Please create a folder on the server, and corresponding AD group:'
			<br>
			<table>
				<tr><td>  <b>Server Path:</b> </td><td> {path_root}  </td></tr>
				<tr><td>  <b>UNC Path:</b>    </td><td> {path_unc}   </td></tr>
				<tr><td>  <b>Ad Name:</b>     </td><td> {code}       </td></tr>
			</table>
		""".strip()

	dont_create_folders = (
		u"User has NOT requested that any folders be created on the server at this point,\
		but if the need should arise, the expected path is <b>{path_root}</b>"
	)

	def __init__(self, project):
		self.project = project
		#elf.subject = 'New project: {name}'.format(**project)
		#elf.sender = qshot.LoggedInUser.data['name']

	def get_data(self, what, subject='', recipients='', cc='',
				 sender_name='', shit_to_do='', text=''):
		defaults = self.shitBalls[what]
		projectdata = (
			self.project if isinstance(self.project, dict) else self.project.__dict__
		)

		text = text or self.main_body
		if what=='it':
			if self.project['has_server_folder']:
				shit_to_do = '%s<br><br>' % self.create_folders.format(**self.project)
			else:
				shit_to_do = '%s<br><br>' % self.dont_create_folders.format(**self.project)

		department_name = [
		     x['label'] for x in project_departments()
		     if x['value']==self.project.get('department')
		    ]

		text = text.format(
			shit_to_do = shit_to_do or defaults['shit_to_do'].format(**self.project),
			department_name = department_name[0] if department_name else '',
			sender_name = sender_name or qshot.LoggedInUser.data['name'],
			**self.project
		)

		cc = cc or defaults['cc']
		if qshot.LoggedInUser.data['email'] not in cc:
			cc = (cc.strip() + '; ' + qshot.LoggedInUser.data['email']).replace(';;', ';')
		maildata = {
		    'subject':     subject or u'New project: {name}'.format(**self.project),
		    'recipients':  recipients or defaults['recipients'],
		    'cc':          cc,
			'project':     self.project
		}
		maildata['body'] = '<p>%s</p>' % text.format(
			shit_to_do=shit_to_do or defaults['shit_to_do'],
			**projectdata
		)
		return maildata

	def send(self,  subject, recipients, cc='', message_html='', message_text=''):
		#import qshot.api.mail as elektronisk_brev
		return qshot._api_request(
			'email/send',
			body    = message_html or message_text,
			subject = subject,
			to      = recipients,
			cc      = cc
		)




class MailDialog(FunkyDialog):
	sendMail = QtCore.Signal(dict)

	def __init__(self, parent,  project, subject='', recipients='', cc='', body='Eat Me!'):
		super(MailDialog, self).__init__(parent)
		from qshot.entities.project.form.ui import mail_dialog_ui
		self.ui = mail_dialog_ui.Ui_Dialog()
		self.ui.setupUi(self)

		self.ui.subject.setText(subject)
		self.ui.recipients.setText(recipients)
		self.ui.cc.setText(cc)
		self.ui.message.setText(body)

	def values(self):
		return {
			'subject': self.ui.subject.text(),
			'recipients': self.ui.recipients.text(),
			'cc': self.ui.cc.text(),
			'message_html': self.ui.message.toHtml(),
			'message_text': self.ui.message.toPlainText()
		}

	def accept(self):
		values = self.values()
		self.sendMail.emit(values)
		self.close()
