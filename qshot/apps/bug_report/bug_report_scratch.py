#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys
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
##		text.append('<br><hr><br>')
##		text.append(env.split('\n')[0])
##		text.append('<pre><br><hr><br><pre>')
##		text.append('%s - %s' % (socket.gethostname(), str(dt.datetime.now()).split('.')[0]))
		if self.qshot_instance and self.qshot_instance.config_global.error_log:
			text.append(self.qshot_instance.config_global.error_log)
			attachments.append(self.qshot_instance.config_global.error_log)

		screenGrab = QtGui.QPixmap.grabWindow(self.qshot_instance.winId())
		screengrab_file = Path().tempfile(suffix='.png')
		screenGrab.save(screengrab_file)
		attachments.append(screengrab_file.str)

		data.append(('<br><br>'
		            '<b>Qshot:</b> %s<br>'
		            '<b>User:</b> %s<br>'
		            '<b>Hostname: </b>%s<br>'
		            '<b>Date: </b>%s<br>') \
				    % (env.split('\n')[0],
		               os.getenv('USER',os.getenv('USERNAME')),
		               socket.gethostname(),
		               str(dt.datetime.now()).split('.')[0]))

		note = api_note.create(
		                subject = 'qShot: ' + what,
		                content = '\n'.join(text),
		                data = '\n'.join(data),
		                author = qshot.LoggedInUser.name.capitalize(),
		                type = 'bug',
		                ticket = True
		)
		note.commit()
		attach_image(note, screengrab_file)

		show_info_popup(self, 'Submitted bug report')
		self.signal_saved_report.emit(note.id)

		#print note.id

		data.append(qshot.get_environment())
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
		import subprocess

		import qshot.lib.gmail.send_pickled_mail as mail
		mail_py = mail.__file__.replace('.pyc','.py')
		cmd = '"%s" "%s"'%(mail_py, tempfile)

		bat = Path().tempfile(suffix='.bat').write(cmd)
		os.startfile(bat)
		print 'tempfile:', tempfile
		print 'bat:     ', bat


	def show_info_popup(self, message, timeout=2000):
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		self.popup = PopupMessageWidget(self)
		self.popup.showMessage(message, timeout=timeout)

		left_pos = (self.sendButton.width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, self.sendButton.y()+self.sendButton.height()+10))

		QtGui.QApplication.processEvents()
		return self.popup



# NOTE API\ish
def attach_image(note, path):
	#if not filepath_unicode_check(self, path):
	#	return
	attachment = note.attachment or []
	if attachment:
		if isinstance(attachment, basestring):
			attachment = eval(attachment)

	for i, attach in enumerate(attachment):
		if Path(attach[0]['thumbnail_origin']).exists():
			if Path(path).same(attach[0]['thumbnail_origin']):
				print 'Image already added:',path

	thumb = save_thumbnail(note.id, path)

	attachment.append([thumb])
	note.attachment = str(attachment)
	note.commit()


def save_thumbnail(note_id, path):
	import qshot.gui.thumbnail.thumbnail as thumbnail
	reload(thumbnail)
	thumb = thumbnail.save_thumbnail(None, 'Note', note_id, path,
	                                 fit='none', fancy_return=True,
	                                 save_to_database = False)

	# copy sourcefile
	# todo: handle cases where sourcefiles have same stem
	source_copy = thumbnail.copy_source_image('Note', note_id,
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
			print err
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print err
	return thumb

##def filepath_unicode_check(widget, path):
##	#LOG('')
##	try:
##		str(path)
##	except:
##		if any([x in path.lower() for x in (u'æ',u'ø',u'å')]):
##			message =  u'The imågæ ør følder påth cøntåins illægål chåråctærs'
##		else:
##			message =  (u'The image or folder path contains illegal characters.<br>'
##			            'Only use A to Z, underscore, hyphen and numbers')
##
##		try:
##			chars = []
##			for x in path:
##				try:
##					str(x)
##					chars.append(x)
##				except:
##					chars.append(u'<font color=orange>%s</font>'%x)
##			message += '<br><br>' + ''.join(chars)
##		except:
##			pass
##
##		QtGui.QMessageBox.critical(widget, "You KNOW that's not allowed!",
##		                           message, QtGui.QMessageBox.Ok)
##		return False
##	return True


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