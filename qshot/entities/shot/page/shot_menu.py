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
from qshot import Path
QtCore, QtGui = Qc, Qu

import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.spyder.qtawesome as qta
from qshot.qt.qthelpers import makeAction
import qshot.config as CONFIG
import qshot.gui.menus
import qshot.filesys.open_dir_2021 as opdir
import qshot.entities.shot.page.shot_actions as shot_actions
import qshot.gui.tooltips as qhelp
from qshot.filesys import path_template
from qshot.filesys import constants as ppk

MOV_FOLDERS = False
CHECK_EXISTS = True

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')

	# Keyboard accellerators:
	"""
	main menu
	   &QuickPlay (q)
	   Load &All Shots in Sequence
	   Search for New &Versions
	   Add to Play&List

	folder menu
	   Se&quence Folder
	   Current &Version
	   &Anim Folder'
	   Cf&xSim Folder
	   &Light Folder
	   &Comp Folder
	   &Render output

	usd menu
	   Anim &Cache
	   Slap&Render
	   Open AnimCache &Folder
	   Open SlapRender Fol&der
	   """

	def addItemsFirst(self, showColumnName=True):
		if len(self.selected) > 1:
			action = self._addMultiEdit()
			if action:
				self.addSeparator()

		if self.first.sourcedata['entity_type'] in ('Shot', 'Version'):
			self.makeAction(
				"&QuickPlay (Q)",
				lambda: self.signal_command.emit('_showPlayerPopup',
												 {'entities': self.selectedEntities()}),
				icon = qicons.film.play_smallArrow_darktheme,
				enabled = len(self.selectedEntities())==1
			)

		if self.first.sourcedata['entity_type'] == 'Shot':
			playbackMenu = QtGui.QMenu(self)
			playbackMenu.setTitle('Playback')
			self.addMenu(playbackMenu)

			self.makeAction(
				"Play Sequence",
				lambda: self.signal_command.emit('play', {'play_all_shots_in_sequence': True}),
				icon = qicons.film.play_smallArrow_darktheme,
				enabled = len(self.selectedEntities())==1,
				parent = playbackMenu
			)

			self.makeAction(
				"Play with Neighbor Shots",
				lambda: self.signal_command.emit('play', {'play_neighbors': True}),
				icon = qicons.film.play_smallArrow_darktheme,
				tooltip = qhelp.play_neighbors,
				enabled = len(self.selectedEntities())==1,
				parent = playbackMenu
			)

			if self.first.sourcedata['projectname'] in ('kardemommeby', 'heltsuper', 'kutoppen3'):
				self.makeAction(
					"Play Animatic",
					lambda: self.signal_command.emit('play', {'play_animatic_hack': True}),
					icon = qicons.apps.vlc,
					parent = playbackMenu
				)
		super(ViewContextMenu, self).addItemsFirst(showColumnName=False)


	def addItems(self):
		self._log.debug('')
		project = self.first.sourcedata['project']

		parentIsShotPage = self.first.sourcedata['entity_type']=='Shot' # not Cut or something - CutPage hack 38292
		parentIsSubTab = self.parentPage.gui.isSubTab()

		self.addSeparator()
		griniMovies = (
			project.get('technique').lower() == 'stop motion'
			and project['code'] != qshot.KARDEMOMMEBY
		)
		if parentIsShotPage:
			if project['code']==qshot.KARDEMOMMEBY:
				self.makeAction(
					"Show Slate%s" % ('s' if len(self.selected)>1 else ''),
					self.jumpToSlateCommand,
					icon = qicons.arrow.thin_left_12
				)
			if not parentIsSubTab:
				self.makeAction(
					"Load &All Shots in Sequence",
					self.loadSiblingsCommand,
					icon = qicons.shotgun.Shot,
					tooltip = qhelp.shot_load_all_shots_in_seq
				)
				self.addSeparator()

		if (griniMovies or project['code']==qshot.KARDEMOMMEBY) and self.parentPage.page_type=='Shot':
			self.addSeparator()
			shot_actions._create_take_action(self)

		self.addSeparator()

		self.makeAction(
			'Search for New &Versions', self.showScanVersionsDialog,
			qicons.actions.search
		)
		self.addSeparator()
		self.makeFolderMenu()

		self.addSeparator()
		self.makeUsdMenu()
		self.makeNukeMenu()

		if parentIsShotPage:
			self.addSeparator()
			#playlistMenu = PlayListMenu(self)
			#playlistMenu.setTitle('Add to PlayList')
			makeAction(
				self,
				'Add to Play&List...',
				lambda *x: self.signal_command.emit(
					'showAddEntitiesWindow',
					{'entity_type': 'PlayList',
					 'guiMessage': 'Select a playlist, then drag shots from the main QWshot window'}
					),
				icon = qicons.actions.link.QIcon,
			)

			editMenu = self.makeEditShotMenu()
			editMenu.addSeparator()

			makeAction(
				editMenu, "Delete Shot",
				self.retire,
				qicons.actions.kill,
				tooltip = qhelp.delete_shot
			)

			# If this is the shot subtab in the Slate page, show some additional commands
			isInSlatePage = (
				parentIsShotPage and parentIsSubTab and (
					hasattr(self.parentPage, 'HACKSHIT_EntityTabWidget_Page')
					and self.parentPage.HACKSHIT_EntityTabWidget_Page.page_type == 'Slate'
				)
			)
			if isInSlatePage:
				self.makeAction(
					"Remove Shot From Slate",
					self.removeFromSlateCommand,
					icon = qicons.actions.link_break,
					tooltip = ('Remove the selected shot from the current slate. '
							   'The shot itself will remain in Qshot, but may no longer be linked to any slate')
				)
				self.addSeparator()

	def makeNukeMenu(self):
		from qshot.entities.shot.page.nuke_menu import buildNukeMenu
		nukeMenu = buildNukeMenu(
			self, [x.sourcedata for x in self.selected])
		nukeMenu._nukeActions.signal_command.connect(self.signal_command)
		return nukeMenu

	def makeEditShotMenu(self):
		editMenu = QtGui.QMenu(self)
		editMenu.setTitle('Edit Shots')
		editMenu.setIcon(ima.icon2('fa.pencil'))

		self.addAction(editMenu.menuAction())
		makeAction(
			editMenu, 'Move Selected to Sequence...',
			lambda : shot_actions.move_to_sequence(self),
			qicons.view.stack_123.getQIcon()
		)
		makeAction(
			editMenu, 'Set Sequence Prefix...',
			lambda: shot_actions.set_sequence_prefix(self),
			qicons.view.stack_123.getQIcon()
		)
		#makeAction(editMenu, 'Renumber Shots...',
		#           lambda: shot_actions.rename_shots(self),
		#           qicons.view.stack_123.getQIcon())
		editMenu.addSeparator()

		def apply_shot_lengths(*x):
			shot_actions.apply_shot_lengths(
				self, self.selectedEntities(),
				self.signal_reloadData.emit
			)

		makeAction(
			editMenu, 'Apply Shot Lengths...',
			lambda: apply_shot_lengths(self),
			tooltip = (
				"This will set new in/out points on the shots\n"
				"in the current sequence, based on the 'Frames'\n"
				"value on each selected shot."
			),
			icon = qicons.qshot.shot_length_change.getQIcon()
		)

		makeAction(
			editMenu, 'Split Shot...',
	               lambda: shot_actions.split_shot(self, self.firstEntity),
	               qicons.qshot.shot_split.getQIcon()
		)

		makeAction(
			editMenu, 'Apply Audio...',
			lambda: shot_actions.apply_audio(self),
			qicons.filetypes.wav.getQIcon(),
			tooltip = ("Apply a single audio file to selected shots,\n"
					   "and set 'Audio offset' to match 'Edit In'")
		)

		return editMenu

	@qshot.catch_errors
	def makeFolderMenu(self):
		self._log.debug('')
		projectpaths = _projectpaths_from_selected(self.first['sourcedata'])

		self.folderMenu = FolderMenu(self, projectpaths)
		self.addMenu(self.folderMenu)

		if MOV_FOLDERS:
			self.makeMovMenu(
				self, projectpaths, showFolders=True, showMovies=True
			)
		self.addSeparator()

	@qshot.catch_errors
	def makeUsdMenu(self):
		self._log.debug('')
		self.usdMenu = UsdMenu(self, self.selectedEntities())
		self.addMenu(self.usdMenu)
		self.usdMenu.setTitle('Usd (U)')
		self.usdMenu.setIcon(
			qicons.logos.usd.getQIcon()
			)

	def makeMovMenu(self, parent, projectpaths, showMovies, showFolders):
		if not MOV_FOLDERS:
			return
		self._log.debug('')
		self.quickTimeMenu = QuicktimeMenu(
			parent, projectpaths, showFolders, showMovies
		)
		self.quickTimeMenu.setTitle('Movie Folders')
		self.quickTimeMenu.setIcon(
			qicons.folders.folder_mov.getQIcon()
			)
		parent.addAction(self.quickTimeMenu.menuAction())

	def showScanVersionsDialog(self):
		import qshot.apps.scan_versions.gui as gui
		rows = self.selectedEntities()
		app = gui.main(self.parentPage.widget, rows[0]['project'], rows)
		return app

	def loadSiblingsCommand(self, *x):
		selected = self.selectedEntities()
		self.signal_command.emit(
			'setSelectedSequences', {
				'sequences': [s['seqname'] for s in selected],
				'shot_ids': [s['id'] for s in selected],
			}
		)

	def removeFromSlateCommand(self):
		import qshot.entities.slate.page.slate_actions as slate_actions
		slate_actions.remove_shot(self.parentPage, self.selectedEntities())

	def jumpToSlateCommand(self):
		shotnames = [s['code'] for s in self.selectedEntities()]
		self.signal_command.emit(
			'goToPage', {'page': 'Slate',
						 'project': self.selectedEntities()[0]['project'],
						 'textSearch': ' '.join(shotnames)}
		)


	def _qtTest(self):
		if self.parentPage.page_type!='Shot':
			return
		self.makeFolderMenu()
		self.folderMenu.show()
		QtGui.qApp.processEvents()
		time.sleep(0.1)

		editMenu = self.makeEditShotMenu()
		editMenu.show()
		QtGui.qApp.processEvents()
		time.sleep(0.1)
		editMenu.close()

		scanApp = self.showScanVersionsDialog()
		QtGui.qApp.processEvents()
		time.sleep(0.3)
		scanApp.window.close()

		self.exportMenu.showPopupMessage('Hey ho!', 500)
		QtGui.qApp.processEvents()
		time.sleep(1)
		self.exportMenu.close()

import qshot.gui.explorer.explorer_widget
from qshot.gui.explorer import explorer_widget, explorer_paths, shot_explorer

class FolderMenu(qshot.gui.menus.FolderMenu):
	# FixME: This menus is used by toolbar button as well. We need to have access to grid selection
	_icons = {
	    'current_version': qicons.folders.folder_imseq,
	    'output':          qicons.folders.folder_imseq,
	    'platedir':        qicons.folders.folder_imseq,
	    'animdir':         qicons.folders.folder_maya,
	    'lightdir':        qicons.folders.folder_maya,
	    'cfxsimdir':       qicons.folders.folder_maya,
	    'compdir':         qicons.folders.folder_nuke,
	    'takedir':         qicons.apps.dragon_framefolder_16,
	    'default':         qicons.filetype_folder_open,
        'outdir_animatic': qicons.qshot.cut,
		'outdir_editorial': qicons.qshot.cut
	}

	def __init__(self, parent, projectpaths=None):
		super(FolderMenu, self).__init__(parent)
		self.setTitle('Folders (F)')
		self.setIcon(qicons.filetype_folder_open.getQIcon())
		self.projectpaths = projectpaths

	def _open_shotfolder_action(self):
		shotfolder = (
			self.parent().first['sourcedata']['path_root']
			or self.projectpaths._ppget(ppk.SHOTDIR)
		)
		return self.makeFolderAction(
			parent = self,
			label = 'Main Shot Folder',
			path = shotfolder,
			enabled = (Path(shotfolder).exists() if CHECK_EXISTS else True)
		)

	def setupActions(self, slected=None, shotSelected=True):
		slected = slected or self.selectedEntities()

		if slected[0]['project']['path_template'] < 2023:
			return self.setupActions_legacy(slected, shotSelected)

		[self.removeAction(ac) for ac in self.actions()]

		actions = [
			# name,             key,               path,  enable
		    ('Se&quence Folder', 'seqdir',          '',  True),
		    ('Current &Version', 'current_version', '',  shotSelected),
		    ('', '', '', ''),
			('&Anim Folder',     'animdir',         '', shotSelected),
			('Cf&xSim Folder',   'cfxsimdir',       '', shotSelected),
			('&Light Folder',    'lightdir',        '', shotSelected),
			('&Comp Folder',     'compdir',         '', shotSelected)
		]

		actions2 = explorer_widget.getShotFolderPaths(slected[0]['project'], 'output')
		actions.append([['&Render output'], '','',''])
		for name, key in actions2:
			actions.append((name + ' output', key, {}, shotSelected))

		actions3 = explorer_widget.getShotFolderPaths(slected[0]['project'], 'cache')
		actions.append([['Cache output'], '','',''])
		for name, key in actions3:
			actions.append((name, key, {}, shotSelected))

		for name, key, path, enable in actions:
			if isinstance(name, list):
				if hasattr(self, 'addSection'):
					self.addSection(name[0])
				else:
					self.addSeparator()
				continue
			elif not name:
				self.addSeparator()
				continue

			if key=='current_version':
				if shotSelected:
					opdir.makeVersionFolderActions(self, slected)
					self.addSeparator()
			else:
				#path = explorer_paths.SpaghettiHorror(
				#	'self.what', key, slected[0],
				#	slected[0]['projectname'], slected[0]['seqname'], slected[0]['code'],
				#).shotpath
				path = shot_explorer._get_menu_shotpath_compatibility_hack(
					key, slected[0]
				)

				icon = self._icons.get(key)
				if not icon:
					if 'output' in key:
						icon = self._icons['output']
					else:
						icon = self._icons['default']

				self.makeFolderAction(
					parent = self,
					label = name,
					path = path,
					icon = icon,
					enabled = enable and (Path(path).exists() if CHECK_EXISTS else 1),
					#callbackArgs = options
				)

		#if MOV_FOLDERS:
		#	editorialMenu = QuicktimeMenu(
		#		self, self.projectpaths, showFolders=True, showMovies=False
		#	          )
		#	editorialMenu.setTitle('Editorial')
		#	editorialMenu.setIcon(qicons.qshot.cut.getQIcon())
		#	self.addAction(editorialMenu.menuAction())


	def setupActions_legacy(self, slected=None, shotSelected=True):
		"""Spermageddon, BUkkene and older - 2020 path template"""
		[self.removeAction(ac) for ac in self.actions()]
		slected = slected or self.selectedEntities()
		#stop_motion = slected[0]['project']['technique']=='Stop Motion'
		if not self.projectpaths:
			self.projectpaths = _projectpaths_from_selected(slected[0])

		actions = [
			# name,             key,             path,  enable
		    ('Sequence Folder', ppk.SEQDIR,         '',  True),
		    ('Current Version', 'current_version',  '',  shotSelected),
		    ('','','',''),]

		actions.extend([
			('Anim Folder',     ppk.ANIMDIR,         '', True),
			('Light Folder',    ppk.LIGHTDIR,        '', shotSelected),
			('Comp Folder',     ppk.COMPDIR,         '', shotSelected),
			#('','','',''),
			#('Anim Output',     ppk.OUTPUT_ANIM,     '', shotSelected)]
		])

		"""
			actions.extend([
				('Anim Cache',       ppk.OUTPUT_CACHE_ANIM, '', shotSelected),
				('Asset Sim',        ppk.OUTPUT_ASSETSIM,   '', shotSelected),
				('Crowd Sim',        ppk.OUTPUT_CROWDSIM,   '', shotSelected),
				('Render Output',    ppk.OUTPUT_RENDER,     '', shotSelected),
				('Comp Output',      ppk.OUTPUT_COMP,       '', shotSelected)
			])
		if stop_motion:
			from qshot.sm import _GRINI_MOVIES
			if slected[0]['project']['code'] in _GRINI_MOVIES:
				actions.extend([
					('','','',''),
					('Take Folder',     'takedir',         '', shotSelected),
					('Plate Folder',    'platedir',        '', shotSelected)
				])
			else:"""
		if slected[0]['projectname'] == 'kardemommeby':
			actions.extend([
				('Slate Folder',    'slatedir',         '', shotSelected),
				('Plate Folder',    'platedir',        '', shotSelected),
			])

		for name, key, path, enable in actions:
			options = {}
			if isinstance(path, dict):
				options = path
				path = ''
			elif path:
				qshot.RAISE_HELL('path is defined')
			if not name:
				self.addSeparator()
				continue
			if key=='current_version':
				if shotSelected:
					opdir.makeVersionFolderActions(self, slected)
					self.addSeparator()
				"""
			elif key=='takedir':
				def open_takedir_command():
					opdir.open_takefolder(self, shots=slected)
				makeAction(
					self, name,
					callback = lambda: open_takedir_command(),
					icon = self._icons.get('takedir', self._icons['default'])
				)
				"""
			elif key=='slatedir':
				def open_slatedir_command():
					opdir.open_slatefolder(self, shots=slected)
				makeAction(
					self, name,
					callback = lambda: open_slatedir_command(),
					icon = self._icons.get('takedir', self._icons['default'])
				)
			else:
				if key.startswith('outdir'):
					shitpaths = self.projectpaths.all()
					try:
						path = shitpaths[key]
					except AttributeError as err:
						qshot.core.get_app_from_parent(self).report_exception()
						continue
				else:
					path = path or self.projectpaths._ppget(
						key, step='foo',
						#path_template = self.parent().first['sourcedata']['project']['path_template']
					)

				icon = self._icons.get(key)
				if not icon:
					if key.startswith('output_'):
						icon = self._icons['output']
					else:
						icon = self._icons['output']

				self.makeFolderAction(
					parent = self,
					label = name,
					path = path,
					icon = icon,
					enabled = enable and (Path(path).exists() if CHECK_EXISTS else 1),
					callbackArgs = options
				)

		if MOV_FOLDERS:
			editorialMenu = QuicktimeMenu(
				self, self.projectpaths, showFolders=True, showMovies=False
			          )
			editorialMenu.setTitle('Editorial')
			editorialMenu.setIcon(qicons.qshot.cut.getQIcon())
			self.addAction(editorialMenu.menuAction())

		if CONFIG._old_debug_settings['show_menu_labels']:
			makeAction(self, 'm-98986')

	def showEvent(self, event):
		self.setupActions()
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


class UsdMenu(QtGui.QMenu):
	_log = loggers.getLogger(__name__+'.FolderMenu')

	def __init__(self, parent, selectedEntities):
		super(UsdMenu, self).__init__(parent)
		self.selectedEntities = selectedEntities

	def setupActions(self):
		from qshot.filesys import launch_files
		parent = qshot.get_app(self).window
		entity = self.selectedEntities[0]

		def EXECUTE(func, *args, **kwargs):
			func(*args, **kwargs)
			self._log.debug(str(func).split(' ')[1])

		makeAction(
			self, "Anim &Cache",
			lambda *x: EXECUTE(launch_files.cache_usd, 'launch', entity, 'animcache', parent),
			icon = qicons.logos.usd
		)
		makeAction(
			self, "Slap&Render",
			lambda *x: EXECUTE(
				launch_files.cache_usd, 'launch', entity, 'slaprender', parent
			),
			icon = qicons.logos.usd
		)
		makeAction(
			self, "Open AnimCache &Folder",
			lambda *x: EXECUTE(
				launch_files.cache_usd, 'open_cachedir', entity, 'animcache', parent
			),
			icon = qicons.filetypes.folder
		)
		makeAction(
			self, "Open SlapRender Fol&der",
			lambda *x: EXECUTE(
				launch_files.cache_usd, 'open_cachedir', entity, 'slaprender', parent
			),
			icon = qicons.filetypes.folder
		)

	def showEvent(self, event):
		self.setupActions()
		super(UsdMenu, self).showEvent(event)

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
		getpath = self.projectpaths._ppget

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
			    ('Shot Denoise movie ',       'movie_shot_denoise',      getpath('movie_shot', step='denoise')),
			    ('Shot Cleanup movie ',       'movie_shot_cleanup',      getpath('movie_shot', step='cleanup')),
			    ('Shot Comp movie ',          'movie_shot_comp',         getpath('movie_shot', step='comp')),
			    ('','',''),
			    ('Shot Denoise movie folder', 'moviedir_shot_denoise',   getpath('movie_shot', step='denoise')),
			    ('Shot Cleanup movie folder', 'moviedir_shot_cleanup',   getpath('movie_shot', step='cleanup')),
			    ('Shot Comp movie folder',    'moviedir_shot_comp',      getpath('movie_shot', step='comp'))])
		else:
			if showMovies:
				actions.extend([
				    ('Shot Animatic movie',   'movie_shot_animatic',     getpath('movie_shot', step='animatic')),
				    ('Shot Layout movie',     'movie_shot_layout',       getpath('movie_shot', step='layout')),
				    ('Shot Block movie',      'movie_shot_block',        getpath('movie_shot', step='block')),
				    ('Shot Anim movie',       'movie_shot_anim',         getpath('movie_shot', step='anim')),
				    ('Shot Render movie',     'movie_shot_render',       getpath('movie_shot', step='light')),
				    ('Shot Comp movie ',      'movie_shot_comp',         getpath('movie_shot', step='comp'))])

			if showFolders:
				actions.append(('','',''))
				if slected and slected[0]['projectname']=='sabeltann':
					# dbconfig
					actions.append(['Animatic Folder',  'animaticdir',
							        Path('N:/sabeltann/editorial/qshot_import/animatic3.5/%s_animatic3.5_v001' % slected[0]['seqname'])])
				actions.extend([
				    ('Shot Animatic movie folder', 'moviedir_shot_animatic', getpath('movie_shot', step='animatic')),
				    ('Shot Layout movie folder',   'moviedir_shot_layout',   getpath('movie_shot', step='layout')),
				    ('Shot Block movie folder',    'moviedir_shot_block',    getpath('movie_shot', step='block')),
				    ('Shot Anim movie folder',     'moviedir_shot_anim',     getpath('movie_shot', step='anim')),
				    ('Shot Render movie folder',   'moviedir_shot_render',   getpath('movie_shot', step='light')),
				    ('Shot Comp movie movie',      'moviedir_shot_comp',     getpath('movie_shot', step='comp'))])
				#('','',''),
				#('Seq Anim movie',  'movie_seq_anim',   getpath('movie_sequence',step='block')),
				#('Seq Render movie','movie_seq_render', getpath('movie_sequence',step='light')),
				#('Seq Comp movie ', 'movie_seq_comp',   getpath('movie_sequence',step='comp'))
		self.addSeparator()

		for name, key, path in actions:
			if name == '':
				self.addSeparator()
			else:
				if 'moviedir' in key:
					action = makeAction(self, name,
					                    lambda x, pth=path: pth.selectfile(),
					                    icon = qicons.folders.folder_mov,
					                    enabled = (path.exists() if CHECK_EXISTS else True))
					action.setToolTip(path.parent.str)
				else:
					callback = (
						os.startfile if key in ('editdir', 'animaticdir')
						else self.startfile
					)
					action = makeAction(self, name,
					                    lambda x, pth=path, cb=callback: cb(pth),
					                    icon = (qicons.folders.folder_mov
					                            if key in ('editdir','animaticdir')\
					                            else qicons.filetypes.mov),
					                    enabled = (path.exists() if CHECK_EXISTS else True))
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
		if MOV_FOLDERS:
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
		self.setupActions(slected, shotSelected)

		self.addSeparator()
##		self.quickTimeMenu.projectpaths = self.projectpaths
##		self.quickTimeMenu.setupActions(slected)
##		for ac in self.quickTimeMenu.actions():
			#shotOpenAction = self.folderMenu._open_shotfolder_action()
##			self.addAction(ac)

	def _debug_info(self):
		selected = self.app18.page().selectedEntities()
		return {
			'-selected_entities': [(x['id'], x['code']) for x in selected],
			'-project': selected[0]['projectname'],
			'-page': self.app18.page()._debug_info(),
		}


class SmFolderButtonMenu(FolderButtonMenu):
	pass

"""
class PlayListMenu(QtGui.QMenu):
	_playlists = {}
	def __init__(self, parent):
		super(PlayListMenu, self).__init__(parent)

	def showEvent(self, evemt):
		self.clear()
		#if not self._playlists:
		playlists = self._fetchPlayLists()
		print(playlists, len(playlists))
		for playlist in playlists:
			makeAction(
				self, playlist['code'],
				lambda x, p=playlist: self._add_to_playlist(p)
			)
		self.addSeparator()
		makeAction(
			self, 'Create New Playlist',
			lambda x: self._create_new_playlist()
		)
		makeAction(
			self, 'Refresh Playlists',
			lambda x: setattr(self, '_playlists', None)
		)
		super(PlayListMenu, self).showEvent(evemt)

	def _fetchPlayLists(self):
		import qshot.api as api
		playlists = api._gui_find(
			'Playlist',
             project_id = self.parent().first['sourcedata']['project']['id'],
             order_by = 'created_at',
             map_entity = False
		)
		playlists = sorted(playlists._raw or [], key=lambda pl: pl['created_at'])
		playlists.reverse()
		return playlists
"""

def _projectpaths_from_selected(entity):
	if entity['entity_type']=='Sequence':
		paths = path_template.PathTemplate(
			entity['projectname'], entity['code'], ''
		)

	elif entity['entity_type']=='Shot':
		paths = path_template.PathTemplate(
			entity['projectname'], entity['seqname'], entity['code']
		)
	else:
		raise NotImplemented('_projectpaths_from_selected: %s' % entity['entity_type'])
	return paths
