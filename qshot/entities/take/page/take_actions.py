import qshot.config as CONFIG

def show_create_gui(take_page, shot):
	import qshot.programs.dragon.create_take_gui as cr
	if CONFIG.reload_dragon:
		reload(cr)
	# Note: When called from Shot page, the CreateTake gui is child of the take
	# subtab page, so that it's the same when CreateTake is launched from Details tab
	# or from the Take subtab.
	# If this is called from main take page, that is the parent

	if shot:
		anim_task  = [t for t in shot['tasks'] if t['step']=='anim']
		light_task = [t for t in shot['tasks'] if t['step']=='light']
		ARGS = dict(projectname = shot['projectname'],
		            seqname     = shot['seqname'],
		            shotname    = shot['code'],
		            shot_id     = shot['id'],
		            shot_length = shot['cut_duration'],
		            shot_seconds= shot['seconds'],
		            #thumbnail   = shot['thumbnail']
		            )
		if anim_task:
			ARGS['animator'] = anim_task[0]['usernames']
		if light_task:
			ARGS['lighting_camera'] = light_task[0]['usernames']
		gui = cr.CreateTakeGui(take_page.widget, **ARGS)
	else:
		gui = cr.CreateTakeGui(take_page.widget)

	gui.take_created.connect(lambda t: on_take_edited(take_page, t))
	gui.take_saved.connect(  lambda t: on_take_edited(take_page, t))

	gui.show()
	return gui


def show_edit_gui(page):
	import qshot.programs.dragon.create_take_gui as cr
	import qshot.api.shot as api_shot
	if CONFIG.reload_dragon:
		reload(cr)
		reload(api_shot)

	# get selected take to edit - or just the take if it's only one
	slected = page.get_selected_entities()
	if slected:
		take = slected[0]
	else:
		# if nothing selected but only ONE take visible, use that
		if len(page.ENTITY_LIST2)==1:
			take = page.ENTITY_LIST2[0]
		else:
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


def on_take_edited(page, takes):
	import qshot.gui.scratch as scr
	reload(scr)
	print 'reload #9302', scr
	scr.on_take_edited(page, takes)