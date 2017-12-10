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

		makeAction(self, 'Split Shot...',
	               lambda: shot_actions.split_shot(self, self.firstEntity()),
	               qicons.qshot.shot_split.getQIcon())

		is_shot = self.first.sourcedata['entity_type']=='Shot' # not Cut or something - CutPage hack 38292
		if is_shot:
			self.makeAction("Load All Shots in Sequence",
			                self.load_siblings,
			                icon = qicons2.arrow.thin_down_12,
			                tooltip = qhelp.shot_load_all_shots_in_seq)
			self.makeAction("Play with Neighbor Shots",
			                lambda: self.signal_command.emit('play', {'play_neighbors': True}),
			                icon = qicons2.film.play_smallArrow_darktheme,
			                tooltip = qhelp.play_neighbors,
			                enabled = len(self.selectedEntities())==1)

		stopMotion = self.first.sourcedata['project'].get('technique').lower()=='stop motion'
		if stopMotion:
			self.addSeparator()
			#shot_actions._create_xsheets_action(self)
			shot_actions._create_take_action(self)

		self.addSeparator()

		self.setup_version_actions()
		self.addSeparator()
		self.setup_path_actions()
		self.addSeparator()

		if not stopMotion:
			import qshot.projectpaths.commands as commands
			nukeMenu = commands.buildNukeMenu(self, self.first.sourcedata, subMenu=True, stopMotion=False)
			nukeMenu._nukeActions.signal_command.connect(self.signal_command)

		if is_shot:
			self.addSeparator()
			editMenu = self.addActions_editShot()
			editMenu.addSeparator()
			if self.selectedEntities()[0]['projectname'] == 'solan3':
				makeAction(editMenu, "Move to Purgatory",
					       self.purge,
					       qicons2.actions.kill,
					       tooltip = qhelp.purge_shot,
				           enabled=qshot.LOCATION!='external')

			makeAction(editMenu, "Delete Shot",
				       self.retire,
				       qicons2.actions.kill,
				       tooltip = qhelp.delete_shot,
				            enabled=qshot.LOCATION!='external')


	def setup_version_actions(self):
		self.makeAction('Search for new versions',
	                    self.scan_versions,
	                    qicons2.actions.search,
		                enabled=qshot.LOCATION!='external')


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

		makeAction(editMenu, 'Create Subshots...',
	               lambda: shot_actions.create_subshots(self, self.firstEntity()),
	               qicons.shotgun.Shot_duplicate.getQIcon())

		makeAction(editMenu, 'Split Shot...',
	               lambda: shot_actions.split_shot(self, self.firstEntity()),
	               qicons.qshot.shot_split.getQIcon())

		makeAction(editMenu, 'Apply Audio...',
	               lambda: shot_actions.apply_audio(self),
	               qicons.filetypes.wav.getQIcon(),
		           tooltip = ("Apply a single audio file to selected shots,\n"
		                      "and set 'Audio offset' to match 'Edit In'"),
		           enabled=qshot.LOCATION!='external')

		return editMenu


	def load_siblings(self, *x):
		seqs = [s.sourcedata['seqname'] for s in self.selected]
		self.signal_command.emit('jump_to', {'what': 'Shot', 'sequences': seqs})


##	def open_version_folders(self, versions): # 58ej31 - this function exists in two places
##		# todo: move to cmd_open_dir?
##		if len(versions)>10:
##			self.signal_show_message.emit('warn', 'Too many folders selected',
##		                                  'Can\'t open more than 10 folders at a time')
##			return
##
##		missing = []
##		for version in versions:
##			pth = Path(version['path_root'],
##		               version['path_base']).parent
##			if pth.exists():
##				pth.startfile()
##			else:
##				missing.append(pth)
##			if missing:
##				missing = sorted(set(missing))
##				s = ['','s'][len(missing)>1]
##				self.signal_show_message.emit('warn', 'Not found',
##				                              'Could not find folder%s:\n%s' \
##				                             % (s, '\n'.join(missing)))


	def search_for_takes_hacky(self):
		self.parent().setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(10000, lambda: self.parent().setCursor(Qt.ArrowCursor))

		import qshot.programs.dragon.scan_scene as scan
		reload(scan)
		for sl in self.selected:
			scan.find_takes([sl.sourcedata])
		self.signal_command.emit('reload_subtab', {'tab': 'Take'})
		#QtGui.QApplication.pro2cessEvents()
		#scan.find_takes([x.sourcedata for x in self.selected])
		self.parent().setCursor(Qt.ArrowCursor)


	def scan_versions(self):
		import qshot.gui.misc
		qshot.gui.misc.scan_versions(self.selected)


	@qshot.catch_errors
	def setup_path_actions(self):
		self.__debug('')
		d = self.first['sourcedata']
		if d['project']['technique'] == 'Stop Motion':
			return
		projectpaths = self._projectpaths_from_selection()

		self.folderMenu = FolderMenu(self, projectpaths)
		#shotOpenAction = self.folderMenu._open_shotfolder_action()
		#self.addAction(shotOpenAction)
		self.addMenu(self.folderMenu)
		self.setup_quicktime_actions()
		self.addSeparator()


	def setup_quicktime_actions(self):
		self.__debug('')
		folders_submenu = QuicktimeMenu(self, self.projectpaths)
		folders_submenu.setTitle('Quicktime')
		folders_submenu.setIcon(qicons2.filetypes.mov.getQIcon())
		self.addAction(folders_submenu.menuAction())
		#getpath = self.projectpaths.get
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


	def _projectpaths_from_selection(self):
##		d = self.first['sourcedata']
##		import qshot.projectpaths.projectpaths as projectpaths
##		self.projectpaths = projectpaths.ProjectPaths(d['projectname'],
##		                                              d['seqname'], d['code'],
##		                                              shotdir=d['path_root'])
		self.projectpaths = _projectpaths_from_selected(self.first['sourcedata'])
		return self.projectpaths

import qshot.projectpaths.projectpaths as prp
class FolderMenu(qshot.gui.menus.FolderMenu):
	_icons = {
	    'current_version': qicons.folders.folder_imseq,
	    'output_anim':     qicons.folders.folder_imseq,
	    'output_render':   qicons.folders.folder_imseq,
	    'output_comp':     qicons.folders.folder_imseq,
	    'platedir':        qicons.folders.folder_imseq,
	    'animdir':         qicons.folders.folder_maya,
	    'lightdir':        qicons.folders.folder_maya,
	    'compdir':         qicons.folders.folder_nuke,
	    'takedir':         qicons.apps.dragon_framefolder_16,
	    'default':         qicons.filetype_folder_open
	}

	"""

	qth.makeAction(menu, 'Open Dragon Project Folder',
	                lambda *x: open_takefolder(menu),
	                qicons.apps.dragon_framefolder_16)

	"""
	def __init__(self, parent, projectpaths):
		super(FolderMenu, self).__init__(parent)
		self.setTitle('Folders')
		self.setIcon(qicons2.filetype_folder_open.getQIcon())

##		d = parent.first['sourcedata']
		self.projectpaths = projectpaths
##		self._ProjectPaths(d['projectname'],
##		                                       d['seqname'], d['code'],
##		                                       shotdir=d['path_root'])

	def _open_shotfolder_action(self):
		ff = self.make_folder_action3
		d = self.parent().first['sourcedata']
		shotfolder = d['path_root'] or self.projectpaths.get('shotdir')
		return ff(self, 'Main Shot Folder', shotfolder,
		          enabled = Path(shotfolder).exists())

	def setup_folder_actions(self, slected=None, shotSelected=True):
		#self.__debug('')
		[self.removeAction(ac) for ac in self.actions()]
		ff = self.make_folder_action3
		slected = slected or self.selectedEntities()
		stop_motion = slected[0]['project']['technique']=='Stop Motion'
		#d = self.parent().first['sourcedata']

		actions = [
		    ('Sequence Folder', 'seqdir',          '', True),
		    ('Shot Folder',     'shotdir',         '', shotSelected),
		    ('Current Version', 'current_version', '', shotSelected),
		    ('','','',''),]

		if stop_motion:
			actions.extend([
			    ('Comp Folder',     'compdir',         '', shotSelected),
			    ('','','',''),
			    ('Take Folder',     'takedir',         '', shotSelected),
			    ('Plate Folder',    'platedir',        '', shotSelected),
			    ('Comp Output ',    'output_comp',     '', shotSelected)])
		else:
			actions.extend([
			    ('Anim Folder',     'animdir',         '', True),
			    ('Light Folder',    'lightdir',        '', shotSelected),
			    ('Comp Folder',     'compdir',         '', shotSelected),
			    ('','','',''),
			    ('Playblast Output',     'output_anim',     '', shotSelected),
			    ('Render Output',        'output_render',   '', shotSelected),
			    ('Comp Output',          'output_comp',     '', shotSelected)
		    ])
			if slected[0]['projectname']=='elias': # dbconfig
				actions.append(('','','',''))
				actions.append(('Water Output','output_water_dir','',shotSelected))
				actions.append(('Anim Cache','output_cache_anim','',shotSelected))
				actions.append(('Ass','output_ass_shotdir','',shotSelected))
			elif slected[0]['projectname']=='kutoppen': # dbconfig
				actions.append(('','','',''))
				actions.append(('Anim Cache','output_cache_anim','',shotSelected))
				actions.append(('Ass','output_ass_shotdir','',shotSelected))


		for name, key, path, enable in actions:
			if not name:
				self.addSeparator()
				continue
			if key=='current_version':
				if shotSelected:
					try:
						versions = [row['sourcedata']['version_latest'] \
							        for row in self.parent().selected
							        if row['sourcedata']['version_latest']]
					except:
						# FolderButtonMenu hack 38201
						versions = [x['version_latest']  for x in slected
							        if x['version_latest']]


					shot_actions._action_open_version_folders(self, versions,
						                                      'Open Current Version')
			elif key=='takedir':
				def open_takedir_command():
					shot_actions.open_takefolder(self, shots=slected)
				makeAction(self, name,
				           callback = lambda: open_takedir_command(),
				           icon = self._icons.get('takedir', self._icons['default']),)
			else:
				path = path or self.projectpaths.get(key)
				ff(self, name, path,
				   icon = self._icons.get(key, self._icons['default']),
				   enabled = enable and Path(path).exists())

		if CONFIG.debug['show_menu_labels']:
			makeAction(self, 'm-98986')

	def showEvent(self, event):
		self.setup_folder_actions()
		super(FolderMenu, self).showEvent(event)

	def selectedEntities(self):
		return self.parent().selectedEntities()

	def _debug_info(self):
		return {
		    '-parent': self.parent(),
		    '-entities': self.selectedEntities()}



class QuicktimeMenu(QtGui.QMenu):
	def __init__(self, parent, projectpaths):
		super(QuicktimeMenu, self).__init__(parent)
		self.projectpaths = projectpaths
		self.DICT = self.__dict__

	def setupActions(self, slected):
		[self.removeAction(ac) for ac in self.actions()]
		getpath = self.projectpaths.get
		stop_motion = slected[0]['project']['technique']=='Stop Motion'
		actions = [
	        ('Movie Folder',  'editdir',   getpath('movie_shot', step='block').parent.parent),
	        ]
		if slected[0]['projectname']=='elias':
			# dbconfig
			actions.append(['Animatic Folder',  'animaticdir',
				            Path('N:/elias/editorial/qshot_import/%s_animatic1_v001' % slected[0]['seqname'])])

		if stop_motion:
			actions.extend([
			    ('','',''),
			    ('Shot Denoise movie ',  'movie_shot_denoise',      getpath('movie_shot', step='denoise')),
			    ('Shot Cleanup movie ',  'movie_shot_cleanup',      getpath('movie_shot', step='cleanup')),
			    ('Shot Comp movie ',     'movie_shot_comp',         getpath('movie_shot', step='comp')),
			    ('','',''),
			    ('Shot Denoise movie folder', 'moviedir_shot_denoise',   getpath('movie_shot', step='denoise')),
			    ('Shot Cleanup movie folder', 'moviedir_shot_cleanup',   getpath('movie_shot', step='cleanup')),
			    ('Shot Comp movie folder',    'moviedir_shot_comp',      getpath('movie_shot', step='comp'))])
		else:
			actions.extend([
			    ('','',''),
		        ('Shot Layout movie',  'movie_shot_layout', getpath('movie_shot',step='layout')),
		        ('Shot Block movie',   'movie_shot_block',  getpath('movie_shot',step='block')),
		        ('Shot Anim movie',    'movie_shot_anim',   getpath('movie_shot',step='anim')),
		        ('Shot Render movie',  'movie_shot_render', getpath('movie_shot',step='light')),
		        ('Shot Comp movie ',   'movie_shot_comp',   getpath('movie_shot',step='comp')),
			    ('','',''),
		        ('Shot Layout movie folder', 'moviedir_shot_layout', getpath('movie_shot',step='layout')),
		        ('Shot Block movie folder',  'moviedir_shot_block',  getpath('movie_shot',step='block')),
		        ('Shot Anim movie folder',   'moviedir_shot_anim',   getpath('movie_shot',step='anim')),
		        ('Shot Render movie folder', 'moviedir_shot_render', getpath('movie_shot',step='light')),
		        ('Shot Comp movie movie',    'moviedir_shot_comp',   getpath('movie_shot',step='comp')),
			    #('','',''),
			    #('Seq Anim movie',  'movie_seq_anim',   getpath('movie_sequence',step='block')),
			    #('Seq Render movie','movie_seq_render', getpath('movie_sequence',step='light')),
			    #('Seq Comp movie ', 'movie_seq_comp',   getpath('movie_sequence',step='comp'))
			    ])
		for name, key, path in actions:
			if name == '':
				self.addSeparator()
			else:
				if 'moviedir' in key:
					action = makeAction(self, name,
					                    lambda x, pth=path: pth.selectfile(),
					                    icon = qicons.filetype_folder_open,
					                    enabled=path.exists())
					action.setToolTip(path.parent.str)
				else:
					callback = os.startfile if key in ('editdir', 'animaticdir') else self.startfile
					action = makeAction(self, name,
					                    lambda x, pth=path, cb=callback: cb(pth),
					                    icon = (qicons.filetype_folder_open
					                            if key in ('editdir','animaticdir')\
					                            else qicons2.filetypes.mov),
					                    enabled=path.exists())
					action.setToolTip(path)

	def showEvent(self, event):
		self.setupActions(self.selectedEntities())
		super(QuicktimeMenu, self).showEvent(event)

	def selectedEntities(self):
		return self.parent().selectedEntities()

	def startfile(self, filepath):
		# todo: pref for which app
		import subprocess
		command = (r'"C:\Program Files\VideoLAN\VLC\vlc.exe"'
		           r' --loop --no-video-title-show "%s"') % os.path.normpath(filepath)
		subprocess.Popen(command)

	def _debug_info(self):
		return {
		    'parent': self.parent(),
		    'entities': self.selectedEntities()}

##	def openfolder(self, filepath):
##		# todo: pref for which app
##		import subprocess
##		command = (r'"C:\Program Files\VideoLAN\VLC\vlc.exe"'
##		           r' --loop --no-video-title-show "%s"') % os.path.normpath(filepath)
##		subprocess.Popen(command)


class FolderButtonMenu(FolderMenu):
	def __init__(self, parent):
		QtGui.QMenu.__init__(self, parent)
		self.APP = qshot._get_app_from_parent(parent)
		self.quickTimeMenu = QuicktimeMenu(self, None)

	def showEvent(self, event):
		QtGui.QMenu.showEvent(self, event)
		#super(FolderButtonMenu, self).showEvent(event)
		slected = self.APP.page().selectedEntities()
		shotSelected = True
		if not slected:
			# This makes the button work with FIRST shot, which of course is pretty stupid
			shotSelected = False
			slected = sorted(self.APP.page().ENTITY_LIST2,
			                 key=lambda x: x['code'])
			if not slected:
				return
		self.projectpaths = _projectpaths_from_selected(slected[0])
		self.setup_folder_actions(slected, shotSelected)

		self.addSeparator()
		self.quickTimeMenu.projectpaths = self.projectpaths
		self.quickTimeMenu.setupActions(slected)
		for ac in self.quickTimeMenu.actions():
			#shotOpenAction = self.folderMenu._open_shotfolder_action()
			self.addAction(ac)

	def _debug_info(self):
		selected = self.APP.page().selectedEntities()
		return {'-selected_entities': [(x['id'],x['code']) for x in selected],
		        '-project': selected[0]['projectname'],
		        '-page': self.APP.page()._debug_info()}


class SmFolderButtonMenu(FolderButtonMenu):
	pass



def _projectpaths_from_selected(entity):
	import qshot.projectpaths.projectpaths as projectpaths
	projectpaths = projectpaths.ProjectPaths(entity['projectname'],
	                                         entity['seqname'],
	                                         entity['code'],
	                                         #shotdir=entity['path_root']# 39265 custom_shotdir - deprecated in sql.model)
	                                         )
	return 	projectpaths
