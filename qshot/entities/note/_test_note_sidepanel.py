from __future__ import print_function
import datetime
import qshot
from qshot.qt import QtCore, QtGui,Qt
from qshot.thumbnail.config_thumbnail import THUMBNAIL_SIZES
THUMBNAIL_SIZES_STR = ','.join(map(str, THUMBNAIL_SIZES))

PROJECT = {'code': u'knutsen',
           'id': 408,
           'status': u'Active',
           'technique': u'3d'}
NOTES = [
  {'ID': {'code': u'Regi_Feedback', 'id': 5990L, 'type': 'Note'},
  '_thumbnail': (u"{{'filmstrip_sizes': '320', 'thumbnail_sizes': '{}', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/12547//q005.0_s001.0_thumbnail_%i.jpg',"
				 u" 'source_out': 1136L, 'created_at': datetime.datetime(2014, 9, 8, 22, 43, 25, 174000), 'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/"
				 u"12547//q005.0_s001.0_filmstrip_%i.jpg', 'source_in': 987L, 'thumbnail_sourceframe': 1057, 'source': Path(u'N:/knutsen/footage/q005.0/shots/q005.0_s001.0/"
				 u"output_sim/v001/q005.0_s001.0_sim_v001.%05d.%s'), 'ext': u'jpg', 'filmstrip_gapsize': 10L, 'filmstrip_frames': 15}}").format(THUMBNAIL_SIZES_STR),
  'attachment': None,
  'author': u'Hege',
  'closed': True,
  'code': u'Regi_Feedback',
  'content': u'Knutsen ser senere mot Ludvigsen - han alene litt med lyden f\xf8rst. S\xe5 ser han p\xe5 Ludvigsen s\xe5 kommer handen senere.\n\nSe om det fungerer med kamera vinkel at han st\xe5r.\n\nKlokken er litt for overdrevent stor - dersom der er en scale attributt p\xe5 klokke props s\xe5 ta den ned til ca halvparten.',
  'created_at': datetime.datetime(2014, 3, 31, 16, 19, 32),
  'created_by_id': None,
  'created_by_str': u'Hege',
  'data': None,
  'entity_type': 'Note',
  'id': 5990,
  'link_code': u'q005.0_s001.0',
  'linked_entity_type': u'Shot',
  'priority': None,
  'project': PROJECT,
  'project_id': 408,
  'projectname': u'knutsen',
  'replies': [{'ID': {'code': u'2014-05-08 09:25:21.766000',
                      'id': 98L,
                      'type': 'Reply'},
               'author': u'Morten',
               'code': u'2014-05-08 09:25:21.766000',
               'content': u'done',
               'created_at': datetime.datetime(2014, 5, 8, 9, 25, 21),
               'created_by_id': None,
               'created_by_str': u'Morten',
               'entity_type': 'Reply',
               'id': 98,
               'note_id': 5990,
               'retired': False,
               'sg': None,
               'status': None,
               'updated_at': None,
               'updated_by_id': None,
               'updated_by_str': None,
               'written_by': None}],
  'retired': False,
  'sg': None,
  'status': None,
  'step': u'block',
  'subject': u'Regi Feedback',
  'type': u'todo',
  'updated_at': datetime.datetime(2014, 10, 10, 1, 48, 27),
  'updated_by_id': None,
  'updated_by_str': u'qclean(note_set_thumbnail)',
  'written_by': None},
 {'ID': {'code': u'Handholdt_kamera', 'id': 8524L, 'type': 'Note'},
  '_thumbnail': u"{'filmstrip_sizes': '320', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/12547//q005.0_s001.0_thumbnail_%i.jpg', 'source_out': 1136L, 'created_at': datetime.datetime(2014, 9, 8, 22, 43, 25, 174000), 'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/12547//q005.0_s001.0_filmstrip_%i.jpg', 'source_in': 987L, 'thumbnail_sourceframe': 1057, 'source': Path(u'N:/knutsen/footage/q005.0/shots/q005.0_s001.0/output_sim/v001/q005.0_s001.0_sim_v001.%05d.%s'), 'ext': u'jpg', 'filmstrip_gapsize': 10L, 'filmstrip_frames': 15}",
  'attachment': u"[[{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12_(01).png', 'thumbnail_source_date': '2014-10-12 01:42:40', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/8524/screengrab_joju_2014-10-12_(01).png', 'thumbnail_source_filesize': 227.72, 'thumbnail_fit': 'none', 'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/8524/screengrab_joju_2014_10_12__01__2014_10_12_01_42_41.png'), 'thumbnail_source_dimensions': (319, 511), 'filmstrip': {}, 'thumbnail_date': '2014-10-12 01:42:41', 'thumbnail': {'origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12_(01).png', 'source': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12_(01).png', 'source_date': '2014-10-12 01:42:40', 'fit': 'none', 'sizes': [(320, 320)], 'date': '2014-10-12 01:42:41', 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/8524/thumbnail_320.png', 'source_dimensions': (319, 511), 'source_filesize': 227.72}}], [{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12_(02).png', 'thumbnail_source_date': '2014-10-12 01:42:49', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/8524/screengrab_joju_2014-10-12_(02).png', 'filmstrip': {}, 'thumbnail_source_filesize': 133.37, 'thumbnail_fit': 'none', 'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/8524/screengrab_joju_2014_10_12__02__2014_10_12_01_42_50.png'), 'thumbnail_date': '2014-10-12 01:42:50', 'thumbnail': {'origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12_(02).png', 'fit': 'none', 'sizes': [(320, 320)], 'source_dimensions': (386, 189), 'source': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12_(02).png', 'source_date': '2014-10-12 01:42:49', 'date': '2014-10-12 01:42:50', 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/8524/thumbnail_320.png', 'source_filesize': 133.37}, 'thumbnail_source_dimensions': (386, 189)}]]",
  'author': u'Rune',
  'closed': False,
  'code': u'Handholdt_kamera',
  'content': u'Legge til h\xe5ndholdt kamera i hele sekvensen',
  'created_at': datetime.datetime(2014, 10, 8, 14, 15, 1),
  'created_by_id': None,
  'created_by_str': u'Rune',
  'data': None,
  'entity_type': 'Note',
  'id': 8524,
  'link_code': u'q005.0_s001.0',
  'linked_entity_type': u'Shot',
  'priority': None,
  'project': PROJECT,
  'project_id': 408,
  'projectname': u'knutsen',
  'replies': [],
  'retired': False,
  'sg': None,
  'status': None,
  'step': u'layout',
  'subject': u'H\xe5ndholdt kamera',
  'type': u'sticky',
  'updated_at': datetime.datetime(2014, 10, 12, 1, 42, 50),
  'updated_by_id': None,
  'updated_by_str': u'Jo',
  'written_by': None},
 {'ID': {'code': u'sdsdsdsd', 'id': 8634L, 'type': 'Note'},
  '_thumbnail': u"{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12.png', 'thumbnail_source_date': '2014-10-12 01:42:28', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/8634/screengrab_joju_2014-10-12.png', 'thumbnail_source_filesize': 837.46, 'thumbnail_fit': 'none', 'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/8634/screengrab_joju_2014_10_12_2014_10_12_01_42_29.png'), 'thumbnail_source_dimensions': (1047, 487), 'filmstrip': {}, 'thumbnail_date': '2014-10-12 01:42:29', 'thumbnail': {'origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12.png', 'source': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12.png', 'source_date': '2014-10-12 01:42:28', 'fit': 'none', 'sizes': [(320, 320)], 'date': '2014-10-12 01:42:29', 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/8634/thumbnail_320.png', 'source_dimensions': (1047, 487), 'source_filesize': 837.46}}",
  'attachment': u"[[{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12.png', 'thumbnail_source_date': '2014-10-12 01:42:28', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/8634/screengrab_joju_2014-10-12.png', 'filmstrip': {}, 'thumbnail_source_filesize': 837.46, 'thumbnail_fit': 'none', 'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/8634/screengrab_joju_2014_10_12_2014_10_12_01_42_29.png'), 'thumbnail_date': '2014-10-12 01:42:29', 'thumbnail': {'origin': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12.png', 'fit': 'none', 'sizes': [(320, 320)], 'source_dimensions': (1047, 487), 'source': 'c:\\\\users\\\\joju\\\\appdata\\\\local\\\\temp\\\\screengrab_joju_2014-10-12.png', 'source_date': '2014-10-12 01:42:28', 'date': '2014-10-12 01:42:29', 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/8634/thumbnail_320.png', 'source_filesize': 837.46}, 'thumbnail_source_dimensions': (1047, 487)}]]",
  'author': u'Jo',
  'closed': False,
  'code': u'sdsdsdsd',
  'content': None,
  'created_at': datetime.datetime(2014, 10, 12, 1, 42, 7),
  'created_by_id': None,
  'created_by_str': u'Jo',
  'data': None,
  'entity_type': 'Note',
  'id': 8634,
  'link_code': u'q005.0_s001.0',
  'linked_entity_type': u'Shot',
  'priority': None,
  'project': PROJECT,
  'project_id': 408,
  'projectname': u'knutsen',
  'replies': [],
  'retired': False,
  'sg': None,
  'status': None,
  'step': None,
  'subject': u'sdsdsdsd',
  'type': u'todo',
  'updated_at': datetime.datetime(2014, 10, 12, 1, 42, 29),
  'updated_by_id': None,
  'updated_by_str': u'Jo',
  'written_by': None},
 {'ID': {'code': u'asdasdf', 'id': 8635L, 'type': 'Note'},
  '_thumbnail': u"{'filmstrip_sizes': '320', 'thumbnail_sizes': '64,128,240,320,512,720', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/12547//q005.0_s001.0_thumbnail_%i.jpg', 'source_out': 1136L, 'created_at': datetime.datetime(2014, 9, 8, 22, 43, 25, 174000), 'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/12547//q005.0_s001.0_filmstrip_%i.jpg', 'source_in': 987L, 'thumbnail_sourceframe': 1057, 'source': Path(u'N:/knutsen/footage/q005.0/shots/q005.0_s001.0/output_sim/v001/q005.0_s001.0_sim_v001.%05d.%s'), 'ext': u'jpg', 'filmstrip_gapsize': 10L, 'filmstrip_frames': 15}",
  'attachment': None,
  'author': u'Jo',
  'closed': False,
  'code': u'asdasdf',
  'content': u'asdfasdfsdf',
  'created_at': datetime.datetime(2014, 10, 12, 1, 46, 3),
  'created_by_id': None,
  'created_by_str': u'Jo',
  'data': None,
  'entity_type': 'Note',
  'id': 8635,
  'link_code': u'q005.0_s001.0',
  'linked_entity_type': u'Shot',
  'priority': None,
  'project': PROJECT,
  'project_id': 408,
  'projectname': u'knutsen',
  'replies': [],
  'retired': False,
  'sg': None,
  'status': None,
  'step': None,
  'subject': u'Butt Stallion',
  'type': u'todo',
  'updated_at': datetime.datetime(2014, 10, 12, 1, 46, 3),
  'updated_by_id': None,
  'updated_by_str': u'Jo',
  'written_by': None}]


SHOT = {
    'code':'08_a-team_003',
    'entity_type': 'Shot',
    'id': 1759,
    'project': PROJECT,
    'notes': NOTES
}


def make_horizontal_layout2(noteWidget):
	editWidget = noteWidget.edit_area
	editGui = noteWidget.edit_area.gui

	#doubleWidget = QtGui.QWidget()
	#if doubleWidget != 1:
	#	lay = QtGui.QHBoxLayout()
	#	doubleWidget.setLayout(lay)

	leftWidget = noteWidget.edit_area.mainWidget1
	leftLayout = leftWidget.layout()
##		if widgetLeft!=1:
##			#widgetLeft.setStyle-Sheet('background-color:darkCyan')
##			widgetLeft.setFixedWidth(400)
##			layLeft = QtGui.QVBoxLayout()
##			if layLeft!=1:
##				widgetLeft.setLayout(layLeft)
	leftLayout.insertWidget(0, noteWidget.title_label)
	leftLayout.insertWidget(1, noteWidget.noteGrid.VIEW)
	leftLayout.addWidget(noteWidget.show_closed_notes_checkBox)
	leftLayout.addWidget(noteWidget.openCloseButtons)
##
##			lay.addWidget(widgetLeft)
##
##		# edit area
##		editWidget2 = noteWidget.note_edit_0_frame#QtGui.QWidget()
##		if editWidget2!=1:
##			#editWidget2.setStyle-Sheet('background-color:darkGreen')
##			#editLayout = QtGui.QVBoxLayout()
##			editLayout  = editWidget2.layout()
##			##editWidget2.setLayout(editLayout)
##			lay.addWidget(editWidget2)
##			if editLayout!=1:
##				# the main note edit area
##				#editLayout.addWidget(noteWidget.note_edit_0_frame)
##				# spacer
##				editLayout.addItem(
##					QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding))
##				# buttons
##				editLayout.addWidget(QtGui.QPushButton('kuk'))
##
##		# fix stupid picture attachment boxes
##		pictureBoxLayout = QtGui.QVBoxLayout()
##		if pictureBoxLayout!=1:
##			lay.addLayout(pictureBoxLayout)
##			for butt in editWidget.picture_boxes:
##				butt.setVisible(True)
##				butt.setText('sdskdj')
##				pictureBoxLayout.addWidget(butt)
##
##
##	noteWidget.title_label.hide()
##	#editGui.label.hide()
##	#editGui.label_2.hide()
##	#editGui.line_23.hide()
##	#noteWidget.retainSpacingWidget.hide()
##
##	return doubleWidget

def adjust_horizontal_panel(note_widget):
	leftWidget = note_widget.edit_area.gui.mainWidget1
	leftLayout = leftWidget.layout()
	leftLayout.insertWidget(0, note_widget.title_label)
	leftLayout.insertWidget(1, note_widget.noteGrid.VIEW)
	leftLayout.addWidget(note_widget.show_closed_notes_checkBox)
	leftLayout.addWidget(note_widget.openCloseButtons)

if __name__=='__main__':
	import time
	tm = time.time()
	config_page = {'app_id': ('qScripts', 'qShot_2.3'),
		           'gridConfig': {'enableDragXXX': True,
		                          'initialView': '',
		                          'thumbnailRatio': 1.7777777699999999},
	               'name': 'Shot',
	               'page_type': 'Shot',
	               'projectname': 'knutsen',
	               #'viewLayout_box': 1,
	               #'viewLayout_card': 1
	               }
	import qshot.config as CONFIG
	from qshot.qt.launch import launch
	from qshot.qt.darkscheme import applyScheme
	from qshot.entities.note.note_sidepanel import *

	qapp = QtGui.QApplication([])

	def build_bitch(horizontal, pos):
		CONFIG.NOTE_HORIZONTAL = horizontal
		note_widget = NoteWidget(parent=None, config_page=config_page, DEMO=True)
		note_widget.resize(400, 800)
		note_widget.setWindowTitle('Notes')
		applyScheme(note_widget)
		note_widget.show()

		note_widget.load('Shot', SHOT)
		note_widget.noteGrid.load_notes(NOTES)

		if horizontal:
			note_widget.noteGrid.load(SHOT['notes'])
		#w = make_horizontal_layout2(note_widget)
		note_widget.move(pos, 100)
		note_widget.show()
		if horizontal:
			adjust_horizontal_panel(node_widget)
			note_widget.resize(900, note_widget.height())

	build_bitch(False, 1500)
	#build_bitch(True, 800)
	print('BUILD', round(time.time()-tm, 3))
	qapp.exec_()