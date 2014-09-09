import time
import qshot.config as CONFIG

def show_qtake_ONE_AND_ONLY(parent, shot_record=None, load_take=None, **swallow):
	tm = time.time()
	import qshot.programs.dragon.commands as dragon_commands

	if shot_record:
		args = dragon_commands.extract_args_from_shot(shot_record)
		print 'resolved shot', round(time.time()-tm, 3)
	else:
		args = {}

	tm = time.time()
	import qshot.programs.dragon.create_take_gui as cr
	gui = cr.CreateTakeGui(parent, load_take=load_take, **args)

##	gui.take_created.connect(lambda t: on_take_edited(daddy, t))
##	gui.take_saved.connect(  lambda t: on_take_edited(daddy, t))

	gui.show()
	print 'built gui', round(time.time()-tm, 3)
	return gui


def show_create_gui__receive_shot_arg(parent, daddy, shot_record, load_take=None):
	import qshot.programs.dragon.create_take_gui as cr
	if CONFIG.reload_dragon:
		reload(cr)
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

	tm = time.time()
	gui = cr.CreateTakeGui(parent, load_take=load_take, **args)

	gui.take_created.connect(lambda t: on_take_edited(daddy, t))
	gui.take_saved.connect(  lambda t: on_take_edited(daddy, t))

	gui.show()
	print 'built gui', round(time.time()-tm, 3)
	return gui

def quick_create(shot, text, error_callback=None):
	import qshot.programs.dragon.create_take as cr
	reload(cr)
	cr.quick_create(shot, text=text)

def show_edit_gui(page, noisy=True):
	import qshot.programs.dragon.create_take_gui as cr
	import qshot.api.shot as api_shot
	if CONFIG.reload_dragon:
		reload(cr)
		reload(api_shot)

	# get selected take to edit - or just the take if it's only one
	slected = page.get_selected_entities(quiet=True)
	if slected:
		take = slected[0]
	else:
		# if nothing selected but only ONE take visible, use that
		if len(page.ENTITY_LIST2)==1:
			take = page.ENTITY_LIST2[0]
		else:
			if not noisy:
				return False
			from qshot.qt import QtGui
			QtGui.QMessageBox.critical(page.widget, 'Error',
			                           'Nothing selected', QtGui.QMessageBox.Ok)
			return
	# fetch the shot from database
	shot = api_shot.find(projectname = take['projectname'],
	                     code = take['shotname'],
	                     api2 = True,
	                     return_new=True)
	shot = shot['data'][0]

	# launch the gui
	gui = cr.CreateTakeGui(projectname = shot['projectname'],
	                       seqname     = shot['seqname'],
	                       shotname    = shot['code'],
	                       shot_id     = shot['id'],
	                       shot_length = shot['cut_duration'],
	                       shot_seconds= shot['seconds'],
                           load_take = take)
	gui.take_saved.connect(lambda r: on_take_edited(page, r))
	gui.show()
	return gui



##def resolve_args_when_called_from_takepage_hack(page, noisy=True):
##	import qshot.programs.dragon.create_take_gui as cr
##	import qshot.api.shot as api_shot
##	if CONFIG.reload_dragon:
##		reload(cr)
##		reload(api_shot)
##
##	# get selected take to edit - or just the take if it's only one
##	slected = page.get_selected_entities(quiet=True)
##	if slected:
##		take = slected[0]
##	else:
##		# if nothing selected but only ONE take visible, use that
##		if len(page.ENTITY_LIST2)==1:
##			take = page.ENTITY_LIST2[0]
##		else:
##			if not noisy:
##				return False
##			from qshot.qt import QtGui
##			QtGui.QMessageBox.critical(page.widget, 'Error',
##			                           'Nothing selected', QtGui.QMessageBox.Ok)
##			return None,None
##	# fetch the shot from database
##	shot = api_shot.find(projectname = take['projectname'],
##	                     code = take['shotname'],
##	                     api2 = True,
##	                     return_new=True)
##	return shot, take

##	shot = shot['data'][0]
##
##	# launch the gui
##	gui = cr.CreateTakeGui(projectname = shot['projectname'],
##	                       seqname     = shot['seqname'],
##	                       shotname    = shot['code'],
##	                       shot_id     = shot['id'],
##	                       shot_length = shot['cut_duration'],
##	                       shot_seconds= shot['seconds'],
##                           load_take = take)
##	gui.take_saved.connect(lambda r: on_take_edited(page, r))
##	gui.show()
##	return gui


def show_qtake__called_from_takepage(page, noisy=True):
##	from qshot.qt import QtGui
##	import qshot.programs.dragon.create_take_gui as cr
##	import qshot.api.shot as api_shot
##	if CONFIG.debug['reload_dragon_gui']:
##		reload(cr)

	# get selected take to edit - or just the take if it's only one
	slected = page.get_selected_entities(quiet=True)
	shot, take = None, None
	if slected:
		take = slected[0]
	else:
		if hasattr(page, 'HACKSHIT_EntityTabWidget_Page'):
			# if this is subtab of shot page, load Create mode for selected shot
			shots = page.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
			if not shots:
				QtGui.QMessageBox.critical(page.widget, 'Error',
				                           'No shot selected', QtGui.QMessageBox.Ok)
				# todo: should we just open empty Qtake?
				return
			shot = shots[0]
		else:
			# if nothing selected but only ONE take visible, use that
			if len(page.ENTITY_LIST2)==1:
				take = page.ENTITY_LIST2[0]
			else:
				if not noisy:
					return False
				QtGui.QMessageBox.critical(page.widget, 'Error',
					                       'Nothing selected', QtGui.QMessageBox.Ok)
				return
	# fetch the shot from database
	if not shot:
		import qshot.api.shot as api_shot
		shot = api_shot.find(projectname = take['projectname'],
		                     code = take['shotname'],
		                     api2 = True,
		                     return_new=True)
		shot = shot['data'][0]
	if getattr(page, 'HACKSHIT_EntityTab'):
		page.HACKSHIT_EntityTabWidget_Page.widget.signal_command\
		    .emit('show_qtake',
		          {'shot_record': shot, 'load_take': take,
		           'called_from': 'take_page', 'hello': '23349'})
	else:
		page.widget.signal_command.emit('show_qtake',
			            {'shot_record': shot, 'load_take': take,
			             'called_from': 'take_page', 'hello': '30eje0'})

##	# launch the gui
##	#gui = cr.CreateTakeGui(shot_record=shot, load_take = take)
##	gui = show_create_gui__receive_shot_arg(None, page,
##	                                        shot_record=shot,
##	                                        load_take = take)
##	#gui.take_saved.connect(lambda r: on_take_edited(page, r))
##	#gui.show()
##	return gui


def on_take_edited(page, takes):
	import qshot.gui.scratch as scr
	reload(scr)
	print 'reload #9302', scr
	scr.on_take_edited(page, takes)