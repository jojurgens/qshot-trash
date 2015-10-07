import time
import qshot.config as CONFIG
"""Called by Main _command_delegator, through Take page toolbar > show_qtake__called_from_takepage()"""
def show_gui(parent, **args):
	tm = time.time()
	import qshot.programs.dragon.create_take_gui as cr

	if CONFIG.reload_dragon:
		reload(cr)

	gui = cr.CreateTakeGui(parent, **args)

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


def show_qtake_ONE_AND_ONLY(parent, shot_record=None, load_take=None, **swallow):
	tm = time.time()
	import qshot.programs.dragon.commands as dragon_commands

	if shot_record:
		args = dragon_commands.extract_args_from_shot(shot_record)
		print 'resolved shot', round(time.time()-tm, 3)
	else:
		args = {}
	args['load_take'] = load_take

	return show_gui(parent, **args)



def show_create_gui__receive_shot_arg(parent, daddy, shot_record, load_take=None):
	import qshot.programs.dragon.create_take_gui as cr
	"""
	Note: When called from Shot page, the CreateTake gui is child of the take
	subtab page, so that it's the same when CreateTake is launched from Details tab
	or from the Take subtab.
	If this is called from main take page, that is the parent."""
	tm = time.time()
	import qshot.programs.dragon.commands as dragon_commands
	if shot_record:
		args = dragon_commands.extract_args_from_shot(shot_record)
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
	reload(cr)
	cr.quick_create(shot, text=text)


def show_edit_gui(page, noisy=True):
	import qshot.programs.dragon.create_take_gui as cr
	import qshot.api.shot as api_shot

	# get selected take to edit - or just the take if it's only one
	slected = page.get_selected_entities(quiet=True)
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
	slected = page.get_selected_entities(quiet=True)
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
			shots = page.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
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


def submit_denoise(takes, widget=None, callback=None):
	import qshot.apps.sm_raw_to_exr.denoise as denoise
	import qshot.programs.dragon.scan_scene as scan
	from qshot.config_tasks import STATUSES
	result = []
	errors = []

	for take in takes:
		if take['status'] in ('ip','rdy','hld'):
			try:
				status = STATUSES.get(take['status']).name
			except:
				status = 'something wrong'
			errors.append('Skipped %s - The take status is %s.' % (take['code'], status))
			continue
		elif take.get('Shoot Status') not in ('fin','apr','omt'): # Shot>Shoot Status failed on q204.0_s002.0_anim1_t1
			# BUG f392 q204.0_s002.0 4260
			# errors.append('Skipped %s - The shoot does not appear to be finished.' % take['code'])
			print('Skipped %s - The shoot does not appear to be finished.' % take['code'])
			continue
		elif not take['moved']:
			errors.append('Skipped %s - The footage has not been copied to the server.' % take['code'])
			continue

		take_db = scan.scan_takedir(take)
		jobs = denoise.submit(take)
		result.extend(map(str, jobs))

	# callback
	if not result:
		result_text = 'No jobs submitted'
	else:
		result_text = ('Submitted %i Qube job%s: %s'\
	               % (len(result), ['s',''][len(result)==1], ', '.join(result)))
	if errors:
		result_text += '\n\n' + '\n'.join(errors)

	if widget:
		import qshot.qt.all as q
		mbox = q.QMessageBox.warning if errors else q.QMessageBox.information
		mbox(widget, 'Submit Denoise', result_text, q.QMessageBox.Ok)

	return {'errors': result, 'result_text':result_text, 'errors':errors}


def move_to_server(takes, widget=None):
	import qshot.programs.dragon.move_takes_qube as move
	shotnames = set([e['code'][:13] for e in takes])
	count = len(shotnames)
	for shotname in shotnames:
		move.submit_move_job(shotname)
	if widget:
		import qshot.qt.all as qt
		message = 'Submitted %i move job%s' % (count, ['','s'][count>1])
		if 'qshot-dev' in __file__:
			message += '\n\n'+move.__file__.replace('.pyc','.py')
		qt.QMessageBox.information(widget, 'Move Takes',
		                           message, qt.QMessageBox.Ok)
# def move_to_server(takes, widget=None):
def compare_local_server(take):
	import qshot.programs.dragon.move_takes as move_takes
	move_takes.beyond_compare(take['projectname'],'',
                              take['shotname'],
                              take['machine'])

def scan_scene(takes, widget=None):
	import qshot.programs.dragon.scan_scene as scan
	for t in entities:
		scan.scan_takedir(t,
	                      refresh_thumbnail=False)
		if widget:
			widget.signal__reload_data.emit()
	else:
		path.startfile()
		
		

def open_shot_folder(parent, takes):
	from qshot import Path
	from qshot.qt import QtGui
	import qshot.programs.dragon.paths as dragpaths

	paths = dragpaths.get_paths(**takes[0])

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