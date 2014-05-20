### -*- coding: utf-8-*-
from qshot.gui.pages.details import *

###!/usr/bin/python
##
##import os, time
##tm = time.time()
##import qshot.qt.QtWebKit as QtWebKit
##from qshot.gui.pages.details import *
##from qshot.lib.qpath import Path
##from qshot.qt.widgets.lineEdit import makeDroppable
##import qshot.gui.taskfilters as taskfilters
##import qshot.gui.pages.details_tab as details_tab
##import qshot.config as CONFIG
##TIP = CONFIG._set_tooltip
##
##from qshot.loggers import register_logger, get_logname
##_LOGNAME = get_logname(__file__)
##
##SOLAN_LOCATIONS = (
##		u"Andre siden av juvet",
##		u"Flåklypa sentrum",
##		u"Flåklypa Tidende",
##		u"Frossent elveleie",
##		u"Huset til Reodor",
##		u"Juv",
##		u"Kleppvolds leirplass",
##		u"Langs juvet",
##		u"Leirplass",
##		u"Lia",
##		u"Reodors leirplass",
##		u"Reodors verksted",
##		u"Setra",
##		u"Skogen",
##		u"Slidre",
##		u"Slidre sentrum",
##		u"Toppen",
##		u"Tømmerhoggerkoie",
##		u"Vann",
##	)
##
##PELLE2_LOCATIONS = [
##    u'Bobil',
##    u'Bodø',
##    u'Bodø, Kystvei',
##    u'Bodø, skogholt',
##    u'Fjellfot',
##    u'Fjelltopp',
##    u'I luften over Salten',
##    u'Kystvei',
##    u'Kystvei, Parkinngang',
##    u'Parkhøyde',
##    u'Parkinngang',
##    u'Parkvei',
##    u'Parkvei, inngang',
##    u'Sjø',
##    u'Skogholt']
##
### ------------------------------------------------------------------------------
##
##isinstance(details_tab.DetailsTab, QtGui.QWidget)
##class DetailsTab(details_tab.DetailsTab):
##	#page_type = 'Shot' # a/s
##	__debug = register_logger(_LOGNAME).debug
##
##	_details_config_overides = {
##	    'has_webview': True
##	}
##	def setupGui(self, ui):
##		self.__debug('Shot DetailsTab.setupGui')
##		self.gui = super(DetailsTab, self).setupGui(ui)
##
##		self.__debug('Shot DetailsTab.setupGui - set location')
##		if hasattr(self.gui, 'f_location') and 'solan2' in self.projectname:
##			self.gui.f_location.addItem('')
##			for location in SOLAN_LOCATIONS:
##				self.gui.f_location.addItem(location)
##		elif self.projectname=='pelle2':
##			self.gui.f_location.addItem('')
##			for location in PELLE2_LOCATIONS:
##				self.gui.f_location.addItem(location)
##
##		return self.gui
##
##
##	"""
##	def cmd_startfile(self, lineEdit, parent=False):
##		path = lineEdit.text()
##		if parent:
##			path = os.path.dirname(path)
##		if os.path.exists(path):
##			if path.startswith('//'):
##				path = path.replace('/','\\')
##			os.startfile(path)
##		else:
##			QtGui.QMessageBox.critical(self.gui.details_tabWidget, u'Error',
##		                           ('Could not find file/folder.'),
##			                       QtGui.QMessageBox.Ok)
##
##
##	def cmd_select_folder(self, lineEdit, native=True):
####			curdir = os.path.abspath('.')
####			if startdir:
####				if startdir == 'gui':
####					startdir = self.lineEdit.text()
####				if os.path.exists(startdir):
####					os.chdir(str(startdir))
# how to fix native dialog:
# filename = QtGui.QFileDialog.getOpenFileName(self.widget, 'Select Image', 'S:/');
##		if native:
##			directory = QtGui.QFileDialog.getExistingDirectory()
##		else:
##			fd = QtGui.QFileDialog(None, 'Select Folder', "")
##			#if defaulting to windows My Computer:
##			# '::{20D04FE0-3AEA-1069-A2D8-08002B30309D}'
##			fd.setFileMode(QtGui.QFileDialog.DirectoryOnly)
##			#fd.setOption(QtGui.QFileDialog.DontUseNativeDialog, False)
##			if fd.exec_() == 1:
##				directory = str(fd.selectedFiles().first())
##		#os.chdir(curdir)
##		#if callable(func_se
##		#self.set_project_root(path=directory)
##		lineEdit.setText(directory)#, blockSignals=False, defaultValue=False)
##		#return directory
##	    """
##
####	def set_title(self, rows):
####		if hasattr(self.gui,'title_label'):
####			if self.multi_selected:
####				self.gui.title_label.setText(
####				    '%i %ss selected' % (len(rows), self.page_type))
####			else:
####				if self.page_type=='Project':
####					name, year = rows[0]['name'], rows[0]['year']
####					if year and str(year) not in name:
####						name = '%s (%s)' % (name, year)
####				else:
####					name = rows[0]['code']
####				self.gui.title_label.setText(name)
##"""
##def demo():
##	import qshot.entities.project.page.ui.asset_details_ui as ui
##	from qshot.qt.window import MainWindow
##
##	class Demo(MainWindow):
##		_app_id = ('x', 'y')
##		def __init__(self, parent=None):
##			super(Demo, self).__init__(parent)
##			self.resize(270, 1000)
##
##		def setupUi(self, parent):
##			widget = QtGui.QWidget()
##			self.setCentralWidget(widget)
##
##			gui = ui.Ui_Form()
##			gui.setupUi(widget)
##
##
##			def on_save(x):
##				import pprint
##				text.setHtml('<pre>%s</pre>'%pprint.pformat(x))
##
##			#gui.button_save.clicked.disconnect(gui.save)
##			gui.button_save.clicked[bool].connect(on_save)
##
##
##	Demo.launch(dark=True)
##"""
##
##import datetime
##ENTITY = {'ID': {'code': u'q001.0_s001.0', 'id': 17027L, 'type': 'Shot'},
## '_thumbnail': u"{'filmstrip_sizes': '320', 'thumbnail_sizes': [64, 128, 240, 320, 512, 720], 'version_id': 17027L, 'step': 'comp', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg', 'source_out': 1095L, 'source': Path(u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_comp/v001/q001.0_s001.0_comp_v001.%04d.%s'), 'movie': {'path': u'N:/rulletrappen/editorial/sequences/q001.0/shots/q001.0_s001.0_anim.mov', 'height': 720, 'width': 1280}, 'created_at': datetime.datetime(2014, 2, 26, 10, 29, 0, 75000), 'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg', 'source_in': 1001L, 'thumbnail_sourceframe': None, 'ext': u'jpeg', 'filmstrip_gapsize': 6L, 'filmstrip_frames': 16, 'shot_id': 17027L}",
## 'aspect_ratio': None,
## 'audio': u'N:/rulletrappen/editorial/sequences/q001.0/audio/q001.0_v01.wav',
## 'audio_offset': 100,
## 'audio_offset_frames': 100,
## 'code': u'q001.0_s001.0',
## 'created_at': None,
## 'created_by_id': None,
## 'created_by_str': u"<symbol 'NO_VALUE>",
## 'cut_duration': 95,
## 'cut_in': 1001,
## 'cut_order': None,
## 'cut_out': 1095,
## 'data': None,
## 'description': None,
## 'edit_in': 0,
## 'edit_out': 94,
## 'entity_type': 'Shot',
## 'fps': None,
## 'hello': 'edkw30wm',
## 'id': 17027,
## 'int_ext': None,
## 'location': None,
## 'movie_date': datetime.datetime(2014, 2, 24, 15, 59, 56),
## 'path_root': None,
## 'project': {'code': u'rulletrappen',
##             'id': 487,
##             'name': u'Rulletrappen',
##             'shortname': u'rull',
##             },
## 'project_id': 487,
## 'projectname': u'rulletrappen',
## 'retired': False,
## 'scene_id': 692,
## 'scenename': u'q001.0',
## 'screenplay': None,
## 'seconds': '3.9 sec',
## 'seqname': u'q001.0',
## 'sequence_id': 1653,
## 'sg': None,
## 'status': None,
## 'tasks': [{u'_note_count': None,
##            u'code': u'q001.0_s001.0_anim',
##            u'due_date': datetime.datetime(2014, 1, 29, 17, 0),
##            u'duration_str': u'3h',
##            'entity_type': 'Task',
##            'hello': '393012',
##            u'id': 22590L,
##            'note_count': None,
##            u'projectname': u'rulletrappen',
##            u'shot_id': 17027L,
##            u'start_date': datetime.datetime(2014, 1, 29, 15, 0),
##            u'status': u'fin',
##            u'step': u'anim',
##            u'usernames': u'David'},
##           {u'_note_count': None,
##            u'code': u'q001.0_s001.0_block',
##            u'due_date': datetime.datetime(2014, 1, 20, 12, 0),
##            u'duration_str': u'4h',
##            'entity_type': 'Task',
##            'hello': '393012',
##            u'id': 22357L,
##            'note_count': None,
##            u'projectname': u'rulletrappen',
##            u'shot_id': 17027L,
##            u'start_date': datetime.datetime(2014, 1, 17, 16, 0),
##            u'status': u'fin',
##            u'step': u'block',
##            u'usernames': u'David'},
##           {u'_note_count': None,
##            u'code': u'q001.0_s001.0_comp',
##            u'due_date': None,
##            u'duration_str': u'1h',
##            'entity_type': 'Task',
##            'hello': '393012',
##            u'id': 22653L,
##            'note_count': None,
##            u'projectname': u'rulletrappen',
##            u'shot_id': 17027L,
##            u'start_date': None,
##            u'status': u'ip',
##            u'step': u'comp',
##            u'usernames': u'Steven'},
##           {u'_note_count': u"{'open_comment': 0, 'open': 1, 'open_todo': 1, 'closed': 0, 'open_sticky': 0}",
##            u'code': u'q001.0_s001.0_layout',
##            u'due_date': None,
##            u'duration_str': None,
##            'entity_type': 'Task',
##            'hello': '393012',
##            u'id': 21744L,
##            'note_count': {'closed': 0,
##                           'open': 1,
##                           'open_comment': 0,
##                           'open_sticky': 0,
##                           'open_todo': 1},
##            u'projectname': u'rulletrappen',
##            u'shot_id': 17027L,
##            u'start_date': None,
##            u'status': u'fin',
##            u'step': u'layout',
##            u'usernames': u'Marius'},
##           {u'_note_count': None,
##            u'code': u'q001.0_s001.0_light',
##            u'due_date': datetime.datetime(2014, 2, 3, 10, 30),
##            u'duration_str': u'1h 30m',
##            'entity_type': 'Task',
##            'hello': '393012',
##            u'id': 22547L,
##            'note_count': None,
##            u'projectname': u'rulletrappen',
##            u'shot_id': 17027L,
##            u'start_date': datetime.datetime(2014, 2, 3, 9, 0),
##            u'status': u'fin',
##            u'step': u'light',
##            u'usernames': u'Raymond'},
##           {u'_note_count': None,
##            u'code': u'q001.0_s001.0_render',
##            u'due_date': None,
##            u'duration_str': None,
##            'entity_type': 'Task',
##            'hello': '393012',
##            u'id': 22876L,
##            'note_count': None,
##            u'projectname': u'rulletrappen',
##            u'shot_id': 17027L,
##            u'start_date': None,
##            u'status': u'fin',
##            u'step': u'render',
##            u'usernames': u'Raymond'}],
## 'thumbnail': {'created_at': datetime.datetime(2014, 2, 26, 10, 29, 0, 75000),
##               'ext': u'jpeg',
##               'filmstrip': {'frames': 16,
##                             'gapsize': 6L,
##                             'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
##                             'sizes': '320'},
##               'filmstrip_frames': 16,
##               'filmstrip_gapsize': 6L,
##               'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_filmstrip_%i.jpg',
##               'filmstrip_sizes': '320',
##               'movie': {'height': 720,
##                         'path': u'N:/rulletrappen/editorial/sequences/q001.0/shots/q001.0_s001.0_anim.mov',
##                         'width': 1280},
##               'shot_id': 17027L,
##               'source': Path(u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_comp/v001/q001.0_s001.0_comp_v001.%04d.%s'),
##               'source_in': 1001L,
##               'source_out': 1095L,
##               'step': 'comp',
##               'thumbnail': {'imageHeight': 72,
##                             'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
##                             'sizes': [64, 128, 240, 320, 512, 720],
##                             'sourceframe': None},
##               'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8989//q001.0_s001.0_thumbnail_%i.jpg',
##               'thumbnail_sizes': [64, 128, 240, 320, 512, 720],
##               'thumbnail_sourceframe': None,
##               'version_id': 17027L},
## 'time_of_day': None,
## 'title': None,
## 'updated_at': datetime.datetime(2014, 3, 3, 15, 26, 27),
## 'updated_by_id': None,
## 'updated_by_str': u'raymond',
## 'version_latest': {'ID': {'code': u'q001.0_s001.0_anim_v001',
##                           'id': 8753L,
##                           'type': 'Version'},
##                    '__i3oi230j': '2jseikwj',
##                    '_errors': u'#2:Missing fullres',
##                    '_filetypes': u'jpg',
##                    '_html_summary_dates': '<table><tr><td><b><font color="#808080">Age:</font></b></td><td><font color=#C0C0C0>1 month</font></td></tr>\n<tr><td><b><font color="#808080">Oldest:</font></b></td><td><font color=#C0C0C0>Jan 28, 14</font></td></tr>\n<tr><td><b><font color="#808080">Newest:</font></b></td><td><font color=#C0C0C0>Jan 30, 14</font></td></tr>\n<tr><td><b><font color="#808080">Range:</font></b></td><td><font color=#C0C0C0>1 days</font></td></tr></table>',
##                    '_html_summary_frames': '<table><tr><td><b><font color="#808080">Size:</font></b></td><td><font color=#C0C0C0>36.36 mb</font></td></tr>\n<tr><td><b><font color="#808080">Length:</font></b></td><td><font color=#C0C0C0>195</font></td></tr>\n<tr><td><b><font color="#808080">Missing:</font></b></td><td><font color=#C0C0C0>0</font></td></tr></table>',
##                    '_id_passes': None,
##                    '_render_passes': None,
##                    '_thumbnail': u"{'filmstrip_sizes': '320', 'thumbnail_sizes': '64,128,240,320,512,720', 'version_id': 17027L, 'step': 'comp', 'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8753//q001.0_s001.0_thumbnail_%i.jpg', 'source_out': 1095L, 'created_at': datetime.datetime(2014, 2, 26, 10, 28, 51, 272000), 'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8753//q001.0_s001.0_filmstrip_%i.jpg', 'source_in': 901L, 'thumbnail_sourceframe': None, 'source': Path(u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_anim/v001/q001.0_s001.0_anim_v001.%04d.%s'), 'ext': u'jpg', 'filmstrip_gapsize': 13L, 'filmstrip_frames': 15, 'shot_id': 17027L}",
##                    'age_difference': 1,
##                    'audio': u'N:/rulletrappen/editorial/sequences/q001.0/audio/q001.0_v01.wav',
##                    'audio_offset': 0,
##                    'code': u'q001.0_s001.0_anim_v001',
##                    'comment': None,
##                    'created_at': datetime.datetime(2013, 11, 12, 16, 22, 39),
##                    'created_by_id': None,
##                    'created_by_str': u'jo',
##                    'current': None,
##                    'days': 2,
##                    'entity_type': 'Version',
##                    'equal_length': True,
##                    'errors': [u'Missing fullres'],
##                    'filetypes': [u'jpg'],
##                    'id': 8753,
##                    'id_passes': [],
##                    'length': 195,
##                    'master': True,
##                    'missing_frameranges': u'',
##                    'name': u'v001',
##                    'newest': datetime.datetime(2014, 1, 30, 10, 44, 20),
##                    'oldest': datetime.datetime(2014, 1, 28, 13, 42, 21),
##                    'overshoot': True,
##                    'parent': Path(u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_anim/v001'),
##                    'path_base': u'footage/q001.0/shots/q001.0_s001.0/output_anim/v001/q001.0_s001.0_anim_v001.%04d.%s',
##                    'path_fullres': '',
##                    'path_proxy': u'N:\\rulletrappen\\footage\\q001.0\\shots\\q001.0_s001.0\\output_anim\\v001\\q001.0_s001.0_anim_v001.%04d.jpg',
##                    'path_root': u'N:/rulletrappen',
##                    'path_thumbnail': None,
##                    'path_thumbnail_source': None,
##                    'project': {'code': u'rulletrappen',
##                                       'id': 487L,
##                                       'type': 'Project'},
##                    'project_id': 487,
##                    'projectname': u'rulletrappen',
##                    'render_passes': [],
##                    'retired': False,
##                    'sequence_id': 1653,
##                    'sg': None,
##                    #'shot': Shot(code='q001.0_s001.0', id=17027),
##                    'shot_id': 17027,
##                    'size': '36.36 mb',
##                    'source_in': 901,
##                    'source_out': 1095,
##                    'status': None,
##                    'step': u'anim',
##                    'thumbnail': {'created_at': datetime.datetime(2014, 2, 26, 10, 28, 51, 272000),
##                                  'ext': u'jpg',
##                                  'filmstrip': {'frames': 15,
##                                                'gapsize': 13L,
##                                                'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8753//q001.0_s001.0_filmstrip_%i.jpg',
##                                                'sizes': '320'},
##                                  'filmstrip_frames': 15,
##                                  'filmstrip_gapsize': 13L,
##                                  'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8753//q001.0_s001.0_filmstrip_%i.jpg',
##                                  'filmstrip_sizes': '320',
##                                  'shot_id': 17027L,
##                                  'source': Path(u'N:/rulletrappen/footage/q001.0/shots/q001.0_s001.0/output_anim/v001/q001.0_s001.0_anim_v001.%04d.%s'),
##                                  'source_in': 901L,
##                                  'source_out': 1095L,
##                                  'step': 'comp',
##                                  'thumbnail': {'path': u'S:/pipeline/qshot_storage/thumbnails/Version/8753//q001.0_s001.0_thumbnail_%i.jpg',
##                                                'sizes': [64,
##                                                          128,
##                                                          240,
##                                                          320,
##                                                          512,
##                                                          720],
##                                                'sourceframe': None},
##                                  'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/8753//q001.0_s001.0_thumbnail_%i.jpg',
##                                  'thumbnail_sizes': [64,
##                                                      128,
##                                                      240,
##                                                      320,
##                                                      512,
##                                                      720],
##                                  'thumbnail_sourceframe': None,
##                                  'version_id': 17027L},
##                    'updated_at': datetime.datetime(2014, 3, 3, 15, 26, 27),
##                    'updated_by_id': None,
##                    'updated_by_str': u'raymond'},
## 'versions': 'deferred_load'}
##
##def launch(owner=''):
##	#app = QtGui.QApplication([])
##	class Daddy(object):
##		config_page = {'app_id': ('qScripts', 'qShot_2.1'),
##		               'auto_load': False,
##		               'classes2': {},
##		               'config overrides hello': 'c:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_1/qshot/entities/shot/page\\shot_page.pyc',
##		               'config_global': {'_parent': None,
##		                                 '_saved_settings': {'last_version_used': '2010'},
##		                                 'error_log': '',
##		                                 'initial_page': 'Help',
##		                                 'initial_project': {'code': 'knutsen',
##		                                                     'id': 408,
##		                                                     'name': 'Knutsen & Ludvigsen',
##		                                                     'project_type': 'Short Film',
##		                                                     'status': 'ip',
##		                                                     'type': 'Project'},
##		                                 'last_version_used': '2010',
##		                                 'main_window': {'geometry': None, 'state': None},
##		                                 'mainwindow_instance': None,
##		                                 'pages': {'Asset': {}, 'Assetfile': {}, 'Cut': {},
##		                                           'Help': {}, 'MyTasks': {}, 'Note': {}, 'Overview': {},
##		                                           'Project': {}, 'Sequence': {}, 'Shot': {}, 'Take': {},
##		                                           'Task': {}, 'Ticket': {}, 'User': {},
##		                                           'Version': {}},
##		                                 'playback': {'audio': True,
##		                                              'audio_offset': 0,
##		                                              'format': 'proxy',
##		                                              'fullscreen': False,
##		                                              'quicktime_in_rv': True,
##		                                              'rvpush': 'set'},
##		                                 'task_display': {'show_assigned_omit': False,
##		                                                  'show_assigned_waiting': False,
##		                                                  'show_time_range': True,
##		                                                  'show_unassigned_omit': False,
##		                                                  'show_unassigned_waiting': False},
##		                                 'widgets': {}},
##		               'gridConfig': {'acceptDropXXX': True,
##		                              'enableDragXXX': False,
##		                              'initialView': '',
##		                              'thumbnailRatio': 1.777777},
##		               'has_add_entity': False,
##		               'has_details': False,
##		               'has_details_tabXXX': True,
##		               'has_notes': True,
##		               'has_open_dir': False,
##		               'has_sidebar': True,
##		               'has_subtabs': True,
##		               'has_tabs': True,
##		               'has_text_search': True,
##		               'has_toolbar': True,
##		               'initialView': '',
##		               'main_area_tabs': True,
##		               'name': 'knutsen-Shot',
##		               'page_type': 'Shot',
##		               'project': None,
##		               'projectname': 'knutsen',
##		               'sidebar_width': 280,
##		               'textsearch_delay': 0.59999999999999998,
##		               'viewLayout_box': True,
##		               'viewLayout_card': True}
##
##	#from qshot.sql.model import Shot
##	#shots = Shot.find(Shot.projectname=='rulletrappen', Shot.seqname=='q001.0')
##
##	import sys
##	import qshot.qt.launch
##	import qshot.qt.darkscheme
##
##	daddy = Daddy()
##	if 'maya' in sys.executable.lower():#,'nuke','hiero','rv'):
##		parent_window = qshot.qt.launch.getMayaWindow()
##	else:
##		parent_window = None
##		app = QtGui.QApplication([])
##
##	window = QtGui.QMainWindow(parent_window)
##	widget = DetailsTab(window,
##                        page_type='Shot',
##                        projectname='rulletrappen',
##                        DADDY=daddy,
##                        standalone=True)
##	window.setCentralWidget(widget)
##	widget.set_entity(ENTITY)
##	qshot.qt.darkscheme.applyScheme(widget)
##	window.resize(1000, 1000)
##	window.show()
##
##	if sys.executable =='maya':
##		return window
##	else:
##		app.exec_()
##
####	else:
####		qshot.qt.launch.launch(DetailsTab, None,
####			                   page_type='Shot',
####			                   projectname='rulletrappen',
####			                   DADDY=daddy,
####			                   standalone=True)
##
####
####	widget = DetailsTab(None, 'Shot', 'rulletrappen', daddy, standalone=True)
####	widget.set_entity(ENTITY)
####	import qshot.qt.launch
####	qshot.qt.darkscheme.applyScheme(widget)
####	widget.show()
####	print 'Showed thing in',time.time()-tm
####	app.exec_()
##
##
##if __name__=='__main__':
##	launch()