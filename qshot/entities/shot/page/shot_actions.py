# -*- coding: utf-8-*-
import os, sys
import qshot
from qshot import Path, C
import qshot.api as api
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))


class open_takefolder(qshot.Command):
	LOG.info('')
	_extra_report_data = ['entity_info', 'takefolder']

	def main(self):
		self.paths = self.get_paths()
		if self.paths is False:
			return
		if self.paths is None:
			raise Exception('No paths')

		ERRLOG = self.entity_info = self.parent._debug_info()
		path = self.takefolder = self.paths['scene_dir'].replace('//','/')

		if not path.exists():
			self.warning('Cannot find %s' % path)
		else:
			path.startfile()


	def get_paths(self):
		if 'shots' in self.args:
			entity = self.args['shots'][0]
		else:
			entity = self.parent.first.sourcedata

		if entity['entity_type'] == 'Cut': # CutPage hack 38292
			entity = entity['shot']

		if entity['entity_type'] == 'Shot':
			filters = [['shots>Shot.id', 'is', [entity['id']]],
			           ['status', 'is_not', 'planned']]
			takequery = api.find('Take', fancyfilters=filters)
			#take = api.find('Shot', id=parent.first.sourcedata['id'], joinedload=['takes'])
			if not takequery.records:
				self.warning('This shot has no takes')
				return False

			take = takequery.data[0]
		else:
			take = entity

		import qshot.programs.dragon.paths as dragpaths
		paths = dragpaths.get_paths(**take)
		paths = dragpaths.local_machine_hack(paths)
		self.take, self.entity, self.filters, self.paths = take, entity, filters, paths
		return paths



class export_html_shotlist(qshot.Command):
	LOG.info('')
	def main(self):
		pth = qshot.ROOT+ "/projects/hakkebakke/scripts/export_breakdown_shotlist.pyw"
		os.startfile(pth)


#def launch_dragonframe(menu):

class launch_dragonframe(open_takefolder):
	LOG.info('')
##	# equivalent action in take_menu
##	def get_paths():
##		take = menu.first.sourcedata
##		import qshot.programs.dragon.paths as dragpaths
##		return dragpaths.get_paths(**menu.first.sourcedata)

	def main(self):
		path = self.get_paths()['scene_dir'].replace('//','/')
		if not path.exists():
			QtGui.QMessageBox.warning(menu, 'Error',
				                      'Cannot find %s'%path,
				                      QtGui.QMessageBox.Ok)
		else:
			import subprocess
			subprocess.Popen('"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe" "%s"' % path)


def launch_xsheet(menu, kill=False, texteditor=False):
	LOG.info('')
	if kill:
		kill_dragonframe(None)
	def get_paths():
		take = menu.first.sourcedata
		import qshot.programs.dragon.paths as dragpaths
		return dragpaths.get_paths(**menu.first.sourcedata)

	paths = get_paths()
	if not paths['xsheet'].exists():
		QtGui.QMessageBox.warning(menu, 'Error',
		                          'Cannot find %s'%paths['xsheet'],
		                          QtGui.QMessageBox.Ok)
	else:
		if texteditor:
			import os
			os.startfile(paths['xsheet'])
		else:
			import subprocess
			subprocess.Popen('"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe" "%s"' \
			                 % paths['xsheet_dir'].replace('//','/'))

def kill_dragonframe(widget):
	LOG.info('')
	import os
	reply = QtGui.QMessageBox.question(widget,
	                            'DragonSlayer', u'Are you sure you want to kill DragonFrame?',
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)
	if reply==QtGui.QMessageBox.Yes:
		os.system("taskkill /im dragonframe.exe /f")
		if widget:
			launch_dragonframe(widget)


def split_shot(parent, shot):
	LOG.info('')
	import qshot.editorial.modify_shots as modify_shots
	from qshot.qt import QtGui, QtCore, Qt
	import qshot.qt.qthelpers as qth
	import qshot.ui.shot_split_ui
	new_shotname = ''
	if shot['code'].endswith('.0'):
		from qshot.api.find import find
		dot_5 = find('Shot', code=shot['code'][:-1]+'5',
		             project_id=shot['project_id'])
		if not dot_5['records']:
			new_shotname = shot['code'][:-1] + '5'

	class SplitShotDialog(QtGui.QDialog):
		shotCreated = QtCore.Signal(object)
		def __init__(self, parent, shot, new_name=''):
			super(SplitShotDialog, self).__init__(parent)
			LOG.info('')
			self.shot = shot
			self.gui = qshot.ui.shot_split_ui.Ui_Dialog()
			self.gui.setupUi(self)

			self.gui.l_source_shot.setText('Split Shot %s' % shot['code'])
			self.gui.w_shotname.setText(new_name)
			self.gui.w_startframe.setValue(-1)
			if shot.get('version_latest'):
				self.gui.w_version_id.setValue(shot['version_latest']['id'])

		def accept(self):
			LOG.info('')
			code = qth.getValue(self.gui.w_shotname)
			startframe = qth.getValue(self.gui.w_startframe)
			versions = qth.getValue(self.gui.w_version_id)
			try:
				shot = modify_shots.split_shot(self.shot['project'], self.shot,
					                           second_shot_startframe = startframe,
					                           second_shot_name = code,
					                           versions = versions)
			except Exception as err:
				QtGui.QMessageBox.critical(self, 'Error', str(err),
							  QtGui.QMessageBox.Ok)
				raise type(err), err, sys.exc_info()[2]

			self.shotCreated.emit(shot)
			self.close()

	dialog = SplitShotDialog(parent, shot, new_shotname)
	dialog.setModal(False)
	def callback(new_shot):
		parent.signal_command.emit('reloadPage',
		                           {'select_rows': [shot['id'], new_shot['id']]})
	dialog.shotCreated.connect(callback)
	parent._split_shot_dialog = dialog
	dialog.show()


def create_subshots(parent, shot):
	class CreateSubshotDialog(QtGui.QDialog):
		ok = QtCore.Signal(list)

		def __init__(self, parent):
			super(CreateSubshotDialog, self).__init__(parent)
			LOG.info('')
			lay = QtGui.QVBoxLayout(self)
			self.setLayout(lay)

			self.label = QtGui.QLabel(('Enter the names for the shots you want to create.\n'
			                           'You can use q001.0_s001.0b, q001.0_s001.0c, etc'), self)
			lay.addWidget(self.label)
			self.shotLineEdits = []
			for i in range(4):
				self.shotLineEdits.append(QtGui.QLineEdit(self))
				lay.addWidget(self.shotLineEdits[-1])

			#self.copyAnimatic = QtGui.QCheckBox('Copy All Versions')
			self.buttonBox = QtGui.QDialogButtonBox(self)
			#self.buttonBox.setOrientation(Qt.Vertical)
			self.buttonBox.setStandardButtons(QtGui.QDialogButtonBox.Ok |  QtGui.QDialogButtonBox.Cancel)
			self.buttonBox.accepted.connect(self.accept)
			self.buttonBox.rejected.connect(self.reject)
			lay.addWidget(self.buttonBox)

		def accept(self):
			LOG.info('')
			childnames = [w.text() for w in self.shotLineEdits if w.text()]
			if not childnames:
				QtGui.QMessageBox.critical(self, 'Buuuaaargggh',
					                       'Enter some names, you bozo',
					                       QtGui.QMessageBox.Ok)
			else:
				self.ok.emit(childnames)
				#super(CreateSubshotDialog, self).accept()

	def do_it(parent, shot, childnames):
		LOG.info('')
		import qshot.api.shot
		try:
			qshot.api.shot.create_subshots(shot, childnames)
		except Exception as err:
			if isinstance(err, (qshot.exc.UserError, qshot.exc.ArgumentError, qshot.exc.UniqueNameError)):
				QtGui.QMessageBox.critical(parent, err.__class__.__name__,
				                           unicode(err), QtGui.QMessageBox.Ok)
				return
			else:
				QtGui.QMessageBox.critical(parent, 'Error', repr(err),
				                           QtGui.QMessageBox.Ok)
				raise type(err), err, sys.exc_info()[2]

		QtGui.QMessageBox.information(parent, 'Done',
		                              'Created %i subshots' % len(childnames),
			                           QtGui.QMessageBox.Ok)
		parent.signal__reload_data.emit()

	dialog = CreateSubshotDialog(parent)
	dialog.setWindowTitle(shot['code'])
	dialog.setWindowIcon(qicons.shotgun.Shot_duplicate.getQIcon())
	dialog.ok.connect(lambda x: do_it(parent, shot, x))

	#pos = QtGui.QCursor.pos()
	#dialog.move(pos)
	dialog.setModal(False)
	parent._create_subshots_dialog = dialog
	dialog.show()





def apply_audio(menu):
	LOG.info('')

	class Dialog(QtGui.QDialog):
		goBaby = QtCore.Signal(dict)

		def __init__(self, parent):
			super(Dialog, self).__init__(parent)
			layout = QtGui.QVBoxLayout(self)
			self.inputField = QtGui.QLineEdit()
			self.butt = QtGui.QPushButton('Apply')
			self.butt.clicked.connect(self.save)
			layout.addWidget(self.inputField)
			layout.addWidget(self.butt)
			self.setLayout(layout)

		def save(self, *x):
			path = self.inputField.text()
			if not Path(path).exists():
				QtGui.QMessageBox.critical(menu.parent(), 'Error',
				                              '%s could not be found' % path,
				                              QtGui.QMessageBox.Ok)
			api.shot.apply_audio(menu.selectedEntities(), path)
			self.close()

	dialog = Dialog(menu.parent())
	pos = QtGui.QCursor.pos()
	dialog.move(pos)
	dialog.setModal(True)
	dialog.show()


# FITTE
##	def create_xsheet(*x):
##		shot = menu.first.sourcedata
### only show this if the sheet actually exists
####		reply = QtGui.QMessageBox.question(menu,
####		                        'Create Xsheet for %s' % shot['code'],
####			                    "If the xsheet already exists, it will be saved to a subfolder named '_xsheet_backup'",
####		                        QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
####		                        QtGui.QMessageBox.Ok)
####		if reply==QtGui.QMessageBox.Cancel:
####			return
##		import qshot.programs.dragon.commands as dcmd
##		paths = dcmd.create_xsheets(shot['projectname'],
##		                            shot['seqname'],
##		                            shotname = shot['code'],
##		                            overwrite=True, # hmmm, isnt this redundant when backup is True
##		                            backup=True,
##		                            return_created_xsheets=True)
##		QtGui.QMessageBox.information(menu, 'Created Xsheet',
##		                              'Created %s' '\n'.join(paths),
##		                              QtGui.QMessageBox.Ok)
##
##
##	qth.makeAction(menu, u'Create Xsheet',
##	               create_xsheet,
##	               qicons.qshot.xsheet)



def _create_take_action(menu):
	"""Called from ShotMenu"""
	is_shot = menu.first.sourcedata['entity_type']=='Shot' # not Cut or something - CutPage hack 38292
	def open_qtake(*x):
		menu.signal_command.emit('show_qtake',  {'shot_record': menu.first.sourcedata})

	def emit_command(what):
		menu.signal_command.emit(what, {})

	versions = [row['sourcedata']['version_latest'] \
	            for row in menu.selected if row['sourcedata']['version_latest']]

	qth.makeAction(menu, 'Open Shot Folder',
	               lambda *x: emit_command('open_dir'),
                   qicons.actions.nounproject_folder_open.getQIcon())

	qth.makeAction(menu, 'Open Dragon Project Folder',
	                lambda *x: open_takefolder(menu),
	                qicons.apps.dragon_framefolder_16)

	qth.makeAction(menu, 'Open Current Version Folder',
	               lambda: open_version_folders(menu, versions),
	               qicons2.filetype_folder_open,
	               enabled=len(versions))
	menu.addSeparator()


	if is_shot:
		qth.makeAction(menu, 'QTake', open_qtake, qicons.film.camera_negative)

		dragonMenu = QtGui.QMenu(menu)
		if 1:
			dragonMenu.setTitle("Dragonframe")
			dragonMenu.setIcon(qicons.apps.dragon_head16.QIcon)
			qth.makeAction(dragonMenu, 'Open Shot in DragonFrame',
				           lambda *x: launch_dragonframe(menu),
				           qicons.apps.dragon_head16)
			qth.makeAction(dragonMenu, u'Force Open Shot in DragonFrame',
				           lambda *x: kill_dragonframe(menu),
				           qicons.actions.kill)

			qth.makeAction(dragonMenu, 'Open Xsheet in DragonFrame',
				           lambda *x: launch_xsheet(menu),
				           qicons.qshot.xsheet)

			qth.makeAction(dragonMenu, u'Force Open Xsheet in DragonFrame',
				           lambda *x: launch_xsheet(menu, True),
				           qicons.actions.kill)

			qth.makeAction(dragonMenu, u'Open Xsheet in Text Editor',
				           lambda *x: launch_xsheet(menu, None, True),
				           qicons.qshot.xsheet)
			menu.addMenu(dragonMenu)

	#solan_search_for_comp_versions(menu)

	import qshot.sm.nuke.nuke_sm_actions as nukeactions
	nukeactions.buildMenu(menu, menu.first.sourcedata)

	menu.addSeparator()


def copy_shit(menu):
	LOG.info('')
	import qshot.scratch
	qshot.scratch.copy_shit(menu)




# may ways of doing this:

##def showExportMovieWindow(parent, *x):
##	import qshot.entities.shot.shot_commands_branch_fail as sc
##	sc.exportMovieWindow([x.sourcedata for x in parent.selected], parent)

##def batchExportMovies(parent, step):
##	import qshot.entities.shot.shot_commands_branch_fail as sc
##	sc.batch_export_quicktime([x.sourcedata for x in parent.selected], step)

##def batchExportMoviesWindow(parent, shots):
##	if isinstance(parent, QtGui.QMenu):
##		if selectedOnly:
##			shots = parent.selectedEntities()
##		else:
##			shots = parent.entities
##
##	import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
##	window = gui.Window(parent, shots=shots)
##	#parent._EXPORT_MOVIES_GUI.show()
##	window.show()
##	return window


##def batchExportMoviesWindow2(parent, shots):
##	import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
##	parent._EXPORT_MOVIES_GUI = gui.Window(parent, shots=shots)
##	parent._EXPORT_MOVIES_GUI.show()


### now, THIS is the newest
##def showExportMovieWindow2016(page, what):
##	shots = page.ENTITY_LIST2 if what == 'export_all_mov' \
##	    else page.selectedEntities()
##
##	import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
##	window = gui.Window(page.widget, shots=shots)
##	window.show()
##	page._pageWindows.setdefault('ExportMovieWindow', [])
##	# use weakref here
##	page._pageWindows['ExportMovieWindow'].append(window)
##	return window

def open_version_folders(parent, versions):
	# 33893s - merge with C:\qvisten_pipeline\qshot-dev\qshot\commands.py
	LOG.info('')
	if len(versions)>10 and parent:
		parent.appCommand.emit(C.signal_showAppMessage,
		                       {'level': 'warn',
		                        'message': 'Can\'t open more than 10 folders at a time'})
		return
	import qshot.commands
	missing = []

	def callback(entity_type, entity, projectpaths, path, exists):
		if not exists:
			missing.append(path)

	for version in versions:
		qshot.commands.open_dir('Version', version, callback=callback)

	if missing:
		if parent:
			QtGui.QMessageBox.warning(parent, 'Not found',
				                      'Could not find\n' + '\n'.join(missing),
				                      QtGui.QMessageBox.Ok)
		else:
			raise OSError('Could not find' + ', '.join(missing))


def _action_open_version_folders(parent, versions,
                                 label='Open Version Folder', max_folders=10):
	enabled = False
	if versions not in (["deferred_load"],'deferred_load',[],None):
		if len(versions) <= max_folders:
			for v in versions:
				if Path(v['path_root'], v['path_base']).parent.exists():
					enabled = True
					break
		if len(versions)>1 and label=='Open Version Folder':
			label += 's'

	qth.makeAction(parent, label,
	               lambda: open_version_folders(parent, versions),
	               qicons.folders.folder_imseq,
	               enabled=enabled)

def scan_versions(parent):
	LOG.info('')
	import qshot.gui.misc
	qshot.gui.misc.scan_versions(parent.selected)
	parent.appCommand.emit('info', 'Searching',
	                                ('Searching for renders. \n'
	                                 'Refresh the shotlist when the command window closes'))


def errorMessage(parent, error):
	LOG.debug(error)
	if isinstance(error, Exception):
		error = repr(error)
	if isinstance(error, (list,tuple)):
		error = '\n'.join(error)
	QtGui.QMessageBox.critical(parent, 'Error', error)

def validateSelection(daddy, daddyWidget=None):
	LOG.debug('')
	daddyWidget = daddyWidget or daddy
	slected = daddy.selectedEntities()
	if not slected:
		errorMessage(daddyWidget, "Nothing selected")
		return False
	return True


def move_to_sequence(daddy, daddyWidget=None):
	LOG.info('')
	import qshot.entities.shot.shot_commands as shot_commands

	daddyWidget = daddyWidget or daddy
	slected = daddy.selectedEntities()
	if not validateSelection:
		return

	project_id = set([x['project_id'] for x in slected])
	if len(project_id)>1:
		errorMessage(daddyWidget, "Selected shots belong to more than one project")
		return

	text, ok = QtGui.QInputDialog.getText(daddy, 'Move to Sequence', 'Sequence Name:')
	if not ok:
		return

	happy = shot_commands.move_to_sequence(list(project_id)[0], text, slected,
	                                       error_callback = lambda x: errorMessage(daddyWidget, x))
	if happy:
		QtGui.QMessageBox.information(daddyWidget, 'Happy sucker',
		                              ('Moved shots.\nPlease rename/renumber them now.'))
		daddy.signal__reload_data.emit()


def set_sequence_prefix(daddy, daddyWidget=None, showWarning=True):
	LOG.info('')
	import qshot.entities.shot.shot_commands as shot_commands

	daddyWidget = daddyWidget or daddy
	entities = daddy.entities()

	seq_id = set([x['sequence_id'] for x in entities])
	if len(seq_id)>1:
		errorMessage(daddyWidget, "Currently displayed shots belong to more than one sequence")
		return

	message = ('Are you sure you want to set the sequence prefix on each shot '
	           'name to match the parent sequence?')#Please make sure that this does '
	#           'not result in any duplicate shot names!')
	reply = QtGui.QMessageBox.question(daddyWidget, "Careful!", message,
                                       QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
	                                   QtGui.QMessageBox.Ok)
	if reply==QtGui.QMessageBox.Cancel:
		return

	result = shot_commands.set_sequence_prefix(entities)
	if isinstance(result, basestring):
		errorMessage(daddyWidget, result)
	else:
		daddy.signal__reload_data.emit()


def rename_shots(daddy, daddyWidget=None):
	LOG.info('')
	import qshot.entities.shot.shot_commands as shot_commands

	daddyWidget = daddyWidget or daddy
	view = daddy.parent()
	entities = view.CONTROLLER.sourceData()

	seq_id = set([x['sequence_id'] for x in entities])
	if len(seq_id)>1:
		errorMessage(daddyWidget, "Currently displayed shots belong to more than one sequence")
		return

	#num = ['','%i '%len(slected)][len(slected)>1]
	#s   = ['','s'][len(slected)>1]
	message = ('<h3>DANGER!</h3>'
	           'Are you sure you want to rename the shots in sequence %s?<br><br>'
	           'All shots wil be renumbered and prefixed with the '
	           'sequence name according to the order they are <i>currently</i>. '
	           'shown - so make sure you sort correctly them by name, cut point, '
	           'or any other column first.<br><br>'
	           'Please, only do this if you fully understand how this works '
	          ' and know how to fix it if something goes wrong!') % (entities[0]['seqname'])
	reply = QtGui.QMessageBox.question(daddyWidget, "Careful!", message,
                                       QtGui.QMessageBox.Ok | QtGui.QMessageBox.Cancel,
	                                   QtGui.QMessageBox.Ok)
	if reply==QtGui.QMessageBox.Cancel:
		return

	happy = shot_commands.rename_shots(entities, daddyWidget)

	if happy:
		#QtGui.QMessageBox.information(daddyWidget, 'Happy sucker',
		#                              ('Renamed/renumbered shots.'))
		daddy.signal__reload_data.emit()



def copyPasteAssets(panelManager, controller, what):
	LOG.info('')
	import qshot.sm.gui.shotform_assetboxes as assetboxes
	import qshot.gui.pages.entity_page_gui as entity_page_gui
	isinstance(panelManager, entity_page_gui.PanelManager)

	page = panelManager._currentPage()
	mainWindow = panelManager._mainWindow()
	detailsTab = panelManager._detailsTab()

	projectname = page.projectname
	pasteBuffer = mainWindow.pasteBuffer
	if pasteBuffer is None:
		LOG.warn('MainWindow.pasteBuffer is None')
		pasteBuffer = mainWindow.pasteBuffer = {}

	pasteBuffer.setdefault(projectname, {})
	pasteBuffer[projectname].setdefault('Shot', {})
	pasteBuffer = pasteBuffer[projectname]['Shot']

	if not pasteBuffer:
		# Incompatibility with Copy Shot Data command
		text = QtGui.QApplication.clipboard().text()
		if text.startswith('PASTE SHOT:'):
			import qshot.api._base as api
			source_shot_id = int(text.split(' ')[-1])
			shot = api.resolve('Shot', source_shot_id, joinedload=['assets'])
			pasteBuffer = {'assets': shot.assets}

	slected = page.pageGrid.selectedData()
	if what=='copy_assets':
		assets = []
		if qshot._RELX+'assets' not in slected[0]:
			QtGui.QMessageBox.information(mainWindow, 'Error',
		                                  'No assets have been assigned to selected shot',
		                                  QtGui.QMessageBox.Ok)
			return
		for x in slected[0][qshot._RELX+'assets']:
			assets.append({'code': x['code'], 'type': x['type'], 'id': x['id']})
		pasteBuffer['assets'] = assets

	elif what.startswith('paste'):
		if what=='paste_assets':
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets'))
		elif what=='paste_other':
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets')
		                        if x['type'].lower() not in ('char','prop','set'))
		else:
			typ = what.split('_')[1]
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets')
		                        if x['type'].lower()==typ)

		if not paste_assets:
			QtGui.QMessageBox.warning(mainWindow, 'Error', 'Nothing to paste',
		                              QtGui.QMessageBox.Ok)
			return

		for slectedShot in slected:
			# Get assets that are already assigned to shot
			shot_assets = [x for x in slectedShot.get(qshot._RELX+'assets', [])
			               if x['id'] not in paste_assets]

			# Add paste assets to existing assets
			assign_assets = shot_assets + paste_assets.values()

			assetboxes.save(page,
			                project_id = slectedShot['project_id'],
			                shot_id = slectedShot['id'],
			                assets = assign_assets,
			                auto_create = False,
			                commit = False,
			                refreshGui = False)

		from qshot.sql.model import Asset
		Asset.commit()

		if detailsTab:
			detailsTab.reloadPanels()
			detailsTab.repaint()

	elif what=='clear_assets':
		assetboxes.clear(widget, [x['id'] for x in slected], refreshGui=True)
		if detailsTab:
			detailsTab.reloadPanels()
			detailsTab.repaint()



def clearShotData(widget, controller, what):
	LOG.info('')
	import qshot.api._base as api
	shot = api.resolve('Shot', widget.current_entity)

	if what in ('clear_assets', 'clear_all_shotdata'):
		shot.assets = []
		if what=='clear_assets':
			return

	if what in ('clear_shotdata', 'clear_all_shotdata'):
		for k in ['sm_anim',
		          'sm_camera',
		          'sm_moco',
		          'sm_notes',
		          'sm_passes',
		          'sm_rig',
		          'sm_set',
		          'time_of_day',]:
			shot[k] = ''
		shot.shotgroup_id = None

	if what in ('clear_vfxdata', 'clear_all_shotdata'):
		for k in ['vfx_5k',
		          'vfx_backdrop',
		          'vfx_cg',
		          'vfx_chromakey',
		          'vfx_comp',
		          'vfx_deflicker',
		          'vfx_mattepainting',
		          'vfx_prep',
		          'vfx_rigremoval',
		          'vfx_roto',
		          'vfx_setextension',
		          'vfx_tracking']:
				shot[k] = False
		shot.sm_vfx = ''
		shot.sm_mattepaint = ''

	shot.commit()

def pasteShotData(widget, source_shot, target_shot, vfx=False, tags_only=False):
	LOG.info('')
	import qshot.api.shot as api_shot
	api_shot.copy_shotdata(source_shot, target_shot, vfx, tags_only,
	                       copy_tasks=None,
	                       copy_notes=True,
	                       copy_asset_assignments=True,
	                       copy_versions=True,
	                       columns=None)

def addAssets(page, shot, assets):
	# A bit similar to shotform_assetboxes.save(),
	# but that is being phased out, so we have another version here
	LOG.info('')
	import qshot.api as api

	shot = api.resolve_one('Shot', shot, project=page.project)
	assets = api.resolve('Asset', assets, project=page.project)
	shot.assets.extend(assets)
	shot.commit()

	updateArgs = dict(key = 'assets',
	                  new_data = {shot.id: [x.extract() for x in shot.assets]},
	                  caller = 'shot_actions.dropAssets',
	                  highlight = True)

	# All this refresh gui code all over the place...
	page.PANELS._mainGrid().gridUpdater.injectColumn2017(**updateArgs)

	detailsGrid = page.PANELS._detailsGrid()
	if detailsGrid:
		detailsGrid.gridUpdater.injectColumn2017(**updateArgs)
		details = page.PANELS._detailsTab()
		details.set_entity(details.current_entity, force=True)

	# Reload LinkedAssetsTab subtab
	from qshot.gui.pages.tabs import TABNAMES, LazyWidget
	tab = page.PANELS._bottomPane().tabs[TABNAMES.shotPage_linkedAssets]
	# No point reloading unless the shot we added assets to is actually selected
	if not isinstance(tab, LazyWidget):
		if any([s['id']==shot.id for s in page.selectedEntities()]):
			tab.loadPanel(page.selectedEntities())