import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()


##def main(gallery_id, psdfile, pngfile, note_subject, note_content):
##	gallery_id
##
### create the note
### attach to asssetfile, but what about thumbnail, oh man
### save annotated image
##
##{'assetfiles': 10916,
## 'assets': None,
## 'author': u'Jo',
## 'auto_create_tasks': True,
## 'closed': False,
## 'commit': True,
## 'content': '',
## 'project': {'id': 943, 'type': 'Project'},
## 'sequences': None,
## 'shots': None,
## 'status': '',
## 'step': None,
## 'subject': u'Den store dingsen er bedre enn den lille dingsen',
## 'swallow': {},
## 'takes': None,
## 'tasks': None,
## 'ticket': False,
## 'type': 'todo',
## 'versions': None}

import qshot
from qshot import Path
from qshot.api._base import resolve
from qshot.api.note import create_note, attach_image, save_annotated_image
from qshot.entities.note.note_application import Attachments
Attachments.save_annotated_image

qshot.wing()

##def attach_image(note, filepath, error_callback=None, photoshop_annotated=False, metadata=None):
##	note = resolve('Note', note)
##	##self._log.info(filepath)
##	#reload(note_scratch); note_scratch.attach_image(self, filepath)
##	import qshot.thumbnail_party as thumbnail_party # lazy import
##	##gui = self.app.window
##	##
##	##if not self.app.context.current_note \
##	##   or not self.app.context.current_note['id']:
##	##	from qshot.qt import QtGui, QtCore, Qt
##	##	QtGui.QMessageBox.information(gui, 'Note not saved',
##	##                                      'Notes must be saved before images can be added to them',
##	##                                      QtGui.QMessageBox.Ok)
##	##	return
##	##
##	##note_id = self.app.context.current_note['id']
##
##	##import qshot.qt.widgets.dialogs as qt_dialogs
##	##if not qt_dialogs.filepath_unicode_check(gui, filepath):
##	##	return
##
##	##self.app.setBusyCursor()
##
##	##note = self.app.find_one(note_id)
##
##	attachment = note.attachment or []
##	if attachment: # if note has existing attachments, add this one to the list
##		if isinstance(attachment, basestring):
##			attachment = eval(attachment)
##
##	for i, attach in enumerate(attachment):
##		if Path(attach[0]['thumbnail_origin']).exists():
##			if Path(filepath).same(attach[0]['thumbnail_origin']):
##				msg = ('Image already added: %s' % filepath)
##				if error_callback:
##					error_callback(msg)
##					return
##				else:
##					raise RuntimeError(msg)
##
##	# So far, the actual attachment data is simply the thumbnail dict.
##	# This needs to be changed in order to support video files, Rv sessions
##	# and other file types
##	entry = thumbnail_party.create_note_thumbnail(note, filepath)
##	if metadata:
##		entry['data'] = metadata
##
##	attachment.append([entry])
##	note.attachment = unicode(attachment)
##	note.commit()
##	return note, entry
##
##	##self._form.signal_request_reload.emit(note_id)
##	#self.app.force_reload_damnit()
##	#self.app.setArrowCursor()

##def save_annotated_image(note, attachment, imagepath, photoshop_annotated=False):
##	##self._log.debug('')
##	# Each note may have multiple attachments; match the one we've annotated by
##	# filename. Each attachment is a list, starting with the original, followed
##	# by each annotated version. When we find the matching attachment, we
##	# append it to the end of the list
##	##self.app.setBusyCursor()
##	##note_id = self.app.context.current_note['id']
##	##note = self.app.find_one(note_id)
##
##	all_attachments = eval(note.attachment)
##	specific_attachment_to_update = attachment
##	if isinstance(specific_attachment_to_update, dict):
##		specific_attachment_to_update = [specific_attachment_to_update]
##	attachment = None
##
##	for attached in all_attachments:
##		if (attached[0]['thumbnail_source'] \
##            == specific_attachment_to_update[0]['thumbnail_source']):
##			attachment = attached
##	if not attachment:
##		self.app.setArrowCursor()
##		raise Exception('dkslkdlsdlk')
##
##	# save the attachment, oh but only if scribbling
##	if not photoshop_annotated:
##		import qshot._shameful_hacks as shame
##		tpaths = shame.thumbnail_path_2015('Note',
##                                           note.projectname,
##                                           note.id,
##                                           attached[0]['thumbnail_source'],
##                                           annotated = True)
##		imagepath = tpaths['cache']
##		# Fixme: when calling from gui, make scribble save to a tempdir, then copy the file
##		##imagepath.parent.mkdir()
##		##scribbleWindow.scribbleArea.saveImage(filepath, 'png')
##
##	import qshot.thumbnail_party as thumbnail_party
##	thumb = thumbnail_party.create_note_thumbnail(note, imagepath)
##	thumb['annotated'] = True
##	if photoshop_annotated:
##		thumb['photoshop_annotated'] = True
##
##	attachment.append(thumb)
##	note.attachment = str(all_attachments)
##	note.commit()
##
##	### stupid hack
##	##self.app.force_reload_damnit()
##	###self.app.context._notes = None
##	###self.signal_request_reload.emit(note_id)
##	##self.app.setArrowCursor()


def main(gallery_item, psdfile, pngfile, note_subject, note_content, project=None):
	qshot.wing()
	def error_callback(text):
		print text
	if project is None:
		# fixme: create_note should resolve project (maybe)
		gallery_item = resolve('Assetfile', gallery_item)
		project = gallery_item.project
	note = create_note(assetfiles = gallery_item,
                       auto_create_tasks = True,
                       project = project,
                       subject = note_subject,
                       content = note_content,
                       type = 'todo')

	note, attachment = attach_image(note, pngfile,
                                    error_callback=error_callback,
                                    photoshop_annotated=True,
                                    metadata = {
                                        'psdfile': psdfile
                                    })

	save_annotated_image(note, attachment,
                         pngfile,
                         photoshop_annotated=True)


if __name__=='__main__':
	def error_callback(text):
		print text
		21505

	import datetime as dt
	note = create_note(**{'assetfiles': 21523,
                          'author': u'Jo',
                          'auto_create_tasks': True,
                          'commit': True,
                          'project': {'id': 1185, 'type': 'Project'},
                          'subject': str(dt.datetime.now()),
                          'type': 'todo'})

	note, attachment = attach_image(note, r"H:\My Drive\pix\2018\2-116.jpg",
                                    error_callback=error_callback,
                                    photoshop_annotated=True)

	save_annotated_image(note, attachment,
                         r"C:\Users\jo\Desktop\edit.png",
                         photoshop_annotated=True)
	note




##if __name__=='__main__':
##	json = {u'proxyPath': u's:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18477/photoshop_2018-07-04_14.34.12/t_edwina_joel_lighting_and_shading_with_arnold_for_maya_wk1_1405750059_thumb.png',
##	        u'noteTitle': u'lionoleum',
##	        u'rawPath': u's:/pipeline/qshot_storage2/attachments/qshot_test_project/Assetfile/18477/photoshop_2018-07-04_14.34.12/t_edwina_joel_lighting_and_shading_with_arnold_for_maya_wk1_1405750059_thumb.psd',
##	        u'noteContent': u'vrang vagina i vladivostok',
##	        u'galleryId': 18477,
##	        u'outputScriptPath': u'c:/qvisten_pipeline/qshot-dev/qshot/apps/ps_edit/cmd.py'}
##
##	main(gallery_id=json['galleryId'],
##	     psdfile=json['rawPath'],
##	     pngfile=json['proxyPath'],
##	     note_subject=json['noteTitle'],
##	     note_content=json['noteContent'])