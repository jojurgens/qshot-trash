#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
import qshot
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
from qshot import Path
QtCore, QtGui = Qc, Qu

import qshot.icons2 as qicons
import qshot.icons2 as qicons2
from qshot.qt.qthelpers import makeAction
import qshot.loggers
import qshot.config as CONFIG
import qshot.gui.menus
import qshot.entities.shot.page.shot_actions as shot_actions
import qshot.help as qhelp
if CONFIG.debug['reload_menu']:
	reload(qshot.gui.menus)


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	#def add_column_specific_actions(self):
	#	'''Show extra menu items if it is defined for selected column'''


	def add_items(self):
		self.__debug('')

##		self.addSeparator()
##		if self.first.columnConfig.code == 'assets':
##			import qshot.gui.titsEditor as tits
##			self.makeAction("Copy Assets",
##				            lambda: tits.menu_copy_assets(self),
##				            icon = qicons2.Icon(r"C:\qvisten_pipeline\qshot\qshot\ui\icons_gui\actions\copy.png"))
##			self.makeAction("Paste Assets",
##				            lambda: tits.menu_paste_assets(self),
##				            icon = qicons2.Icon(r"C:\qvisten_pipeline\qshot\qshot\ui\icons_gui\actions\paste.png"))
##			self.makeAction("Clear Assets",
##				            lambda: tits.menu_clear_assets(self),
##				            icon = qicons.actions.clear_small)
##			self.addSeparator()

		self.makeAction("Load All Shots in Sequence",
	                    self.load_siblings,
	                    icon = qicons2.arrow.thin_right_12)
		if self.first.sourcedata['project'].get('technique').lower()=='stop motion':
			self.addSeparator()
			#shot_actions._create_xsheets_action(self)
			shot_actions._create_take_action(self)
			self.addSeparator()

		self.setup_version_actions()
		self.setup_path_actions()
		self.addSeparator()

		self.addActions_export()
		editMenu = self.addActions_editShot()
		editMenu.addSeparator()
		makeAction(editMenu, "Delete Shot",
		           self.retire,
		           qicons2.actions.kill,
		           tooltip = qhelp.delete_shot)

	def setup_version_actions(self):
		self.makeAction('Search for new versions',
	                    self.scan_versions,
	                    qicons2.actions.search)

	def addActions_export(self):
		if qshot.USERNAME not in ('jo','carl'):
			return
		xmenu = QtGui.QMenu(self)
		xmenu.setTitle('Export')
		#xmenu.setIcon(qicons.shotgun.dlvr.getQIcon())
		xmenu.setIcon(qicons2.apps.quicktime.getQIcon())
		self.addAction(xmenu.menuAction())
##		makeAction(xmenu, "MovieDrop...",
##		           lambda: shot_actions.showExportMovieWindow(self),
##		           icon = qicons2.apps.quicktime)
		makeAction(xmenu, "Batch Export Selected to Quicktime",
		           lambda: shot_actions.batchExportMoviesWindow(self, selectedOnly=True),
		           icon = qicons2.apps.qube)
		makeAction(xmenu, "Batch Export All to Quicktime",
		           lambda: shot_actions.batchExportMoviesWindow(self, selectedOnly=False),
		           icon = qicons2.apps.qube)
##		makeAction(xmenu, "Batch Export Selected to Quicktime (comp)",
##		           lambda: shot_actions.batchExportMovies(self, 'comp'),
##		           icon = qicons2.apps.qube)
##		makeAction(xmenu, "Batch Export Selected to Quicktime (render)",
##		           lambda: shot_actions.batchExportMovies('render'),
##		           icon = qicons2.apps.qube)

	def addActions_editShot(self):
		editMenu = QtGui.QMenu(self)
		editMenu.setTitle('Edit Shots')
		self.addAction(editMenu.menuAction())
		makeAction(editMenu, 'Move Selected to Sequence...',
	               lambda: shot_actions.move_to_sequence(self),
	               qicons.view.stack_123.getQIcon())
		makeAction(editMenu, 'Set Sequence Prefix...',
	               lambda: shot_actions.set_sequence_prefix(self),
	               qicons.view.stack_123.getQIcon())
		makeAction(editMenu, 'Renumber Shots...',
	               lambda: shot_actions.rename_shots(self),
	               qicons.view.stack_123.getQIcon())
		editMenu.addSeparator()
		makeAction(editMenu, 'Apply Audio...',
	               lambda: shot_actions.apply_audio(self),
	               qicons.filetypes.wav.getQIcon(),
		           tooltip = ("Apply a single audio file to selected shots,\n"
		                      "and set 'Audio offset' to match 'Edit In'"))

		return editMenu



	def load_siblings(self, *x):
		seqs = [s.sourcedata['seqname'] for s in self.selected]
		self.signal_command.emit('jump_to', {'what': 'Shot', 'sequences': seqs})

	def open_version_folders(self, versions): # 58ej31 - this function exists in two places
		# todo: move to cmd_open_dir?
		if len(versions)>10:
			self.signal_show_message.emit('warn', 'Too many folders selected',
		                                  'Can\'t open more than 10 folders at a time')
			return

		missing = []
		for version in versions:
			pth = Path(version['path_root'],
		               version['path_base']).parent
			if pth.exists():
				pth.startfile()
			else:
				missing.append(pth)
			if missing:
				missing = sorted(set(missing))
				s = ['','s'][len(missing)>1]
				self.signal_show_message.emit('warn', 'Not found',
				                              'Could not find folder%s:\n%s' \
				                             % (s, '\n'.join(missing)))


	def search_for_takes_hacky(self):
		self.parent().setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(10000, lambda: self.parent().setCursor(Qt.ArrowCursor))

		import qshot.programs.dragon.scan_scene as scan
		reload(scan)
		for sl in self.selected:
			scan.find_takes([sl.sourcedata])
		self.signal_command.emit('reload_subtab', {'tab': 'Take'})#, 'processEvents':True})
		#QtGui.QApplication.processEvents()
		#scan.find_takes([x.sourcedata for x in self.selected])
		self.parent().setCursor(Qt.ArrowCursor)


	def scan_versions(self):
		import qshot.gui.misc
		qshot.gui.misc.scan_versions(self.selected)
		self.signal_show_message.emit('info', 'Searching',
	                    ('Searching for renders. \n'
	                     'Refresh the shotlist when the command window closes'))


	def setup_path_actions(self):
		self.__debug('')
		import qshot.projectpaths.projectpaths as prp

		d = self.first['sourcedata']
		if d['projectname']=='solan2':
			return

##		self.folderMenu = FolderMenu(self)
##		shotOpenAction = self.folderMenu._open_shotfolder_action()
##		self.addAction(shotOpenAction)
##		self.addMenu(self.folderMenu)
		self.addSeparator()
		#self.setup_folder_actions()
##		self.setup_quicktime_actions()
##		if 'maya' in sys.executable:
##			#self.setup_nuke_actions()
##			self.setup_maya_actions()
##		else:
##			#self.setup_maya_actions()
##			self.setup_nuke_actions()

##		else:
##			import qshot.solan.solan_projectpaths as prp
##			projectpaths = prp.SolanProjectPaths(seqname=d['seqname'],
##						                         shotname=shotname)
##
##			compdir = projectpaths.get('compdir')
##			self.make_folder_action('Comp',
##						            lambda x: self.open_dir(compdir, False))
##
##			if d['image_sequence'] and 'comp' in d['image_sequence']: # ugly hack
##				comp_output = d['image_sequence']
##			else:
##				comp_output = projectpaths.get('image_sequence_comp').parent
##
##			self.make_folder_action('Comp output',
##						            lambda x: self.open_dir(comp_output))



##	def setup_quicktime_actions(self):
##		self.__debug('')
##		folders_submenu = QtGui.QMenu(self)
##		folders_submenu.setTitle('Quicktime')
##		folders_submenu.setIcon(qicons2.filetypes.mov.getQIcon())
##		self.addAction(folders_submenu.menuAction())
##		getpath = self.projectpaths.get
##
##		for name, key, path in (
##	        ('Shot Anim movie',  'movie_shot_anim',   getpath('movie_shot',step='block')),
##	        ('Shot Render movie','movie_shot_render', getpath('movie_shot',step='light')),
##	        ('Shot Comp movie ', 'movie_shot_comp',   getpath('movie_shot',step='comp')),
##	        ('','',''),
##	        ('Seq Anim movie',  'movie_seq_anim',   getpath('movie_sequence',step='block')),
##	        ('Seq Render movie','movie_seq_render', getpath('movie_sequence',step='light')),
##	        ('Seq Comp movie ', 'movie_seq_comp',   getpath('movie_sequence',step='comp'))):
##			if name == '':
##				folders_submenu.addSeparator()
##			else:
##				makeAction(folders_submenu, name, lambda x, pth=path: os.startfile(pth), icon=qicons2.filetypes.mov, enabled=path.exists())
##
##	def setup_maya_actions(self):
##		self.__debug('')
##		scene_name = self.first.sourcedata['scene'] + '.ma'
##		anim_dir = self.projectpaths.get('animdir')# / scene_name
##
##		if 'maya' not in sys.executable:
##			folders_submenu = QtGui.QMenu(self)
##			folders_submenu.setTitle('Maya')
##			folders_submenu.setIcon(qicons2.maya_logo.getQIcon())
##			self.addAction(folders_submenu.menuAction())
##		else:
##			self.addSeparator()
##			folders_submenu = self
##
##		scenes = {}
##
##		for step in ('anim', 'light'):
##			scene_name = scene_name.replace('anim', step)
##			scene_path = anim_dir / scene_name.replace('anim', step)
##			scenes[step] = scene_path, scene_name, scene_path.exists()
##
##		# load actions inside maya
##		if 'maya' in sys.executable:
##			for step in ('anim', 'light'):
##				scene_path, scene_name, exists = scenes[step]
##				if scene_name and self.single:
##					#if 'maya' in sys.executable:
##					makeAction(folders_submenu, 'Load %s' % scene_name,
##						        lambda x, p=scene_path: self.open_maya_scene(p, True),
##						        qicons2.filetypes.ma, enabled=exists)
##			self.addSeparator()
##
##		# open in new maya
##		in_new_maya = ''#(' in new Maya', '')[sys.executable=='maya']
##		for step in ('anim', 'light'):
##			scene_path, scene_name, exists = scenes[step]
##			makeAction(folders_submenu, 'Open %s%s' % (scene_name, in_new_maya),
##		                lambda x, p=scene_path: self.open_maya_scene(p, False),
##		                qicons2.maya_logo, enabled=exists)
##
##
##	def setup_nuke_actions(self):
##		self.__debug('')
##		folders_submenu = QtGui.QMenu(self)
##		folders_submenu.setTitle('Nuke')
##		folders_submenu.setIcon(qicons2.apps.nuke.getQIcon())
##		self.addAction(folders_submenu.menuAction())
##
##		makeAction(folders_submenu, 'Open Nuke file (v001)', None, qicons2.apps.nuke, enabled=False)
##		makeAction(folders_submenu, 'Open Shot in Template', None, qicons2.apps.nuke, enabled=False)
##		folders_submenu.addSeparator()
##		makeAction(folders_submenu, 'Create Nuke File', None, qicons2.apps.nuke, enabled=False)
##		folders_submenu.addSeparator()
##		makeAction(folders_submenu, 'Submit Comp v001', None, qicons2.apps.qube, enabled=False)
##		makeAction(folders_submenu, 'Submit Slap', None, qicons2.apps.qube, enabled=False)


	def open_maya_scene(self, scenefile, this_maya):
		self.__debug('')
		if this_maya:
			import pymel.all as p
			try:
				p.mel.svnSave()
			except:
				p.mel.eval('file -save')
			p.openFile(unicode(scenefile), f=True)
		else:
			cmd = r'"C:\Program Files\Autodesk\Maya2012\bin\maya.exe" "%s"' % scenefile
			print scenefile
			from qshot.lib.qpath import Path
			import subprocess
##			prinxt 'start subprocess'
##			#process = subprocess.Popen(cmd)
##			prinxt 'leave subprocess'
##			prinxt process.communicate()
##			prinxt 'subprocess done'
			Path().tempfile(suffix='.bat').write(cmd).startfile()



import qshot.projectpaths.projectpaths as prp
class FolderMenu(qshot.gui.menus.FolderMenu):
	def __init__(self, parent):
		super(FolderMenu, self).__init__(parent)
		self.setTitle('Folders')
		self.setIcon(qicons2.filetype_folder_open.getQIcon())

		d = parent.first['sourcedata']
		self.projectpaths = self._ProjectPaths(d['projectname'],
		                                       d['seqname'], d['code'],
		                                       shotdir=d['path_root'])

	def _open_shotfolder_action(self):
		ff = self.make_folder_action3
		d = self.parent().first['sourcedata']
		shotfolder = d['path_root'] or self.projectpaths.get('shotdir')
		return ff(self, 'Open Main Shot Folder', shotfolder,
		          enabled = Path(shotfolder).exists())

	def setup_folder_actions(self):
		#self.__debug('')
		ff = self.make_folder_action3
		d = self.parent().first['sourcedata']

##		shotfolder = d['path_root'] or self.projectpaths.get('shotdir')
##		ff(self, 'Open Main Shot Folder', shotfolder, enabled = Path(shotfolder).exists())
##
##		folders_submenu = self
##		self.addAction(folders_submenu.menuAction())

##		animdir = self.projectpaths.get('animdir')
##		ff(folders_submenu, 'Open Anim Folder', animdir, enabled=animdir.exists())
##
##		compdir = self.projectpaths.get('compdir')
##		ff(folders_submenu, 'Open Comp Folder', animdir, enabled=compdir.exists())

		for name, key, path in (
		    ('Open Anim Folder', 'animdir', ''),
		    ('Open Comp Folder', 'compdir', ''),
	        ('Playblast Output', 'output_anim', 'XXXblast_dir'),
	        ('Render Output', 'output_render', 'XXXrend_dir'),
	        ('Comp Output ', 'output_comp', 'XXXcomp_dir')):
			path = path or self.projectpaths.get(key)
			ff(self, name, path, enabled=Path(path).exists())

		versions = [row['sourcedata']['version_latest'] \
	                for row in self.parent().selected if row['sourcedata']['version_latest']]

		shot_actions._action_open_version_folders(self, versions,
		                                          'Open Current Version')

		if CONFIG.debug['show_menu_labels']:
			makeAction(self, 'm-98986')

	def showEvent(self, event):
		self.setup_folder_actions()
		super(FolderMenu, self).showEvent(event)
