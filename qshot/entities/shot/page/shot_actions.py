# -*- coding: utf-8-*-
import os, sys
import qshot
from qshot import Path, C
from qshot import api
from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))


class submit_slapcomp(qshot.Command):
	_lazy = 'lazyrefactor'

	def main(self):
		jobs = []
		try:
			import qnuke.qube.submit_slap as slap
		except ImportError:
			# hack as hack can
			sys.path.append(r'S:\pipeline\qscripts\qnuke\qnuke-slap')
			import qnuke.qube.submit_slap as slap
		for shot in self.args['entities']:
			jobs.append(slap.submit_slap(shot['projectname'], shot['code'],
			                             shot['cut_in'], shot['cut_out']))
		if len(jobs)>2:
			self.messageBox('info', 'Submitted Qube jobs %i-%i'
			                % (jobs[0]['id'], jobs[-1]['id']))
		else:
			self.messageBox('info', 'Submitted Qube job%s %s'
			                % ('' if len(jobs)==1 else 's',
			                   ', '.join(map(str, [j['id'] for j in jobs]))))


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
			takequery = api._fnd('Take', fancyfilters=filters)
			#take = api._fnd('Shot', id=parent.first.sourcedata['id'], joinedload=['takes'])
			if not takequery.records:
				self.warning('This shot has no takes')
				return False

			take = takequery.data[0]
		else:
			take = entity

		import qshot.sm.takepaths as dragpaths
		paths = dragpaths.get_paths(**take)
		paths = dragpaths.local_machine_hack(paths)
		self.take, self.entity, self.filters, self.paths = take, entity, filters, paths
		return paths


class __export_html_shotlist(qshot.Command):
	LOG.info('')
	def main(self):
		pth = qshot.ROOT+ "/projects/hakkebakke/scripts/export_breakdown_shotlist.pyw"
		os.startfile(pth)


class launch_dragonframe(open_takefolder):
	LOG.info('')
##	# equivalent action in take_menu
##	def get_paths():
##		take = menu.first.sourcedata
##		import qshot.sm.takepaths as dragpaths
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
		import qshot.sm.takepaths as dragpaths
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

def kill_dragonframe(widget=None):
	LOG.info('')
	if not widget is None:
		reply = QtGui.QMessageBox.question(widget,
									'DragonSlayer', u'Are you sure you want to kill DragonFrame?',
									QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
									QtGui.QMessageBox.No)
		if reply==QtGui.QMessageBox.No:
			return
	os.system("taskkill /im dragonframe.exe /f")
	import time
	time.sleep(0.1)

	try:
		# Delete the logfile, in order to avoid messages about Dragon quitting unexpectedly
		Path(r'%USERPROFILE%\AppData\Local\Temp\DZED\Dragonframe\Dragonframe.txt').expandvars().remove()
	except Exception as err:
		print repr(err)




def split_shot(parent, shot):
	LOG.info('')
	import qshot.editorial.modify_shots as modify_shots
	import qshot.qt.qthelpers as qth
	import qshot.ui.shot_split_ui
	new_shotname = ''
	if shot['code'].endswith('.0'):
		from qshot.api.find import _fnd
		dot_5 = _fnd('Shot', code=shot['code'][:-1]+'5',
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

			self.buttonBox = QtGui.QDialogButtonBox(self)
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
		parent.signal_reloadData.emit()

	dialog = CreateSubshotDialog(parent)
	dialog.setWindowTitle(shot['code'])
	dialog.setWindowIcon(qicons.shotgun.Shot_duplicate.getQIcon())
	dialog.ok.connect(lambda x: do_it(parent, shot, x))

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


def create_slate(parent, shots, callback=None):
	def show_create_dialog(name='', try_again=False):
		if try_again:
			msg = 'A slate with this name already exists.\nPlease choose another name'
		else:
			msg = 'Enter Slate Name'
		name, ok = QtGui.QInputDialog.getText(parent, 'Create Slate', msg,
												 QtGui.QLineEdit.Normal, name)
		return name, ok

	name, ok, try_again = '', True, False
	while 1:
		if not ok:
			return
		name, ok = show_create_dialog(name, try_again)
		if not ok:
			return
		existing = api.find('Slate', project_id=shots[0]['project_id'], code=name)
		if existing:
			try_again = True
			continue

		slate = api.slate.create_slate(shots[0]['project'], shots,
									   name=name, auto_set_name=False)
		if callback:
			callback(slate)

		QtGui.QMessageBox.information(parent, 'Nice!',
									  'Created slate               ',
									  QtGui.QMessageBox.Ok)
		return

def _create_take_action(menu):
	"""Called from ShotMenu"""
	is_shot = menu.first.sourcedata['entity_type']=='Shot' # not Cut or something - CutPage hack 38292
	if menu.first.sourcedata['entity_type']=='Slate':
		return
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

		qth.makeAction(menu, 'Create Slate',
					   lambda *x: create_slate(menu.parent(), menu.selectedEntities(),
											   lambda sl: menu.signal_reloadData.emit()),
					   qicons.film.camera_negative)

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


def open_version_folders(parent, versions):
	# 33893s - merge with C:\qvisten_pipeline\qshot-dev\qshot\commands.py
	import qshot.actions.open_dir as ac
	LOG.info('')
	if len(versions)>10 and parent:
		parent.appCommand.emit(C.signal_showAppMessage,
		                       {'level': 'warn',
		                        'message': 'Can\'t open more than 10 folders at a time'})
		return
	missing = []

	def callback(entity_type, entity, projectpaths, path, exists):
		if not exists:
			missing.append(path)

	for version in versions:
		ac.open_dir_command('Version', version, callback=callback)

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
	if (versions not in ('deferred_load', [], None)
	    and not (isinstance(versions, list) and versions[0]=='deferred_load')):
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
		daddy.signal_reloadData.emit()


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
		daddy.signal_reloadData.emit()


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
		daddy.signal_reloadData.emit()


def addAssets(page, targetRow, selectedRows, addEntities):
	# A bit similar to shotform_assetboxes.save(),
	# but that is being phased out, so we have another version here
	LOG.info('')
	import qshot.api as api
	if targetRow['id'] in [x['id'] for x in selectedRows]:
		# Assign dropped entities on all selected rows
		targetEntities = selectedRows
	else:
		targetEntities = [targetRow]

	targetEntities = api.resolve(targetEntities[0]['entity_type'],
								 targetEntities, project=page.project)
	addEntities = api.resolve(addEntities[0]['entity_type'],
							  addEntities, project=page.project)

	updateRowData = []
	if targetEntities[0]['entity_type']=='Shot':
		for target in targetEntities:
			target.assets.extend(addEntities)
			updateRowData[target.id] = {'assets': [x.extract() for x in target.assets]}
	elif targetEntities[0]['entity_type']=='Slate':
		for target in targetEntities:
			qshot.api.slate.set_shots(target, target.shots + addEntities, commit=True)
			#target.shots.extend(addEntities)
			updateColumns = ('name', 'seqcount', 'seqnames', 'shortname',
							 'shotnames', 'shotcount', 'assetnames',
							 'updated_at', 'updated_by_str',
							 'updated_by_id', 'id', 'entity_type')
			newData = dict((k, getattr(target, k, None)) for k in updateColumns)
			updateRowData.append(newData)

	targetEntities[0].commit()

	# FixMe: Put updateRows and other imnportant update things on Page, so that
	# it's done simultaneously on main grid and form grid?
	page.PANELS._mainGrid().gridUpdater.updateRows(updateRowData, highlight=True,
												   caller='shot_actions.addAssets')

	detailsGrid = page.PANELS._detailsGrid()
	if detailsGrid:
		detailsGrid.updateRows(updateRowData, highlight=True,
							   caller='shot_actions.addAssets')
		details = page.PANELS._detailsTab()
		details._loadShotPanel(details.current_entity, force=True)

	# Reload LinkedAssetsTab subtab
	if targetEntities[0]['entity_type']=='Shot' and addEntities[0]['entity_type']=='Asset':
		from qshot.gui.pages.tabs import TABNAMES, LazyWidget
		tab = page.PANELS._bottomPane().tabs[TABNAMES.shotPage_linkedAssets]
		# No point reloading unless the target we added addEntities to is actually selected
		if not isinstance(tab, LazyWidget):
			if any([s['id']==target.id for s in page._pageSelectedEntities()]):
				tab.loadPanel(page._pageSelectedEntities())


##def addAssets(page, targetRow, selectedRows, assets):
##	# A bit similar to shotform_assetboxes.save(),
##	# but that is being phased out, so we have another version here
##	LOG.info('')
##	import qshot.api as api
##	if targetRow['id'] in [x['id'] for x in selectedRows]:
##		# Assign dropped assets on all selected rows
##		shots = selectedRows
##	else:
##		shots = [targetRow]
##
##	shots = api.resolve('Shot', shots, project=page.project)
##	assets = api.resolve('Asset', assets, project=page.project)
##
##	updateRowArgs = {
##		'key': 'assets',
##		'new_data': {},
##		'caller': 'shot_actions.addAssets',
##		'highlight': True
##	}
##	for shot in shots:
##		shot.assets.extend(assets)
##		shot.commit()
##		updateRowArgs['new_data'][shot.id] = [x.extract() for x in shot.assets]
##
##	# All this refresh gui code all over the place...
##	page.PANELS._mainGrid().gridUpdater.injectColumn2017(**updateRowArgs)
##
##	detailsGrid = page.PANELS._detailsGrid()
##	if detailsGrid:
##		detailsGrid.gridUpdater.injectColumn2017(**updateRowArgs)
##		details = page.PANELS._detailsTab()
##		details._loadShotPanel(details.current_entity, force=True)
##
##	# Reload LinkedAssetsTab subtab
##	from qshot.gui.pages.tabs import TABNAMES, LazyWidget
##	tab = page.PANELS._bottomPane().tabs[TABNAMES.shotPage_linkedAssets]
##	# No point reloading unless the shot we added assets to is actually selected
##	if not isinstance(tab, LazyWidget):
##		if any([s['id']==shot.id for s in page._pageSelectedEntities()]):
##			tab.loadPanel(page._pageSelectedEntities())