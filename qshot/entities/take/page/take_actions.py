
def show_create_gui(page, shot):
##	def after_save(records):
##		ids = [r.id for r in records]
##		page.GRID.reload(filters=-666, force_load=ids, select_rows=ids)
	import qshot.programs.dragon.create_take_gui as cr
	reload(cr)
	page.GRID.CONTROLLER
	# use whichever shot is selected
	#shot = page.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
	if shot:
		gui = cr.CreateTakeGui(shot=shot)
	else:
		gui = cr.CreateTakeGui()
	#gui.take_created.connect(lambda r: take_after_save_slot(page, r))

	gui.take_created.connect(lambda t: on_take_edited(page, t))
	gui.take_saved.connect(  lambda t: on_take_edited(page, t))

	gui.show()
	return gui


def show_edit_gui(page):
	import qshot.programs.dragon.create_take_gui as cr
	reload(cr)

	# get selected take to edit - or just the take if it's only one
	slected = page.get_selected_entities()
	if slected:
		take = slected[0]
	else:
		if len(page.ENTITY_LIST2)==1:
			take = page.ENTITY_LIST2[0]
		else:
			QtGui.QMessageBox.error(page.widget, 'Error',
		                            'Nothing selected', QtGui.QMessageBox.Ok)
			return

	gui = cr.CreateTakeGui(projectname = take['projectname'],
                           shotname = take['shotname'],
                           load_take = take)
	gui.take_saved.connect(lambda r: take_after_save_slot(page, r))
	gui.show()


def on_take_edited(page, takes):
	import qshot.gui.scratch as scr
	reload(scr)
	print 'reload #9302', scr
	scr.on_take_created(page, takes)