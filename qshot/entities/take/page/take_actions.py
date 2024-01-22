from __future__ import print_function
import os, time, subprocess
import qshot
from qshot import api, Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.apps.sm.takepaths as dragpaths
import qshot.programs.dragon.commands as take_commands
from qshot.qsix import map2


def show_qtake2(parent, entity, caller=''):
	import qshot.sql.model as m
	if entity['entity_type']=='Slate':
		slate = entity
	if entity['entity_type']=='Take':
		slate = api.find_one('Slate', id=entity['slate_id'])
		#shot = slate.shots[0]
	##elif entity['entity_type']=='Shot':
	##	QtGui.QMessageBox.warning
	##	shots = m.Shot.find(m.Shot.id==entity['id'], joinedload=['slates'])
	##	if not shots[0].slates:
	##		raise qshot.exc.NothingFoundError('Shot %s has no slates' % shots[0].code)
	##	slate = shots[0].slates[0]
	##else:
	##	take = m.Take.find_one(m.Take.id==entity['id'], joinedload=['slates'])
	##	slate = take.slates[0]
	tm = time.time()
	import qshot.apps.sm.qtake.window as qtake
	gui = qtake.QTakeWindow(parent, slate)

	# Needs to be re-implemented:
##	# C:\qvisten_pipeline\qshot-dev\qshot\sm\gui\extend\page.py
##	gui.take_created.connect(
##	    lambda: parent._command_delegator('after_take_edited',{}))
##	gui.take_saved.connect(
##	    lambda: parent._command_delegator('after_take_edited',{}))
##	gui.shoot_approved.connect(
##	    lambda: parent._command_delegator('after_shoot_approved',{}))
##	gui.shoot_finished.connect(
##	    lambda: parent._command_delegator('after_shoot_finished',{}))

	gui.show()
##	pr int 'built gui', round(time.time()-tm, 3)
	return gui

##	tm = time.time()
##	gui = cr.CreateTakeGui(parent, load_take=load_take, **args)
##
##	gui.take_created.connect(lambda t: on_take_edited(daddy, t, 'created'))
##	gui.take_saved.connect(  lambda t: on_take_edited(daddy, t, 'saved'))
##	gui.take_apr_fin.connect(lambda t: on_take_edited(daddy, t, 'apr_fin'))
##
##	gui.show()
##	pr int 'built gui', round(time.time()-tm, 3)
##	return gui

def kill_dragonframe(widget=None):
	if not widget is None:
		reply = QtGui.QMessageBox.question(widget,
										   'DragonSlayer', u'Are you sure you want to kill DragonFrame?',
									QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
									QtGui.QMessageBox.No)
		if reply==QtGui.QMessageBox.No:
			return
	os.system("taskkill /im dragonframe.exe /f")
	time.sleep(0.1)

	try:
		# Delete the logfile, in order to avoid messages about Dragon quitting unexpectedly
		Path(r'%USERPROFILE%\AppData\Local\Temp\DZED\Dragonframe\Dragonframe.txt').expandvars().remove()
	except Exception as err:
		print(repr(err))

def dragon_launch(widget, path, kill_dragon=None):
	path = Path(path)
	if not path.exists():
		QtGui.QMessageBox.warning(widget, 'Error', 'Cannot find %s' % path,
								  QtGui.QMessageBox.Ok)
	else:
		dragon_running = 'Dragonframe.exe' in subprocess.check_output('TASKLIST')
		if dragon_running:
			if kill_dragon:
				kill_dragonframe()
			else:
				reply = QtGui.QMessageBox.question(widget, 'DragonFrame already running',
									("Cannot launch a take in DragonFrame as long as it is already running."
									 "\nYou can choose to Dragon now. Wanna do that?"),
									QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
									QtGui.QMessageBox.Yes)
				if reply==QtGui.QMessageBox.Yes:
					kill_dragonframe()
				else:
					return
		cmd = r'"C:\Program Files\DZED\Dragonframe 4\Dragonframe.exe" "%s"' % path
		subprocess.Popen(cmd)


def submit_denoise(takes, five_k=False, force=False, template=''):
	import qshot.apps.sm.denoise as denoise
	import qshot.apps.sm.footage.scan_scene as scan
	from qshot.config.tasks import STATUSES
	result = []
	errors = []
	if force:
		for take in takes:
			take_db = scan.scan_takedir(take)
			jobs = denoise.submit(take, five_k=five_k, template=template)
			result.extend(map2(str, jobs))
	else:
		for take in takes:
			if take['status'] in ('ip','rdy','hld'):
				try:
					status = STATUSES.get(take['status']).name
				except:
					status = 'something wrong'
				errors.append('Skipped %s - The take status is %s.' % (take['code'], status))
				print(errors[-1]) # 3.0 error catching, not tested in 2.6.6
				continue
			if 'Shoot Status' not in take:# 3.0 error catching
				errors.append(("Could not access shoot task status on %s - "
				               "I'll just assume you know what youre doing.") % take['code'])
				print(errors[-1])
				continue

			elif take.get('Shoot Status') not in ('fin','apr','omt'): # Shot>Shoot Status failed on q204.0_s002.0_anim1_t1
				# BUG f392 q204.0_s002.0 4260
				errors.append('Skipped %s - The shoot does not appear to be finished.' % take['code'])
				print(errors[-1])
				continue
			elif not take['moved']:
				errors.append('Skipped %s - The footage has not been copied to the server.' % take['code'])
				print(errors[-1])
				continue

			take_db = scan.scan_takedir(take)
			jobs = denoise.submit(take, five_k=five_k, template=template)
			result.extend(map2(str, jobs))
	if result:
		result = ('Submitted %i Qube job(s) %s'\
		          % (len(result), ', '.join(result)))

	return result, '\n'.join(errors)


def move_to_server_guicommand(parent, projectname, shotnames):
	from qshot.qt import QtGui
	import qshot.apps.sm.footage.move_takes as move

	for shotname in shotnames:
		move.submit_move_job(projectname, shotname)

	QtGui.QMessageBox.information(parent, 'Move Takes',
                                  'Submitted %i move job%s to Qube' \
                                  % (len(shotnames), ['','s'][len(shotnames)>1]),
                                  QtGui.QMessageBox.Ok)

def submit_denoise_guicommand(parent, takes, five_k=False, force=False, template=''):
	from qshot.qt import QtGui
	result, errors = submit_denoise(takes, five_k, force, template)
	text = ''
	if errors:
		text = (errors + '\n\n' + result) if result else errors
		msg = errors + ("\n\nDo you still want to submit the job? Doing so can easily"
		                " cause all sorts of chaos, so think hard before you press that yes button.")
		reply = QtGui.QMessageBox.question(parent,
	                                       'Take not moved', msg,
	                                       QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                                       QtGui.QMessageBox.Yes)
		if reply == QtGui.QMessageBox.Yes:
			submit_denoise_guicommand(parent, takes, five_k=five_k, force=True)
	elif result:
		QtGui.QMessageBox.information(parent, 'Submit Denoise', result,
	                                  QtGui.QMessageBox.Ok)



# 3.0
# def move_to_server(takes, widget=None):
# 3.0
# def compare_local_server(take):
# 3.0
# def scan_scene(takes, widget=None):

def open_shot_folder(parent, takes):
	# Deprecated on Kardemommeby
	# This is only ever used by Take page contextmenu, and uses take specific
	# functionality to get path, so we keep it here instead of moving to
	# qshot.filesys.open_dir
	from qshot import Path
	from qshot.qt import QtGui
	take = qshot.core.support.compatibility.entity_dict(takes[0])
	paths = dragpaths.get_paths(**take)

	path = Path(paths['shot_dir'])
	if not path.exists():
		message = ('Cannot find %s.\n'
		           'Most likely, it has not been created  on the server yet. \n\n'
		           'Note that the shot folder often will not exist on the server '
		           'while takes are still being shot locally.'
                   '\n\nDo you want to create the folder now?') % path

		reply = QtGui.QMessageBox.question(parent, 'Not Found', message,
                                           QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
                                           QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.Yes:
			path.mkdir()
			Path(path, 'comp').mkdir()
			Path(path, 'output_comp').mkdir()
			Path(path, 'take').mkdir()
			Path(path, 'plate').mkdir()
			path.startfile()
	else:
		path.startfile()


def check_conform(parent, takes):
	from qshot.qt import QtGui
	conformed = []
	not_conformed = []

	for take in takes:
		if take['length_real'] != take['length_xsheet']:
			not_conformed.append(take['code'])
		elif take_commands.needs_conform(take):
			not_conformed.append(take['code'])
		else:
			conformed.append(take['code'])

	message = ''
	if not_conformed:
		message = '<b>Not conformed:</b><br>' + '<br>'.join(not_conformed)
	if conformed:
		if message:
			message += '<br><br>'
		message += '<b>Conformed:</b><br>' + '<br>'.join(conformed)

	QtGui.QMessageBox.information(parent, 'Conform Check',
	                              message, QtGui.QMessageBox.Ok)


def rv_compare(widget, what):
	slected = widget.selectedEntities()
	from qshot.sql.model import Take

	if what=='wipe_denoise_cleanup':
		take = Take.find_one(Take.id==slected[0]['id'], joinedload=['versions'])
		denoise = sorted([v for v in take.versions if v.step=='denoise'], key=lambda x: x.newest)
		cleanup = sorted([v for v in take.versions if v.step=='cleanup'], key=lambda x: x.newest)
		errors = ''
		if not denoise and not cleanup:
			errors = 'No denoise and no cleanup found'
		elif not denoise:
			errors = 'No denoise found'
		elif not cleanup:
			errors = 'No cleanup found'
		if errors:
			from qshot.qt import QtGui
			QtGui.QMessageBox.warning(widget, 'Error', errors,
			                          QtGui.QMessageBox.Ok)
			return
		first = denoise[0]._path2022()
		second = cleanup[0]._path2022()

	elif what == 'wipe_selected':
		first_version = slected[0]['version_latest']
		second_version = slected[1]['version_latest']

		first = first_version['path_base']
		second = second_version['path_base']

		if first.endswith('%s'):
			first = first.replace('%s', ('jpg' if '.dgn' in first else 'jpeg'))
		if second.endswith('%s'):
			second = second.replace('%s', ('jpg' if '.dgn' in second else 'jpeg'))

	import subprocess
	command = (r'"C:\qvisten_pipeline\programfiles\rv\bin\rv.exe"  '
               '"%s" "%s" -wipe') % (first, second)
	print(command)
	subprocess.Popen(command)