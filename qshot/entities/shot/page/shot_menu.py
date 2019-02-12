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
##		if self.first.columnConfig.code == 'assets':
##			import qshot.sm.gui.shotform_assetboxes as assetboxes
##			self.makeAction("Copy Assets",
##				            lambda: assetboxes.menu_copy_assets(self),
##				            icon = qicons2.Icon(r"C:\qvisten_pipeline\qshot\qshot\ui\icons_gui\actions\copy.png"))
##			self.makeAction("Paste Assets",
##				            lambda: assetboxes.menu_paste_assets(self),
##				            icon = qicons2.Icon(r"C:\qvisten_pipeline\qshot\qshot\ui\icons_gui\actions\paste.png"))
##			self.makeAction("Clear Assets",
##				            lambda: assetboxes.menu_clear_assets(self),
##				            icon = qicons.actions.clear_small)
##			self.addSeparator()

		is_shot = self.first.sourcedata['entity_type']=='Shot'
		if is_shot: # not Cut or something - CutPage hack 38292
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
			# Maya menu is too much hassle at this point. Need to improve tracking
			# of shots/scenes first, probably in Qshot 3
			##mayaMenu = commands.buildMayaMenu(self, self.first.sourcedata, subMenu=True, stopMotion=False)
			##mayaMenu._mayaActions.signal_command.connect(self.signal_command)

			nukeMenu = commands.buildNukeMenu(self,
			                                  [x.sourcedata for x in self.selected],
			                                  subMenu=True, stopMotion=False)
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
		shotpaths = self._shotpaths_from_selection()

		self.folderMenu = FolderMenu(self, projectpaths, shotpaths)

		#shotOpenAction = self.folderMenu._open_shotfolder_action()
		#self.addAction(shotOpenAction)
		self.addMenu(self.folderMenu)
		self.setup_quicktime_actions(self, showFolders=True, showMovies=True)
		self.addSeparator()

	def setup_quicktime_actions(self, parent, showMovies, showFolders):
		self.__debug('')
		folders_submenu = QuicktimeMenu(parent, self.projectpaths,
		                                showFolders, showMovies)
		folders_submenu.setTitle('Quicktime')
		folders_submenu.setIcon(qicons2.filetypes.mov.getQIcon())
		parent.addAction(folders_submenu.menuAction())
		#getpath = self.projectpaths.get


	def _projectpaths_from_selection(self):
##		d = self.first['sourcedata']
##		import qshot.projectpaths.projectpaths as projectpaths
##		self.projectpaths = projectpaths.ProjectPaths(d['projectname'],
##		                                              d['seqname'], d['code'],
##		                                              shotdir=d['path_root'])
		self.projectpaths = _projectpaths_from_selected(self.first['sourcedata'])
		return self.projectpaths


	def _shotpaths_from_selection(self):
		self.shotpaths = _shotpaths_from_selected(self.first['sourcedata'])
		return self.shotpaths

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
	    'default':         qicons.filetype_folder_open,


        'outdir_animatic': qicons.qshot.cut,
       'outdir_editorial': qicons.qshot.cut,
          'outdir_layout': qicons.folders.folder_imseq,
           'outdir_block': qicons.folders.folder_imseq,
            'outdir_anim': qicons.folders.folder_imseq,
      'outdir_cache_anim': qicons.folders.folder_imseq,
        'outdir_assetsim': qicons.folders.folder_imseq,
             'outdir_vfx': qicons.folders.folder_imseq,
        'outdir_clothsim': qicons.folders.folder_imseq,
         'outdir_hairsim': qicons.folders.folder_imseq,
           'outdir_light': qicons.folders.folder_imseq,
         'outdir_preview': qicons.folders.folder_imseq,
          'outdir_render': qicons.folders.folder_imseq,
            'outdir_comp': qicons.folders.folder_imseq,


	}

	"""

	qth.makeAction(menu, 'Open Dragon Project Folder',
	                lambda *x: open_takefolder(menu),
	                qicons.apps.dragon_framefolder_16)

	"""
	def __init__(self, parent, projectpaths, shotpaths):
		super(FolderMenu, self).__init__(parent)
		self.setTitle('Folders')
		self.setIcon(qicons2.filetype_folder_open.getQIcon())

##		d = parent.first['sourcedata']
		self.projectpaths = projectpaths
		self.shotpaths = shotpaths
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
			    ('Playblast Output', 'output_anim',     '', shotSelected)])
			if slected[0]['projectname']=='sabeltann': # dbconfig
				actions.extend([
					('Anim Cache',       'outdir_cache_anim','', shotSelected),
					('Asset Sim',        'outdir_assetsim','', shotSelected),
					('Vfx',              'outdir_vfx','', shotSelected),
					('Cloth Sim',        'outdir_clothsim','', shotSelected),
					('Hair Sim',         'outdir_hairsim','', shotSelected),
					('Render Output',    'output_render',   '', shotSelected),
					('Comp Output',      'output_comp',     '', shotSelected)
				])
			elif slected[0]['projectname']=='elias': # dbconfig
				actions.append(('','','',''))
				actions.append(('Water Output','output_water_dir','',shotSelected))
				actions.append(('Anim Cache','output_cache_anim','',shotSelected))
				actions.append(('Ass','output_ass_shotdir','',shotSelected))
			else:
				actions.extend([
					('Anim Cache',       'output_cache_anim','', shotSelected),
					('Render Output',    'output_render',   '', shotSelected),
					('Comp Output',      'output_comp',     '', shotSelected)
				])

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
				if key.startswith('outdir'):
					shitpaths = self.shotpaths.all()
					path = shitpaths[key]
				else:
					path = path or self.projectpaths.get(key)
				ff(self, name, path,
				   icon = self._icons.get(key, self._icons['default']),
				   enabled = enable and Path(path).exists())

		editorialMenu = QuicktimeMenu(self, self.projectpaths,
		                              showFolders=True, showMovies=False)
		editorialMenu.setTitle('Editorial')
		editorialMenu.setIcon(qicons2.qshot.cut.getQIcon())
		self.addAction(editorialMenu.menuAction())

		if CONFIG.debug['show_menu_labels']:
			makeAction(self, 'm-98986')

	def showEvent(self, event):
		self.setup_folder_actions()
		super(FolderMenu, self).showEvent(event)

	def _debug_info(self):
		return {
		    '-parent': self.parent(),
		    '-entities': self.selectedEntities()}

	def selectedEntities(self):
		parent = self.parent()
		if hasattr(parent, 'toolbarParentPage'):
			return parent.toolbarParentPage.selectedEntities()
		else:
			return self.parent().selectedEntities()



class QuicktimeMenu(QtGui.QMenu):
	def __init__(self, parent, projectpaths, showFolders=True, showMovies=False):
		super(QuicktimeMenu, self).__init__(parent)
		self.projectpaths = projectpaths
		self.showMovies = showMovies
		self.showFolders = showFolders
		self.DICT = self.__dict__

	def setupActions(self, slected, showFolders=None, showMovies=None):
		if showFolders is None:
			showFolders = self.showFolders
		if showMovies is None:
			showMovies = self.showMovies
		[self.removeAction(ac) for ac in self.actions()]
		getpath = self.projectpaths.get

		actions = [
	        ('Movie Folder',  'editdir',   getpath('movie_shot', step='block').parent.parent),
	        ]

		if slected and slected[0]['projectname']=='elias':
			# dbconfig
			actions.append(['Animatic Folder',  'animaticdir',
				            Path('N:/elias/editorial/qshot_import/%s_animatic1_v001' % slected[0]['seqname'])])

		if slected and slected[0]['project']['technique']=='Stop Motion':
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
			if showMovies:
				actions.extend([
				    ('Shot Animatic movie','movie_shot_animatic', getpath('movie_shot',step='animatic')),
				    ('Shot Layout movie',  'movie_shot_layout',   getpath('movie_shot',step='layout')),
				    ('Shot Block movie',   'movie_shot_block',    getpath('movie_shot',step='block')),
				    ('Shot Anim movie',    'movie_shot_anim',     getpath('movie_shot',step='anim')),
				    ('Shot Render movie',  'movie_shot_render',   getpath('movie_shot',step='light')),
				    ('Shot Comp movie ',   'movie_shot_comp',     getpath('movie_shot',step='comp'))])

			if showFolders:
				actions.append(('','',''))
				if slected and slected[0]['projectname']=='sabeltann':
					# dbconfig
					actions.append(['Animatic Folder',  'animaticdir',
							        Path('N:/sabeltann/editorial/qshot_import/animatic3.5/%s_animatic3.5_v001' % slected[0]['seqname'])])
				actions.extend([
				    ('Shot Animatic movie folder', 'moviedir_shot_animatic', getpath('movie_shot',step='animatic')),
				    ('Shot Layout movie folder',   'moviedir_shot_layout', getpath('movie_shot',step='layout')),
				    ('Shot Block movie folder',    'moviedir_shot_block',  getpath('movie_shot',step='block')),
				    ('Shot Anim movie folder',     'moviedir_shot_anim',   getpath('movie_shot',step='anim')),
				    ('Shot Render movie folder',   'moviedir_shot_render', getpath('movie_shot',step='light')),
				    ('Shot Comp movie movie',      'moviedir_shot_comp',   getpath('movie_shot',step='comp'))])
				#('','',''),
				#('Seq Anim movie',  'movie_seq_anim',   getpath('movie_sequence',step='block')),
				#('Seq Render movie','movie_seq_render', getpath('movie_sequence',step='light')),
				#('Seq Comp movie ', 'movie_seq_comp',   getpath('movie_sequence',step='comp'))
		if slected and slected[0]['projectname']=='sabeltann':
			# dbconfig
			actions.append(('','',''))
			actions.append(['Qshot Import Folder',  'animaticdir',
		                    Path(('N:/sabeltann/editorial/qshot_import/'
		                          'animatic3.5/{0}_animatic3.5_v001')
		                         .format(slected[0]['seqname']))])

		for name, key, path in actions:
			if name == '':
				self.addSeparator()
			else:
				if 'moviedir' in key:
					action = makeAction(self, name,
					                    lambda x, pth=path: pth.selectfile(),
					                    icon = qicons.folders.folder_mov,
					                    enabled=path.exists())
					action.setToolTip(path.parent.str)
				else:
					callback = os.startfile if key in ('editdir', 'animaticdir') else self.startfile
					action = makeAction(self, name,
					                    lambda x, pth=path, cb=callback: cb(pth),
					                    icon = (qicons.folders.folder_mov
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
		self.shotpaths = _shotpaths_from_selected(slected[0])
		self.setup_folder_actions(slected, shotSelected)

		self.addSeparator()
##		self.quickTimeMenu.projectpaths = self.projectpaths
##		self.quickTimeMenu.setupActions(slected)
##		for ac in self.quickTimeMenu.actions():
##			#shotOpenAction = self.folderMenu._open_shotfolder_action()
##			self.addAction(ac)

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

def _shotpaths_from_selected(entity):
	import qshot.projectpaths.shotpath as shotpath
	paths = shotpath.ShotPath(entity['projectname'],
	                                 entity['seqname'],
	                                 entity['code'])
	return 	paths
