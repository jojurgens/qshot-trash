# -*- coding: utf-8-*-
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot._config as CONFIG
from qshot import Path

def open_takefolder(menu):
	# equivalent action in take_menu
	def get_paths():
		data = menu.first.sourcedata
		if data['entity_type'] == 'Shot':
			from qshot.api.find import fancyfind
			takequery = fancyfind('Take',
			                      fancyfilters=[['shots>Shot.id', 'is', [data['id']]],
			                                    ['status', 'is_not', 'planned']])
			#take = fancyfind('Shot', id=menu.first.sourcedata['id'], joinedload=['takes'])
			if not takequery.records:
				QtGui.QMessageBox.warning(menu, 'Error',
				                          'This shot has no takes',
				                          QtGui.QMessageBox.Ok)
				return None

			take = takequery.data[0]
		else:
			take = data

		import qshot.programs.dragon.paths as dragpaths
		reload(dragpaths)
		return dragpaths.get_paths(**take)

	path = get_paths()
	if path is None:
		return

	path = path['scene_dir'].replace('//','/')
	if not path.exists():
		QtGui.QMessageBox.warning(menu, 'Error',
		                              'Cannot find %s'%path,
		                              QtGui.QMessageBox.Ok)
	else:
		path.startfile()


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
		                          'Cannot find %s'%path,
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
	import qshot.apps.sm_nuke.submit_qube as submit_qube
	reload(submit_qube)
	reply = QtGui.QMessageBox.question(menu,
	                                   'Are you sure you want to_',
	                                   'Are you sure you want to submit a crop/pushin job?\nThis is NOT the same as a denoise job!',
	                                   QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
	                                   QtGui.QMessageBox.Yes)
	if reply==QtGui.QMessageBox.No:
		return
	shots = [x.sourcedata for x in menu.selected]
	[s['status'] for s in shots]
	#def callback(level, title, message):
	#	menu.signal_show_message.emit(level, title, message)
	messages, jobs = submit_qube.submit(shots)
	messages, jobs
	text = ''
	if jobs:
		text += 'Submitted %i jobs\n'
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


	qth.makeAction(menu, 'QTake', open_qtake, qicons.film.camera_negative)
	menu.addSeparator()

	qth.makeAction(menu, 'Open Shot Folder',
	               lambda *x: emit_command('open_dir'),
                   qicons.actions.nounproject_folder_open.getQIcon())

	qth.makeAction(menu, 'Open Dragon Project Folder',
	                lambda *x: open_takefolder(menu),
	                qicons.apps.dragon_framefolder_16)

##	qth.makeAction(menu, 'Search for Takes on Disk',
##	                menu.search_for_takes_hacky,
##	                qicons.actions.search)
	menu.addSeparator()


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
	#menu.addSeparator()

	menu.makeAction("Rotate",
                lambda *x: menu.signal_command.emit('ROTATE:180', {}),
                icon = qicons.actions.undo_grey_16)
	menu.addSeparator()

	qth.makeAction(menu, 'Approve Shoot',
	               lambda *x: emit_command('approve_shoot_command'),
	               qicons.shotgun.apr)

	qth.makeAction(menu, 'Finish Shoot',
	               lambda *x: emit_command('finish_shoot_command'),
	               qicons.qshot.sg_task)
	menu.addSeparator()

	solan_search_for_comp_versions(menu)
	menu.addSeparator()

def solan_search_for_comp_versions(menu):
	def scan_versions(menu):
		import qshot.gui.misc
		qshot.gui.misc.scan_versions(menu.selected, 'comp')
		menu.signal_show_message.emit('info', 'Searching',
	                    ('Searching for renders. \n'
	                     'Refresh the shotlist when the command window closes'))

	import qshot.entities.task.page.task_menu as task_menu
	task_menu.sm_comp_actions('Shot', menu, menu.first.sourcedata)
	qth.makeAction(menu, 'Search for Comp Versions',
	                lambda *x: scan_versions(menu),
	                qicons.actions.search)
	qth.makeAction(menu, 'Submit Pushin/Crop Jobs',
	                lambda *x: submit_pushcrop(menu),
	                qicons.actions.crop_darkbg)# 2.37 pushCrop

	qth.makeAction(menu, 'Copy Shit',
	               lambda *x: copy_shit(menu),
	               qicons.actions.move_files)# 2.37 pushCrop

def copy_shit(menu):
	import qshot.scratch
	reload(qshot.scratch)
	qshot.scratch.copy_shit(menu)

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


def open_version_folders(parent, versions):
	if len(versions)>10 and parent:
		self.signal_show_message.emit('warn', 'Too many folders selected',
	                                  'Can\'t open more than 10 folders at a time')
		return

	for version in versions:
		pth = Path(version['path_root'],
	               version['path_base']).parent
		if pth.exists():
			pth.startfile()

def _action_open_version_folders(parent, versions):
	self.makeAction('Open Version Folder',
	                lambda: open_version_folders(versions),
	                qicons.filetype_folder_open,
	                enabled=len(versions))

def scan_versions(parent):
	import qshot.gui.misc
	qshot.gui.misc.scan_versions(self.selected)
	parent.signal_show_message.emit('info', 'Searching',
	                                ('Searching for renders. \n'
	                                 'Refresh the shotlist when the command window closes'))


def after_shoot_finished(parent):
	#def do_it():
	page = parent.current_page()
	slected = page.get_selected_entities()
	# todo: check that qtake's shot/take is actually showing
	page.GRID.reload('after_shoot_finished',
		             busyCursor=False,
		             include_ids = [slected[0]['id']],
		             emit_selection_changed=True)
	take_subtab_grid = page.sub_tabs.tabs['Take'].content.GRID
##	# need to clear saved filters on Take tab in order to force reload to happen
##	take_subtab_grid._current_filters = None
	take_subtab_grid.reload()
