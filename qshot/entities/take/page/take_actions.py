import time
import qshot
import qshot.config as CONFIG
import qshot.programs.dragon.paths as dragpaths
import qshot.programs.dragon.commands as take_commands

"""Called by Main _command_delegator, through Take page toolbar > show_qtake__called_from_takepage()"""
def show_gui(parent, **args):
	tm = time.time()
	import qshot.sm.qtake.window_old as cr

	if CONFIG.reload_dragon:
		reload(cr) # ok

	gui = cr.CreateTakeGui(parent, **args)

	# Needs to be re-implemented:
	# C:\qvisten_pipeline\qshot-dev\qshot\sm\gui\extend\page.py
	gui.take_created.connect(
	    lambda: parent._command_delegator('after_take_edited',{}))
	gui.take_saved.connect(
	    lambda: parent._command_delegator('after_take_edited',{}))
	gui.shoot_approved.connect(
	    lambda: parent._command_delegator('after_shoot_approved',{}))
	gui.shoot_finished.connect(
	    lambda: parent._command_delegator('after_shoot_finished',{}))

	gui.show()
	print 'built gui', round(time.time()-tm, 3)
	return gui


def show_qtake2(parent, entity, caller=''):
	import qshot.sql.model as m
	if entity['entity_type']=='Slate':
		slate = m.Slate.find_one(m.Slate.id==entity['id'], joinedload=['shots'])
		shot = slate.shots[0]
	elif entity['entity_type']=='Shot':
		shots = m.Shot.find(m.Shot.id==entity['id'], joinedload=['slates'])
		if not shots[0].slates:
			raise qshot.exc.NothingFoundError('Shot %s has no slates' % shots[0].code)
		slate = shots[0].slates[0]
	else:
		take = m.Take.find_one(m.Take.id==entity['id'], joinedload=['slates'])
		slate = take.slates[0]
	tm = time.time()
	import qshot.sm.qtake.window as qtake

	# ShitCode alert
	takes = [t.DATA.copy() for t in slate.takes]
	shots = [s.DATA.copy() for s in slate.shots] # avoid infinite loop
	for t in takes:
		for k, v in t.items():
			if isinstance(v, (m._b.EntityBase, list)) or k in ('_sa_instance_state', 'DATA'):
				t.pop(k)
	for s in shots:
		for k, v in s.items():
			if isinstance(v, (m._b.EntityBase, list)) or k in ('_sa_instance_state', 'DATA'):
				s.pop(k)
	args = {
		'parent': parent,
		'slate': slate.DATA,
		'takes': takes,
		'shots': shots,
##		'projectname': slate.projectname,
##		'seqname': shot.seqname,
##		'shotname': shot.code,
##		'shot_id': shot.id,
##		'shot_length': shot.cut_duration,
##		#shot_seconds = '666,
##		#animator     = 'Nick Park',
##		#lighting_camera = 'Sven Nykvist',
##		#thumbnail    = None,
##		#load_take = None,
##		#lazy = False}
		}

	gui = qtake.QTakeWindow(**args)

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
##	print 'built gui', round(time.time()-tm, 3)
	return gui

def show_qtake1_ONE_AND_ONLY(parent, entity=None, load_take=None, **swallow):
	tm = time.time()

	if entity:
		args = take_commands.extract_args_from_shot(entity)
		print 'resolved shot', round(time.time()-tm, 3)
	else:
		args = {}
	args['load_take'] = load_take

	return show_gui(parent, **args)



def show_create_gui__receive_shot_arg(parent, daddy, shot_record, load_take=None):
	import qshot.sm.qtake.window_old as cr
	"""
	Note: When called from Shot page, the CreateTake gui is child of the take
	subtab page, so that it's the same when CreateTake is launched from Details tab
	or from the Take subtab.
	If this is called from main take page, that is the parent."""
	tm = time.time()
	if shot_record:
		args = take_commands.extract_args_from_shot(shot_record)
		print 'resolved shot', round(time.time()-tm, 3)
	else:
		args = {}

	show_gui(parent, load_take=load_take,**args)

##	tm = time.time()
##	gui = cr.CreateTakeGui(parent, load_take=load_take, **args)
##
##	gui.take_created.connect(lambda t: on_take_edited(daddy, t, 'created'))
##	gui.take_saved.connect(  lambda t: on_take_edited(daddy, t, 'saved'))
##	gui.take_apr_fin.connect(lambda t: on_take_edited(daddy, t, 'apr_fin'))
##
##	gui.show()
##	print 'built gui', round(time.time()-tm, 3)
##	return gui


def quick_create(shot, text, error_callback=None):
	import qshot.programs.dragon.create_take as cr
	cr.quick_create(shot, text=text)


def show_edit_gui(page, noisy=True):
	import qshot.sm.qtake.window_old as cr
	import qshot.api.shot as api_shot

	# get selected take to edit - or just the take if it's only one
	slected = page._pageSelectedEntities()
	if slected:
		take = slected[0]
	else:
		# if nothing selected but only ONE take visible, use that
		if not page.ENTITY_LIST2:
			load_take = None
		elif len(page.ENTITY_LIST2)==1:
			take = page.ENTITY_LIST2[0]
		else:
			if not noisy:
				return False
			from qshot.qt import QtGui
			QtGui.QMessageBox.critical(page.widget, 'Error',
			                           'No Take Selected', QtGui.QMessageBox.Ok)
			return
	# fetch the shot from database
	shot = api_shot.find(projectname = take['projectname'],
	                     code = take['shotname'],
	                     api2 = True,
	                     return_new=True)
	shot = shot['data'][0]

	# launch the gui
	return show_gui(page,
	                projectname = shot['projectname'],
	                seqname     = shot['seqname'],
	                shotname    = shot['code'],
	                shot_id     = shot['id'],
	                shot_length = shot['cut_duration'],
	                shot_seconds= shot['seconds'],
	                load_take = take)

##	#228b sync grids
##	gui.take_created.connect(lambda t: on_take_edited(page, t, 'created'))
##	gui.take_saved.connect(  lambda t: on_take_edited(page, t, 'saved'))
##	gui.take_apr_fin.connect(lambda t: on_take_edited(page, t, 'apr_fin'))
##	gui.show()
##	return gui

def show_qtake__called_from_takepage(page, noisy=True):
	"""Called by take page toolbar button"""
	from qshot.qt import QtGui

	# get selected take to edit - or just the take if it's only one
	slected = page._pageSelectedEntities()
	shot, take = None, None
	if slected:
		take = slected[0]
	else:
		got_it = False
		if page.page_type == 'Take':
			if page.ENTITY_LIST2:
				take = page.ENTITY_LIST2[0]
				got_it = True
##			else:
##				QtGui.QMessageBox.critical(page.widget, 'Error',
##				                           'Nothing selected', QtGui.QMessageBox.Ok)

		if not got_it and hasattr(page, 'HACKSHIT_EntityTabWidget_Page'):
			# if this is subtab of shot page, load Create mode for selected shot
			shots = page.HACKSHIT_EntityTabWidget_page._pageSelectedEntities()
			if not shots:
				QtGui.QMessageBox.critical(page.widget, 'Error',
				                           'No shot selected', QtGui.QMessageBox.Ok)
				# todo: should we just open empty Qtake?
				return
			shot = shots[0]
		else:
			# if nothing selected kist display the first goddamn take
			if len(page.ENTITY_LIST2)==1:
				take = page.ENTITY_LIST2[0]
			else:
				if not noisy:
					return False
				QtGui.QMessageBox.critical(page.widget, 'Error',
					                       'No take selected', QtGui.QMessageBox.Ok)
				return
	# fetch the shot from database
	if not shot:
		import qshot.api.shot as api_shot
		shot = api_shot.find(projectname = take['projectname'],
		                     code = take['shotname'],
		                     caller='show_qtake__called_from_takepage')
		shot = shot['data'][0]
	if getattr(page, 'HACKSHIT_EntityTab', None):
		page.HACKSHIT_EntityTabWidget_Page.widget.signal_command\
		    .emit('show_qtake',
		          {'shot_record': shot, 'load_take': take,
		           'caller': 'take_page', 'hello': '23349'})
	else:
		page.widget.signal_command.emit('show_qtake',
			            {'shot_record': shot, 'load_take': take,
			             'caller': 'take_page', 'hello': '30eje0'})

##	# launch the gui
##	#gui = cr.CreateTakeGui(shot_record=shot, load_take = take)
##	gui = show_create_gui__receive_shot_arg(None, page,
##	                                        shot_record=shot,
##	                                        load_take = take)
##	#gui.take_saved.connect(lambda r: on_take_edited(page, r))
##	#gui.show()
##	return gui


def submit_denoise(takes, five_k=False, force=False, template=''):
	import qshot.sm.denoise as denoise
	import qshot.programs.dragon.scan_scene as scan
	from qshot.config.tasks import STATUSES
	result = []
	errors = []
	if force:
		for take in takes:
			take_db = scan.scan_takedir(take)
			jobs = denoise.submit(take, five_k=five_k, template=template)
			result.extend(map(str, jobs))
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
			result.extend(map(str, jobs))
	if result:
		result = ('Submitted %i Qube job(s) %s'\
		          % (len(result), ', '.join(result)))

	return result, '\n'.join(errors)


def move_to_server_guicommand(parent, projectname, shotnames):
	from qshot.qt import QtGui
	import qshot.sm.footage.move_takes as move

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
	# This is only ever used by Take page contextmenu, and uses take specific
	# functionality to get path, so we keep it here instead of moving to
	# actions.open_dir
	from qshot import Path
	from qshot.qt import QtGui
	take = qshot.core.compatibility.entity_dict(takes[0])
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
		first = denoise[0].pathXX()
		second = cleanup[0].pathXX()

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
	print command
	subprocess.Popen(command)