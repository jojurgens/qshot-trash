# -*- coding: utf-8-*-

import os, sys, imp
import json
import pprint
import warnings
warnings.filterwarnings("ignore")

x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()


import qshot
from qshot import Path
from qshot.api._base import resolve
from qshot.api.note import create_note, attach_image, save_annotated_image
from qshot.entities.note.note_application import Attachments
Attachments.save_annotated_image


def create_ps_note(gallery_item, psdfile, pngfile, note_subject, note_content, project=None):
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
	print 'note_id:%s' % note.id

if __name__=='__main__':
	#print 'SKROTSKALLE'
	#qshot.wing()
	import json
	with open(sys.argv[1]) as f:
		data = json.load(f, encoding='utf8')

	create_ps_note(gallery_item = int(data['galleryId']),
	               psdfile = data['rawPath'].replace('/s/pipeline/', 'S:/pipeline/'),
	               pngfile = data['proxyPath'].replace('/s/pipeline/', 'S:/pipeline/'),
	               note_subject = data['noteTitle'],
	               note_content = data['noteContent'])


# Some testing code:
##if __name__=='__main__':
##	def error_callback(text):
##		print text
##		21505
##
##	import datetime as dt
##	note = create_note(**{'assetfiles': 21523,
##                          'author': u'Jo',
##                          'auto_create_tasks': True,
##                          'commit': True,
##                          'project': {'id': 1185, 'type': 'Project'},
##                          'subject': str(dt.datetime.now()),
##                          'type': 'todo'})
##
##	note, attachment = attach_image(note, r"H:\My Drive\pix\2018\2-116.jpg",
##                                    error_callback=error_callback,
##                                    photoshop_annotated=True)
##
##	save_annotated_image(note, attachment,
##                         r"C:\Users\jo\Desktop\edit.png",
##                         photoshop_annotated=True)

##if __name__=='__main__':
##	json = {u'proxyPath': u's:/pipeline/'+ qshot.STORAGE + '/attachments/qshot_test_project/Assetfile/18477/photoshop_2018-07-04_14.34.12/t_edwina_joel_lighting_and_shading_with_arnold_for_maya_wk1_1405750059_thumb.png',
##	        u'noteTitle': u'lionoleum',
##	        u'rawPath': u's:/pipeline/'+ qshot.STORAGE + '/attachments/qshot_test_project/Assetfile/18477/photoshop_2018-07-04_14.34.12/t_edwina_joel_lighting_and_shading_with_arnold_for_maya_wk1_1405750059_thumb.psd',
##	        u'noteContent': u'Vrange Vidar i Vladivostok',
##	        u'galleryId': 18477,
##	        u'outputScriptPath': u'c:/qvisten_pipeline/qshit-dev/qshot/apps/ps_edit/cmd.py'}
##
##	main(gallery_id=json['galleryId'],
##	     psdfile=json['rawPath'],
##	     pngfile=json['proxyPath'],
##	     note_subject=json['noteTitle'],
##	     note_content=json['noteContent'])