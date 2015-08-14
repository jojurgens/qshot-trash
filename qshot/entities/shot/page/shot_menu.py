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

		self.addSeparator()
		self.makeAction("Load All Shots in Sequence",
	                    self.load_siblings,
	                    icon = qicons2.arrow.thin_right_12)
		if self.first.sourcedata['project']['technique'].lower()=='stop motion':
			self.addSeparator()
			#shot_actions._create_xsheets_action(self)
			shot_actions._create_take_action(self)
			self.addSeparator()

		self.setup_version_actions()
		self.addSeparator()

		self.setup_path_actions()
		self.addSeparator()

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
		makeAction(editMenu, "Delete Shot", self.retire, qicons2.actions.kill)

##				#if os.getenv('USERNAME') in ('jo','joju', 'carl','hugo','martin.a','angel'): # user permissions
##				qth.makeAction(self, 'Move Shots',
##			                   lambda *x: parent.signal_command.emit('move_shots', {}),
##			                   qicons.view.stack_123.getQIcon())
##				qth.makeAction(self, 'Rename Shots',
##			                   lambda *x: parent.signal_command.emit('rename_shots', {}),
##			                   qicons.view.stack_123.getQIcon())



	def setup_version_actions(self):
		if 'solan' not in self.first.sourcedata['project']['code']:
			versions = [row['sourcedata']['version_latest'] \
			            for row in self.selected if row['sourcedata']['version_latest']]
			self.makeAction('Open Version Folder',
				            lambda: self.open_version_folders(versions),
				            qicons2.filetype_folder_open,
				            enabled=len(versions))

			self.makeAction('Search for new versions',
				            self.scan_versions,
				            qicons2.actions.search)

##		if self.first.treeItemx._sourceData_['projectname'] == 'solan2':
##			self.makeAction('Search for takes on disk',
##				            self.search_for_takes_hacky,
##				            qicons2.actions.search)
		self.addSeparator()

		xmenu = QtGui.QMenu(self)
		xmenu.setTitle('Export')
		#xmenu.setIcon(qicons.shotgun.dlvr.getQIcon())
		xmenu.setIcon(qicons2.apps.quicktime.getQIcon())
		self.addAction(xmenu.menuAction())
		makeAction(xmenu, "Export Quicktime...",
		           lambda: shot_actions.showExportMovieWindow(self),
		           icon = qicons2.apps.quicktime)
		makeAction(xmenu, "Batch Export Selected to Quicktime (comp)",
		           lambda: shot_actions.batchExportMovies(self, 'comp'),
		           icon = qicons2.apps.qube)
		makeAction(xmenu, "Batch Export Selected to Quicktime (render)",
		           lambda: shot_actions.batchExportMovies('render'),
		           icon = qicons2.apps.qube)

	def load_siblings(self, *x):
		seqs = [s.sourcedata['seqname'] for s in self.selected]
		self.signal_command.emit('jump_to', {'what': 'Shot', 'sequences': seqs})

	def open_version_folders(self, versions):
		# todo: move to cmd_open_dir?
		if len(versions)>10:
			self.signal_show_message.emit('warn', 'Too many folders selected',
		                                  'Can\'t open more than 10 folders at a time')
			return

		for version in versions:
			pth = Path(version['path_root'],
		               version['path_base']).parent
			if pth.exists():
				pth.startfile()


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
		self.projectpaths = prp.ProjectPaths(d['projectname'], d['seqname'], d['code'],
		                                     shotdir=d['path_root'])
		self.imseqpaths = prp.GetImageSequence(d['projectname'], d['seqname'], d['code'])

		self.addSeparator()
		self.setup_folder_actions()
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

	def setup_folder_actions(self):
		self.__debug('')
		ff = self.make_folder_action3
		d = self.first['sourcedata']

		shotfolder = d['path_root'] or self.projectpaths.get('shotdir')
		ff(self, 'Open Main Shot Folder', shotfolder, enabled = Path(shotfolder).exists())

		folders_submenu = QtGui.QMenu(self)
		folders_submenu.setTitle('Folders')
		folders_submenu.setIcon(qicons2.filetype_folder_open.getQIcon())
		self.addAction(folders_submenu.menuAction())

##		for name, key, path, open_parent in (
##	        ('Anim', 'animdir', None, False),
##	        ('Comp', 'compdir', None, False)):
##			self.make_folder_action2(folders_submenu, name, key, path, open_parent)


		animdir = self.projectpaths.get('animdir')
		ff(folders_submenu, 'Open Anim Folder', animdir, enabled=animdir.exists())

		compdir = self.projectpaths.get('compdir')
		ff(folders_submenu, 'Open Comp Folder', animdir, enabled=compdir.exists())

		get_imseq = self.imseqpaths.get_image_sequence
		cut_in = self.first.sourcedata['cut_in']

		blast_dir = ''#get_imseq(step='block', cut_in=cut_in).parent
		rend_dir  = ''#get_imseq(step='light').parent

		comp_dir  = ''#get_imseq(step='comp')
		if isinstance(comp_dir, list):
			comp_dir = comp_dir[0]
		#comp_dir = comp_dir.parent

		for name, key, path in (
	        ('Playblast Output', 'output_anim', blast_dir),
	        ('Render Output', 'output_render', rend_dir),
	        ('Comp Output ', 'output_comp', comp_dir)):
			#path = path or self.projectpaths.get(key)
			self.make_folder_action2(folders_submenu, name, key, path)

		if CONFIG.debug['show_menu_labels']:
			makeAction(folders_submenu, 'm-98986')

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
