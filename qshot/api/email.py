# -*- coding: utf-8-*-
print 2929
import qshot
import datetime
print 30938398
REPLY_TEMPLATE = u"""
<p>{ reply[content] } </p>
<p>{ reply[author] } {datestr}</p>
<div><a href="https://electricputty.shotgunstudio.com/page/email_link?entity_id=1112&entity_type=Note" target="_blank">{note_subject}</a></div>
<table>
  <tbody>
    <tr>
      <td><strong>Project</strong>:</td>
      <td><a href="https://electricputty.shotgunstudio.com/page/email_link?entity_id=1310&entity_type=Project" target="_blank">{ project[code] }</a></td>
    </tr>
    <tr>
      <td><strong>Created by</strong>:</td>
      <td><a href="https://electricputty.shotgunstudio.com/page/email_link?entity_id=815&entity_type=ApiUser" target="_blank">{ note[author }</a></td>
    </tr>
    <!--
    <tr>
      <td><strong>To</strong>:</td>
      <td>{recipient}</td>
    </tr>
    <tr>
      <td><strong>Cc</strong>:</td>
      <td></td>
    </tr>
    -->
    <tr>
      <td><strong>Date Created</strong>:</td>
      <td>Tue, Dec 22 15, 10:44:38am UTC</td>
    </tr>
    <tr>
      <td><strong>Type</strong>:</td>
      <td>{ note[type] }</td>
    </tr>
    <tr>
      <td><strong>Status</strong>:</td>
      <td>opn (Open)</td>
    </tr>
  </tbody>
</table>
<br>
<a href="https://electricputty.shotgunstudio.com/page/email_link?entity_id=1112&entity_type=Note" target="_blank">Reply to this note</a><br>
<br>
<div>
  <div>Links:</div>
</div>
<div><a href="qshot://hakkebakke/Asset/code=Claus" target="_blank">Asset:  benny</a></div>
<table>
  <tbody>
    <tr>
      <td><strong>Status</strong>:</td>
      <td>wtg (Waiting to Start)</td>
    </tr>
  </tbody>
</table>
<div><a href="qshot://odd/Task/id=56265" target="_blank">Task:  sketch</a></div>
<table>
  <tbody>
    <tr>
      <td><strong>Status</strong>:</td>
      <td>ip (In Progress)</td>
    </tr>
  </tbody>
</table>
<div>
  <div>Attachments:</div>
</div>
<div><a href="https://electricputty.shotgunstudio.com/page/email_link?entity_id=3090&entity_type=Attachment" target="_blank">screencapture__j4ski.png</a></div>
<p>&nbsp;</p>
"""


def send_reply_mail(data):
	"""
	Send a message to Note author when someone replies to note

	Very hacky, and tightly coupled with gui.
	Will be cleaned up and decoupled in Qshot 3"""
##	from qshot.sql.model import Note, Reply
##	import qshot.entities.user.find as find_user
##
##	note = Note.find_one(Note.id==note_id, joinedload=['replies'])
##
##	users = dict((usr['shortname'], usr)
##                 for usr in find_user.CachedQueries().users)
##	note_author = users.get(note.author)
##	if not note_author:
##		return
##	note_author_mail = 'jojurgens@gmail.com'
	note_author_mail = 'jo@qvisten.no'


	SUBJECT = '{0} replied to note on {1} {2} - {3}'\
	    .format(qshot.LoggedInUser.name.capitalize(),
	            data['linked_entity_type'],
	            data['link_code'],
	            data['subject'])

	BODY = REPLY_TEMPLATE.format(**data)

	mail = {
        'recipient':  note_author_mail,
        'author':     'Bobby Bang',#qshot.LoggedInUser.name.capitalize(),
        #'attachments': attachments,
        'subject':    SUBJECT,
        'text':       BODY,
        'data':       BODY
    }
	print mail
##	from qshot.apps.bug_report.bug_report_scratch import SendMailThread
##	widget.send_mail_thread = SendMailThread(widget, **mail)
##	widget.send_mail_thread.start()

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

	        'reply': {'author': 'Jo',
	                  'code': '2016-01-14 21:55:35.180000',
	                  'content': 'asdasdasd',
	                  'created_at': datetime.datetime(2016, 1, 14, 21, 55, 35),
	                  'id': 749}}

	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = QtGui.QWidget()
	send_reply_mail(data)
	print 'Did dingdang'