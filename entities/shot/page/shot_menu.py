#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
from qshot import Path
QtCore, QtGui = Qc, Qu


import qshot.qt.icons as qicons
from qshot.qt.qthelpers import makeAction
import qshot.loggers
import qshot.config as CONFIG
import qshot.gui.menus

class GridContextMenu(qshot.gui.menus.ViewContextMenu):
	play = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export = QtCore.pyqtSignal()
	export_data = QtCore.pyqtSignal(str)
	send_mail = QtCore.pyqtSignal(unicode)
	show_panel = QtCore.pyqtSignal(unicode)
	switch_to = QtCore.pyqtSignal(unicode)
	

	__logname = 'qgui.menus.GridContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

##	def __init__(self, parent, position):
##		self.__debug('')
##
##		self.selected = parent.getSelected()
##		self.single = len(self.selected)==1
##		self.first = self.selected and self.selected[0] or {}
##
##		if self.first: # hack
##			self.data = self.first.sourcedata
##			self.entity_type = self.data['entity_type']
##		else:
##			self.data = {}
##			self.entity_type = 'unknown type'
##		#self.setup_menu()
##
##		super(GridContextMenu, self).__init__(parent)

	#def add_column_specific_actions(self):
	#	'''Show extra menu items if it is defined for selected column'''


	def add_items(self):
		self.__debug('')		
		self.setup_rv_actions()
		
		if self.first['columnConfig'].code=='version_latest':
			self.addSeparator()
			self.setup_version_actions()
			self.addSeparator()
			
		self.setup_path_actions()
			
			
	def setup_version_actions(self):
		versions = [row['sourcedata']['version_latest'] \
		            for row in self.selected if row['sourcedata']['version_latest']]
		
		def open_version_folders(versions):
			if len(versions)>5:
				self.signal_show_message.emit('warn', 'Too many folders selected', 
				                              'Can\'t open more than 5 folders at a time')
				versions = versions[:4]				
			
			for version in versions:
				pth = Path(version['path_root'],
					       version['path_base']).parent
				if pth.exists():
					pth.startfile()
					
		def scan_versions():
			projects = [row['sourcedata']['project']['code'] for row in self.selected]
			shotnames = [row['sourcedata']['code'] for row in self.selected]
			
			pyfile = r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_0\qshot\entities\version\scan_kongsberg.py"
			command = '"'+pyfile+'" %s light,comp %s' % (','.join(projects), ','.join(shotnames))
			bat = Path().tempfile(suffix='.bat').write(command) 
			bat.startfile()
				
		self.makeAction('Open Version Folder',
		                lambda: open_version_folders(versions),
	                    qicons.filetype_folder_open,
		                enabled=len(versions))
				
		self.makeAction('Search for new versions',
		                scan_versions,
	                    qicons.actions.search)
		
		


	def setup_path_actions(self):
		self.__debug('')
		import qshot.projectpaths.projectpaths as prp
		if CONFIG.reload_scripts: 
			reload(prp) #r
		#reload(prp)

		d = self.first['sourcedata']
		self.projectpaths = prp.ProjectPaths(d['projectname'], d['seqname'], d['code'],
		                                     shotdir=d['path_root'])
		self.imseqpaths = prp.GetImageSequence(d['projectname'], d['seqname'], d['code'])

		#if d['projectname']=='pelle2':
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
		folders_submenu.setIcon(qicons.filetype_folder_open.getQIcon())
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

##	def setup_quicktime_actions(self):
##		self.__debug('')
##		folders_submenu = QtGui.QMenu(self)
##		folders_submenu.setTitle('Quicktime')
##		folders_submenu.setIcon(qicons.filetypes.mov.getQIcon())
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
##				makeAction(folders_submenu, name, lambda x, pth=path: os.startfile(pth), icon=qicons.filetypes.mov, enabled=path.exists())
##
##	def setup_maya_actions(self):
##		self.__debug('')
##		scene_name = self.first.sourcedata['scene'] + '.ma'
##		anim_dir = self.projectpaths.get('animdir')# / scene_name
##
##		if 'maya' not in sys.executable:
##			folders_submenu = QtGui.QMenu(self)
##			folders_submenu.setTitle('Maya')
##			folders_submenu.setIcon(qicons.maya_logo.getQIcon())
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
##						        qicons.filetypes.ma, enabled=exists)
##			self.addSeparator()
##
##		# open in new maya
##		in_new_maya = ''#(' in new Maya', '')[sys.executable=='maya']
##		for step in ('anim', 'light'):
##			scene_path, scene_name, exists = scenes[step]
##			makeAction(folders_submenu, 'Open %s%s' % (scene_name, in_new_maya),
##		                lambda x, p=scene_path: self.open_maya_scene(p, False),
##		                qicons.maya_logo, enabled=exists)
##
##
##	def setup_nuke_actions(self):
##		self.__debug('')
##		folders_submenu = QtGui.QMenu(self)
##		folders_submenu.setTitle('Nuke')
##		folders_submenu.setIcon(qicons.apps.nuke.getQIcon())
##		self.addAction(folders_submenu.menuAction())
##
##		makeAction(folders_submenu, 'Open Nuke file (v001)', None, qicons.apps.nuke, enabled=False)
##		makeAction(folders_submenu, 'Open Shot in Template', None, qicons.apps.nuke, enabled=False)
##		folders_submenu.addSeparator()
##		makeAction(folders_submenu, 'Create Nuke File', None, qicons.apps.nuke, enabled=False)
##		folders_submenu.addSeparator()
##		makeAction(folders_submenu, 'Submit Comp v001', None, qicons.apps.qube, enabled=False)
##		makeAction(folders_submenu, 'Submit Slap', None, qicons.apps.qube, enabled=False)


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
##			print 'start subprocess'
##			#process = subprocess.Popen(cmd)
##			print 'leave subprocess'
##			print process.communicate()
##			print 'subprocess done'
			Path().tempfile(suffix='.bat').write(cmd).startfile()

	def _emit_signal(self, what, *args):
		self.__signal('GridContextMenu emit '+what)
		if what=='play':
			self.play.emit()
		elif what=='play_selected':
			self.play_selected.emit()
		else:
			super(self, GridContextMenu).emit_signal(what, *args)