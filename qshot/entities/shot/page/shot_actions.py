# -*- coding: utf-8-*-
import os
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot import Path
import qshot.api as api


def makeActionShit(parent, what, *callbackArgs):
	ac = ACTION_JACKSONS[what]
	kwargs = {}
	for k in ('icon', 'enabled', 'checkable', 'checked', 'visible', 'actionGroup'):
		if k in ac:
			kwargs[k] = ac[k]
	action = qth.makeAction(parent, ac['label'],
	                        callback = lambda *x: ac['callback'](*callbackArgs),
	                        **kwargs)
	return action


class showScheduleBoard(qshot.Command):
	def main(self):
		import qshot.apps.sm_schedule.schedule_board as board
		window = self.parent
		window.setCursor(Qt.BusyCursor) # no workie
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(5000, lambda: window.setCursor(Qt.ArrowCursor))

		schdboard = board.main()
		schdboard.shown.connect(lambda: window.setCursor(Qt.ArrowCursor))
		schdboard.signal_loadShot.connect(lambda x: self.shotBoxSelected(x))
		schdboard.signal_shotUpdated.connect(lambda x: self.shotUpdated(x))

		child_guis = window.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT
		child_guis['sm_schedule_board'].append(schdboard) # deleteLater?

	def shotPage(self):
		page = self.parent.page()
		if page.page_type == 'Shot' and page.projectname == 'hakkebakke':
			return page

	def shotBoxSelected(self, shots):
		shot = shots[0]
		if not shot:
			return
		page = self.parent.page()
		if page.page_type == 'Shot' and page.projectname == 'hakkebakke'\
			and shot['id'] in [x['id'] for x in page.ENTITY_LIST2]:
				page.GRID.select_rows_by_id([shot['id']],
				                             emit_selection_changed=True)

		else:
			args = {'sequences': [shot.seqname],
			        'shot_ids': [shot.id]}
			self.parent._command_delegator('jump_to', args)

	def shotUpdated(self, args):
		shotPage = self.shotPage()
		if shotPage:
			shotPage.GRID.inject_column('sched_date', {args['id']: args['sched_date']})
			shotPage.GRID.inject_column('sched_unit', {args['id']: args['sched_unit']})


class open_takefolder(qshot.Command):
	_extra_report_data = ['entity_info', 'takefolder']

	def main(self):
		self.paths = self.get_paths()
		if self.paths is None:
			raise Exception('No paths')

		self.entity_info = self.parent.info()['first selected entity']
		path = self.takefolder = self.paths['scene_dir'].replace('//','/')

		if not path.exists():
			self.warning('Cannot find %s' % path)
		else:
			path.startfile()


	def get_paths(self):
		entity = self.parent.first.sourcedata

		if entity['entity_type'] == 'Shot':
			filters = [['shots>Shot.id', 'is', [entity['id']]],
			           ['status', 'is_not', 'planned']]
			takequery = api.find('Take', fancyfilters=filters)
			#take = api.find('Shot', id=parent.first.sourcedata['id'], joinedload=['takes'])
			if not takequery.records:
				self.warning('This shot has no takes')
				return None

			take = takequery.data[0]
		else:
			take = entity

		import qshot.programs.dragon.paths as dragpaths
		paths = dragpaths.get_paths(**take)

		self.take, self.entity, self.filters, self.paths = take, entity, filters, paths
		return paths

class export_html_shotlist(qshot.Command):
	def main(self):
		pth = qshot.ROOT+ "/projects/hakkebakke/scripts/export_breakdown_shotlist.pyw"
		os.startfile(pth)


def launch_dragonframe(menu):
	# equivalent action in take_menu
	def get_paths():
		take = menu.first.sourcedata
		import qshot.programs.dragon.paths as dragpaths
		reload(dragpaths)
		return dragpaths.get_paths(**menu.first.sourcedata)
	path = get_paths()['scene_dir'].replace('//','/')
	if not path.exists():
		QtGui.QMessageBox.warning(menu, 'Error',
		                          'Cannot find %s'%path,
		                          QtGui.QMessageBox.Ok)
	else:
		import subprocess
		subprocess.Popen('"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe" "%s"' % path)


def launch_xsheet(menu, kill=False, texteditor=False):
	if kill:
		kill_dragonframe(None)
	def get_paths():
		take = menu.first.sourcedata
		import qshot.programs.dragon.paths as dragpaths
		reload(dragpaths)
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
	import os
	reply = QtGui.QMessageBox.question(widget,
	                            'DragonSlayer', u'Are you sure you want to kill DragonFrame?',
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)
	if reply==QtGui.QMessageBox.Yes:
		os.system("taskkill /im dragonframe.exe /f")
		if widget:
			launch_dragonframe(widget)


def apply_audio(menu):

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
			import qshot.api.shot as api_shot
			api_shot.apply_audio(menu.selectedEntities(), path)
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


def submit_pushcrop(menu): # 2.37 pushCrop
	import qshot.apps.sm_nuke.submit_pushcrop_to_qube as submitpush
	reload(submitpush)
	reply = QtGui.QMessageBox.question(menu,
	                                   'Are you sure you want to_',
	                                   'Are you sure you want to submit a crop/pushin job?\nThis is NOT the same as a denoise job!',
	                                   QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
	                                   QtGui.QMessageBox.Yes)
	if reply==QtGui.QMessageBox.No:
		return
	shots = [x.sourcedata for x in menu.selected]

	messages, jobs = submitpush.submit(shots)
	messages, jobs
	text = ''
	if jobs:
		text += 'Submitted %i job%s\n' % (len(jobs), ('','s')[len(jobs)>1])
	else:
		text += 'No jobs submitted\n'
	if messages:
		text += '\n'.join(messages)
	QtGui.QMessageBox.information(menu, 'Submited Crop Jobs', text,
	                              QtGui.QMessageBox.Ok)


def _create_take_action(menu):
	"""Called from ShotMenu"""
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
	               lambda: menu.open_version_folders(versions),
	               qicons2.filetype_folder_open,
	               enabled=len(versions))
	menu.addSeparator()


	qth.makeAction(menu, 'QTake', open_qtake, qicons.film.camera_negative)

	dragonMenu = QtGui.QMenu(menu)
	if dragonMenu:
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


	shootMenu = QtGui.QMenu(menu)
	if shootMenu:
		shootMenu.setTitle('Shoot')
		menu.addMenu(shootMenu)

		qth.makeAction(shootMenu, "Rotate",
		               lambda *x: menu.signal_command.emit('ROTATE:180', {}),
		               icon = qicons.actions.undo_grey_16)
		shootMenu.addSeparator()

		qth.makeAction(shootMenu, 'Approve Shoot',
		               lambda *x: emit_command('approve_shoot_command'),
		               qicons.shotgun.apr)

		qth.makeAction(shootMenu, 'Finish Shoot',
		                     lambda *x: emit_command('finish_shoot_command'),
		                     qicons.qshot.sg_task)
	menu.addSeparator()

	solan_search_for_comp_versions(menu)
	menu.addSeparator()

def solan_search_for_comp_versions(menu):
	import qshot.entities.task.page.task_menu as task_menu
	if qshot.EXECUTABLE == 'nuke':
		menu.addSeparator()
		nukeMenu = menu
	else:
		nukeMenu = QtGui.QMenu(menu)
		if nukeMenu:
			nukeMenu.setTitle('Comp')
			nukeMenu.setIcon(qicons2.logos.nuke8.QIcon)
			menu.addMenu(nukeMenu)

	task_menu.sm_comp_actions('Shot', nukeMenu, menu.first.sourcedata)
	makeActionShit(nukeMenu, 'sm_search_for_comp_versions', menu)

	makeActionShit(nukeMenu, 'submit_pushin_crop', menu)

##	qth.makeAction(menu, 'Copy Shit',
##	               lambda *x: copy_shit(menu),
##	               qicons.actions.move_files)# 2.37 pushCrop

def copy_shit(menu):
	import qshot.scratch
	reload(qshot.scratch)
	qshot.scratch.copy_shit(menu)


def showExportMovieWindow(parent, *x):
	import qshot.entities.shot.shot_commands_branch_fail as sc
	sc.exportMovieWindow([x.sourcedata for x in parent.selected], parent)

def batchExportMovies(parent, step):
	import qshot.entities.shot.shot_commands_branch_fail as sc
	sc.batch_export_quicktime([x.sourcedata for x in parent.selected], step)

def batchExportMoviesWindow(parent, selectedOnly=False):
	if isinstance(parent, QtGui.QMenu):
		if selectedOnly:
			shotnames = [x['code'] for x in parent.selectedEntities()]
		else:
			shotnames = [x['code'] for x in parent.entities()]
		projectname = parent.first.sourcedata['projectname']

	import qshot.apps.export_shots_to_mov.export_shots_to_mov_gui as gui
	parent._EXPORT_MOVIES_GUI = gui.Window(parent, projectname, shots=shotnames)
	parent._EXPORT_MOVIES_GUI.show()


##def approve__shoot(menu):
##	from qshot.api._base import resolve
##	take = resolve('Take', menu.first.sourcedata, joinedload=['shots'])
##	shot = take.shots[0]
##	task = [t for t in shot.tasks if t.step=='shoot']
##
##take =
##	reply = QtGui.QMessageBox.question(menu, 'Finish Shoot',
##            ('Do you want to finish shooting %s?\n'
##             'This will set the Shoot task to final on the shot, \n'
##             'and set all takes (exept omitted ones) to Final.') % menu.first.sourcedata['code'],
##            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##            QtGui.QMessageBox.No)
##	if reply == QtGui.QMessageBox.Yes:
##		#menu.signal_command.emit('finish__shoot', menu.first.sourcedata)
##		import qshot.programs.dragon.commands as dragon_commands
##		finish = dragon_commands.finish__shoot(menu.first.sourcedata)
##		if finish:
##			menu.signal_command.emit('shoot_finished', menu.first.sourcedata)

##def finish__shoot(menu):
##	import qshot.programs.dragon.commands as take_commands
##	return take_commands.FinishShoot(shot=menu.first.sourcedata, widget=menu)
##	from qshot.api._base import resolve
##	from qshot.configg.step_status_config import STATUS_CODES_NAMES
##	status_codes = dict((st[0],st[1]) for st in STATUS_CODES_NAMES)
##	shot = resolve('Shot', menu.first.sourcedata, joinedload=['takes'])
##	other_statuses = []
##	for t in shot.takes:
##		if not t.retired\
##		   and t.status not in ('apr','rej','omt','Shoot Done','processing',
##		                        'converted', 'denoised', 'cleanup', 'fin',):
##			other_statuses.append((t.code, status_codes.get(t.status, t.status)))
##	if other_statuses:
##		if len(other_statuses)==1:
##			message = '<b>{0}</b> has status <i>{1}</i><br>'.format(*other_statuses[0])
##		else:
##			message = ''
##			for code, status in other_statuses:
##				message += '<b>{0}</b> has status <i>{1}</i><br>'.format(code, status)
##		message += ('<br>The shoot can\'t be finished unless all takes <br>'
##		            'have status <i>Shoot Done, Rejected</i> or <i>Omit</i>')
##		QtGui.QMessageBox.information(menu, 'Error', message,
##		                              QtGui.QMessageBox.Ok)
##		return
##
##	reply = QtGui.QMessageBox.question(menu, 'Finish Shoot',
##            ('Are you sure you want to shoot task on to finished %s?\n'
##             'This will set the Shoot task to final on the shot, \n'
##             'and set all takes (exept omitted ones) to Final.') % menu.first.sourcedata['code'],
##            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##            QtGui.QMessageBox.No)
##	if reply == QtGui.QMessageBox.Yes:
##		#menu.signal_command.emit('finish__shoot', menu.first.sourcedata)
##		import qshot.programs.dragon.commands as dragon_commands
##		finish = dragon_commands.finish__shoot(menu.first.sourcedata)
##		if finish:
##			menu.signal_command.emit('shoot_finished', menu.first.sourcedata)


def open_version_folders(parent, versions): # 58ej31 - this function exists in two places
	if len(versions)>10 and parent:
		parent.signal_show_message.emit('warn', 'Too many folders selected',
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
		QtGui.QMessageBox.warning(parent, 'Not found',
		                          'Could not find\n' + '\n'.join(missing),
		                          QtGui.QMessageBox.Ok)

def _action_open_version_folders(parent, versions, label='Open Version Folder'):
	exist = False
	for v in versions:
		if Path(v['path_root'], v['path_base']).parent.exists():
			exist = True
			break
	qth.makeAction(parent, 'Open Version Folder',
	               lambda: open_version_folders(parent, versions),
	               qicons.filetype_folder_open,
	               enabled=exist)

def scan_versions(parent):
	import qshot.gui.misc
	qshot.gui.misc.scan_versions(parent.selected)
	parent.signal_show_message.emit('info', 'Searching',
	                                ('Searching for renders. \n'
	                                 'Refresh the shotlist when the command window closes'))


def after_shoot_finished(parent):
	#def do_it():
	page = parent.currentPage()
	slected = page.get_selected_entities()
	# todo: check that qtake's shot/take is actually showing
	page.GRID.LOADER.reload('after_shoot_finished',
	                        busyCursor=False,
	                        include_ids = [slected[0]['id']],
	                        emit_selection_changed=True)
	take_subtab_grid = page.sub_tabs.tabs['Take'].content.GRID
##	# need to clear saved filters on Take tab in order to force reload to happen
##	take_subtab_grid._current_filters = None
	take_subtab_grid.reload()


def errorMessage(parent, error):
	if isinstance(error, Exception):
		error = repr(error)
	if isinstance(error, (list,tuple)):
		error = '\n'.join(error)
	QtGui.QMessageBox.critical(parent, 'Error', error)

def validateSelection(daddy, daddyWidget=None):
	daddyWidget = daddyWidget or daddy
	slected = daddy.selectedEntities()
	if not slected:
		errorMessage(daddyWidget, "Nothing selected")
		return False
	return True


def move_to_sequence(daddy, daddyWidget=None):
	#from qshot.sql.model import Shot, Sequence
	import qshot.entities.shot.shot_commands as shot_commands
	reload(shot_commands)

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
	import qshot.entities.shot.shot_commands as shot_commands
	reload(shot_commands)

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
	import qshot.entities.shot.shot_commands as shot_commands
	reload(shot_commands)

	daddyWidget = daddyWidget or daddy

	view = daddy.parent()
	#if view.CONTROLLER.grouping():
	#	errorMessage(daddyWidget, "Please turn off grouping in the shot list first")
	#	return
	#try:
	try:
		entities = [x._sourceData_ for x in view.getItems()]
		print '\n'.join([e['code'] for e in entities])
	except KeyError:
		# hack bang: lots of things can probably cause this
		errorMessage(daddyWidget, "Please turn off grouping in the shot list first")

	print '-'*80
	#entities = daddy.entities()
	#print '\n'.join([e['code'] for e in entities])
	#return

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



def copyPasteAssets(widget, controller, what):
	import qshot.gui.titsEditor as tits
	mainWindow = widget.topLevelWidget()
	page =  mainWindow.current_page()
	slected = controller.selectedData()
	projectname = page.projectname
	#window = self.parent().topLevelWidget()
	pasteBuffer = mainWindow.pasteBuffer
	if pasteBuffer is None:
		print 'ERROR: MainWindow.pasteBuffer is None'
		pasteBuffer = mainWindow.pasteBuffer = {}

	pasteBuffer.setdefault(projectname, {})
	pasteBuffer[projectname].setdefault('Shot', {})
	pasteBuffer = pasteBuffer[projectname]['Shot']

	if what == 'copy_assets':
		assets = []
		if 'assets' not in slected[0]:
			QtGui.QMessageBox.information(self, 'Error',
		                                  'No assets have been assigned to selected shot',
		                                  QtGui.QMessageBox.Ok)
			return
		for x in slected[0]['assets']:
			assets.append({'code': x['code'], 'type': x['type'], 'id': x['id']})
		pasteBuffer['assets'] = assets
		print mainWindow.pasteBuffer

	elif what.startswith('paste'):
		if what=='paste_assets':
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets'))
		else:
			typ = what.split('_')[1]
			paste_assets = dict((x['id'],x)
		                        for x in pasteBuffer.get('assets')
		                        if x['type'].lower().startswith(typ))

		if not paste_assets:
			QtGui.QMessageBox.warning(widget, 'Error', 'Nothing to paste',
		                              QtGui.QMessageBox.Ok)
			return

		for slectedShot in slected:
			assets_on_shot = [x for x in slectedShot.get('assets', [])
		                      if x['id'] not in paste_assets]
			assets_on_shot.extend(paste_assets.values())

			tits.save(mainWindow.current_page(),
		              project_id = slectedShot['project_id'],
		              shot_id = slectedShot['id'],
		              assets = assets_on_shot,
		              auto_create = False,
		              commit = False,
		              refreshGui = False)

		from qshot.sql.model import Asset
		Asset.commit()
		widget.reloadPanels()

	elif what=='clear_assets':
		tits.clear(widget, [x['id'] for x in slected], refreshGui=True)

ACTION_JACKSONS = {
    'submit_pushin_crop': {
        'label':    'Submit Pushin/Crop Jobs',
        'callback': submit_pushcrop,
        'icon':     qicons.actions.crop_darkbg},
    'sm_search_for_comp_versions': {
        'label':    'Search for Comp Versions',
        'callback': scan_versions,
        'icon':     qicons.actions.search},
}