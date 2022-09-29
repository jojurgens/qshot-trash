#!/usr/bin/python
# -*- coding: utf-8-*-

# knut
import os, sys
import time
import qshot
from qshot import loggers
from qshot.qt import QtCore as Qc
from qshot.qt import QtGui as Qu
from qshot.qt import Qt
import qshot.qt.qthelpers as qth
from qshot import Path
QtCore, QtGui = Qc, Qu

import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
from qshot.qt.qthelpers import makeAction
import qshot.config as CONFIG
import qshot.gui.menus
import qshot.actions.open_dir as opendir_actions
import qshot.actions.open_dir_2021 as opdir
import qshot.entities.shot.page.shot_actions as shot_actions
import qshot.actions.open_dir as open_dir_actions
import qshot.gui.tooltips as qhelp
if CONFIG.debug['reload_menu']:
	reload(qshot.gui.menus) # ok


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')

	def add_items_first(self, showColumnName=True):
		#conf = self.first.kolumnConfig
		#if conf.code!='thumbnail' and showColumnName:
		#	self.makeAction(conf.nicename, enabled=False)

		if self.first.sourcedata['entity_type'] in ('Shot', 'Version'):
			self.makeAction("QuickPlay (q)",
			                lambda: self.signal_command.emit('_showPlayerPopup',
															 {'entities': self.selectedEntities()}),
			                icon = qicons.film.play_smallArrow_darktheme,
			                enabled = len(self.selectedEntities())==1)

		if self.first.sourcedata['entity_type'] == 'Shot':
			playbackMenu = QtGui.QMenu(self)
			playbackMenu.setTitle('Playback')
			self.addMenu(playbackMenu)

			self.makeAction("Play Sequence",
							lambda: self.signal_command.emit('play', {'play_all_shots_in_sequence': True}),
			                icon = qicons.film.play_smallArrow_darktheme,
			                enabled = len(self.selectedEntities())==1,
							parent = playbackMenu)

			self.makeAction("Play with Neighbor Shots",
							lambda: self.signal_command.emit('play', {'play_neighbors': True}),
							icon = qicons.film.play_smallArrow_darktheme,
							tooltip = qhelp.play_neighbors,
							enabled = len(self.selectedEntities())==1,
							parent = playbackMenu)

			if self.first.sourcedata['projectname'] in ('kardemommeby', 'heltsuper', 'kutoppen3'):
				self.makeAction("Play Animatic",
					            lambda: self.signal_command.emit('play', {'play_animatic_hack': True}),
					            icon = qicons.apps.vlc,
								parent = playbackMenu)
		super(ViewContextMenu, self).add_items_first(showColumnName=False)


	def add_items(self):
		self._log.debug('')
		project = self.first.sourcedata['project']
		is_shot = self.first.sourcedata['entity_type']=='Shot' # not Cut or something - CutPage hack 38292
		isSubTab = self.parentPage.gui.isSubTab()
		isInSlatePage = (is_shot and isSubTab
		                 and (hasattr(self.parentPage, 'HACKSHIT_EntityTabWidget_Page')
							  and self.parentPage.HACKSHIT_EntityTabWidget_Page.page_type=='Slate'))
		self.addSeparator()
		if is_shot:
			if project['code']==qshot.KARDEMOMMEBY:
				self.makeAction("Show Slate%s" % ('s' if len(self.selected)>1 else ''),
								self.jumpToSlate,
								icon = qicons.arrow.thin_left_12)
			if not isSubTab:
				self.makeAction("Load All Shots in Sequence",
								self.load_siblings,
								icon = qicons.shotgun.Shot,
								tooltip = qhelp.shot_load_all_shots_in_seq)
				self.addSeparator()

		stopMotion = (project.get('technique').lower()=='stop motion'
					  and project['code']!=qshot.KARDEMOMMEBY)
		if (stopMotion or project['code']==qshot.KARDEMOMMEBY) and self.parentPage.page_type=='Shot':
			self.addSeparator()
			shot_actions._create_take_action(self)

		self.addSeparator()

		self.setup_version_actions()
		self.addSeparator()
		self.setup_path_actions()
		self.addSeparator()

		if not stopMotion:
			import qshot.actions.nuke_filecommands as nuke_filecommands
			# Maya menu is too much hassle at this point. Need to improve tracking
			# of shots/scenes first, probably in Qshot 3
			# Oh... hang on. This IS QShot 3!
			##mayaMenu = commands.buildMayaMenu(self, self.first.sourcedata, subMenu=True, stopMotion=False)
			##mayaMenu._mayaActions.signal_command.connect(self.signal_command)

			nukeMenu = nuke_filecommands.buildNukeMenu(self,
			                                           [x.sourcedata for x in self.selected],
			                                           subMenu=True, stopMotion=False)
			nukeMenu._nukeActions.signal_command.connect(self.signal_command)

		if is_shot:
			self.addSeparator()
			editMenu = self.addActions_editShot()
			editMenu.addSeparator()
			if project['code'] == 'solan3': # dbconfig
				makeAction(editMenu, "Move to Purgatory",
					       self.purge,
					       qicons.actions.kill,
					       tooltip = qhelp.purge_shot,
				           enabled=qshot._LOCATION!='external')


			makeAction(editMenu, "Delete Shot",
				       self.retire,
				       qicons.actions.kill,
				       tooltip = qhelp.delete_shot,
				            enabled=qshot._LOCATION!='external')

			if isInSlatePage:
				self.makeAction("Remove Shot From Slate",
								self.removeFromSlate,
								icon = qicons.actions.link_break,
								tooltip = ('Remove the selected shot from the current slate. '
										   'The shot itself will remain in Qshot, but may no longer be linked to any slate'))
				self.addSeparator()

	def setup_version_actions(self):
		self.makeAction('Search for new versions',
	                    self.showScanVersionsDialog,
	                    qicons.actions.search,
		                enabled=qshot._LOCATION!='external')

	def addActions_editShot(self):
		editMenu = QtGui.QMenu(self)
		editMenu.setTitle('Edit Shots')
		editMenu.setIcon(ima.icon2('fa.pencil'))

		self.addAction(editMenu.menuAction())
		makeAction(editMenu, 'Move Selected to Sequence...',
				   lambda : shot_actions.move_to_sequence(self),
				   qicons.view.stack_123.getQIcon())
		makeAction(editMenu, 'Set Sequence Prefix...',
				   lambda: shot_actions.set_sequence_prefix(self),
				   qicons.view.stack_123.getQIcon())
		#makeAction(editMenu, 'Renumber Shots...',
		#           lambda: shot_actions.rename_shots(self),
		#           qicons.view.stack_123.getQIcon())
		editMenu.addSeparator()

		def apply_shot_lengths(*x):
			reload(shot_actions)
			shot_actions.apply_shot_lengths(self, self.selectedEntities(),
			                                self.signal_reloadData.emit)

		makeAction(editMenu, 'Apply Shot Lengths...',
				   lambda: apply_shot_lengths(self.APP_HACK.window),
				   qicons.qshot.shot_length_change.getQIcon())

		makeAction(editMenu, 'Split Shot...',
	               lambda: shot_actions.split_shot(self, self.firstEntity),
	               qicons.qshot.shot_split.getQIcon())

		makeAction(editMenu, 'Apply Audio...',
	               lambda: shot_actions.apply_audio(self),
	               qicons.filetypes.wav.getQIcon(),
		           tooltip = ("Apply a single audio file to selected shots,\n"
		                      "and set 'Audio offset' to match 'Edit In'"),
		           enabled=qshot._LOCATION!='external')

		return editMenu

	def load_siblings(self, *x):
		seqs = [s.sourcedata['seqname'] for s in self.selected]
		self.signal_command.emit('jump_to', {'what': 'Shot', 'sequences': seqs})
	def showScanVersionsDialog(self):
		import qshot.apps.scan_versions.gui as gui
		rows = self.selectedEntities()
		gui.main(self.parentPage.widget, rows[0]['project'], rows)

	@qshot.catch_errors
	def setup_path_actions(self):
		self._log.debug('')
		d = self.first['sourcedata']
		self.projectpaths = _projectpaths_from_selected(self.first['sourcedata'])
		shotpaths = _shotpaths_from_selected(self.first['sourcedata'])

		self.folderMenu = FolderMenu(self, self.projectpaths, shotpaths)

		#shotOpenAction = self.folderMenu._open_shotfolder_action()
		#self.addAction(shotOpenAction)
		self.addMenu(self.folderMenu)
		self.setup_quicktime_actions(self, showFolders=True, showMovies=True)
		self.addSeparator()

	def setup_quicktime_actions(self, parent, showMovies, showFolders):
		self._log.debug('')
		folders_submenu = QuicktimeMenu(parent, self.projectpaths,
		                                showFolders, showMovies)
		folders_submenu.setTitle('Movie Folders')
		folders_submenu.setIcon(qicons.folders.folder_mov.getQIcon()) # (qicons.filetypes.mov.getQIcon())
		parent.addAction(folders_submenu.menuAction())

	def removeFromSlate(self):
		import qshot.entities.slate.page.slate_actions as slate_actions
		slate_actions.remove_shot(self.parentPage, self.selectedEntities())

	def jumpToSlate(self):
		shotnames = [s['code'] for s in self.selectedEntities()]
		self.signal_command.emit('goToPage', {'page': 'Slate',
											  'project': self.selectedEntities()[0]['project'],
											  'textSearch': ' '.join(shotnames)})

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
'outdir_cache_anim_cloud': qicons.qshot.cloud_pend,
        'outdir_assetsim': qicons.folders.folder_imseq,
             'outdir_vfx': qicons.folders.folder_imseq,
       'outdir_vfx_cloud': qicons.qshot.cloud_pend,
        'outdir_clothsim': qicons.folders.folder_imseq,
         'outdir_hairsim': qicons.folders.folder_imseq,
           'outdir_light': qicons.folders.folder_imseq,
         'outdir_preview': qicons.folders.folder_imseq,
          'outdir_render': qicons.folders.folder_imseq,
            'outdir_comp': qicons.folders.folder_imseq
	}

	def __init__(self, parent, projectpaths, shotpaths):
		super(FolderMenu, self).__init__(parent)
		self.setTitle('Folders')
		self.setIcon(qicons.filetype_folder_open.getQIcon())

		self.projectpaths = projectpaths
		self.shotpaths = shotpaths

	def _open_shotfolder_action(self):
		ff = self.make_folder_action3
		d = self.parent().first['sourcedata']
		shotfolder = d['path_root'] or self.projectpaths.get('shotdir')
		return ff(self, 'Main Shot Folder', shotfolder,
		          enabled = Path(shotfolder).exists())

	def setup_folder_actions(self, slected=None, shotSelected=True):
		[self.removeAction(ac) for ac in self.actions()]
		ff = self.make_folder_action3
		slected = slected or self.selectedEntities()
		stop_motion = slected[0]['project']['technique']=='Stop Motion'

		actions = [
		    ('Sequence Folder', 'seqdir',          '', True),
		    ('Shot Folder',     'shotdir',         '', shotSelected),
		    ('Current Version', 'current_version', '', shotSelected),
		    ('','','',''),]

		if stop_motion:
			from qshot.sm import _GRINI_MOVIES
			if slected[0]['project']['code'] in _GRINI_MOVIES:
				actions.extend([
					('Comp Folder',     'compdir',         '', shotSelected),
					('','','',''),
					('Take Folder',     'takedir',         '', shotSelected),
					('Plate Folder',    'platedir',        '', shotSelected),
					('Comp Output ',    'output_comp',     '', shotSelected)])
			else:
				actions.extend([
					('Slate Folder',    'slatedir',         '', shotSelected),
					('Comp Folder',     'compdir',         '', shotSelected),
					#('','','',''),
					#('Plate Folder',    'platedir',        '', shotSelected),
					#('Comp Output ',    'output_comp',     '', shotSelected)
				])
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
					#('Anim Cache (cloud)','outdir_cache_anim_cloud','', shotSelected), # sabeltann hack
					('Asset Sim',        'outdir_assetsim','', shotSelected),
					('Vfx',              'outdir_vfx','', shotSelected),
					#('Vfx (cloud)',      'outdir_vfx_cloud','', shotSelected), # sabeltann hack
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
					opdir.makeVersionFolderActions(self, slected)
					self.addSeparator()

			elif key=='takedir':
				def open_takedir_command():
					opdir.open_takefolder(self, shots=slected)
				makeAction(self, name,
				           callback = lambda: open_takedir_command(),
				           icon = self._icons.get('takedir', self._icons['default']),)
			elif key=='slatedir':
				def open_slatedir_command():
					opdir.open_slatefolder(self, shots=slected)
				makeAction(self, name,
				           callback = lambda: open_slatedir_command(),
				           icon = self._icons.get('takedir', self._icons['default']),)
			else:
				if key.startswith('outdir'):
					shitpaths = self.shotpaths.all()
					if 'cloud' in key:
						path = shitpaths[key.replace('_cloud', '')]
						path = path.replace('\\', '/').split('sabeltann/')[1]
						path = '\\\\10.10.1.4\\cloudServer\\sabeltann\\' + str(path).replace('/', '\\')
					else:
						try:
							path = shitpaths[key]
						except AttributeError as err:
							qshot.core.get_app_from_parent(self).report_exception()
							continue
				else:
					path = path or self.projectpaths.get(key)

				ff(self, name, path,
				   icon = self._icons.get(key, self._icons['default']),
				   enabled = enable and ('cloud' in key or Path(path).exists()))

		editorialMenu = QuicktimeMenu(self, self.projectpaths,
		                              showFolders=True, showMovies=False)
		editorialMenu.setTitle('Editorial')
		editorialMenu.setIcon(qicons.qshot.cut.getQIcon())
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
		if hasattr(parent, 'page'):
			return parent.page._pageSelectedEntities()
		else:
			return self.parent()._menuSelectedEntities()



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
		self.addSeparator()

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
					                            else qicons.filetypes.mov),
					                    enabled=path.exists())
					action.setToolTip(path)

	def showEvent(self, event):
		self.setupActions(self.selectedEntities())
		super(QuicktimeMenu, self).showEvent(event)

	def selectedEntities(self):
		return self.parent().selectedEntities()

	def startfile(self, filepath):
		import qshot.actions.run_script as acrun
		acrun.play_in_vlc(filepath)

	def _debug_info(self):
		return {
		    'parent': self.parent(),
		    'entities': self.selectedEntities()}


class FolderButtonMenu(FolderMenu):
	def __init__(self, parent, app):
		QtGui.QMenu.__init__(self, parent)
		qshot.constants.app_check_need
		self.app18 = qshot.core.connect_to_app2(self, app, 'FolderButtonMenu')
		self.quickTimeMenu = QuicktimeMenu(self, None)

	def showEvent(self, event):
		QtGui.QMenu.showEvent(self, event)
		slected = self.app18.page().selectedEntities()
		shotSelected = True
		if not slected:
			# This makes the button work with FIRST shot, which of course is pretty stupid
			shotSelected = False
			slected = sorted(self.app18.page().ENTITY_LIST2,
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
			#shotOpenAction = self.folderMenu._open_shotfolder_action()
##			self.addAction(ac)

	def _debug_info(self):
		selected = self.app18.page().selectedEntities()
		return {'-selected_entities': [(x['id'],x['code']) for x in selected],
		        '-project': selected[0]['projectname'],
		        '-page': self.app18.page()._debug_info()}


class SmFolderButtonMenu(FolderButtonMenu):
	pass

def _projectpaths_from_selected(entity):
	import qshot.projectpaths.projectpaths as projectpaths
	projectpaths = projectpaths.ProjectPaths(entity['projectname'],
	                                         entity['seqname'],
	                                         entity['code'])
	return projectpaths

def _shotpaths_from_selected(entity):
	import qshot.projectpaths.shotpath as shotpath
	paths = shotpath.ShotPath(entity['projectname'],
	                          entity['seqname'],
	                          entity['code'])
	return paths
