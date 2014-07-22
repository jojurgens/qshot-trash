
def show_create_gui(page):
	def after_save(records):
		ids = [r.id for r in records]
		page.GRID.reload(filters=-666, force_load=ids, select_rows=ids)
	import qshot.programs.dragon.create_take_gui as cr
	reload(cr)

	# use whichever shot is selected
	shot = page.HACKSHIT_EntityTabWidget_Page.get_selected_entities()
	if shot:
		gui = cr.CreateTakeGui(projectname = shot[0]['projectname'],
		                       seqname = shot[0]['seqname'],
		                       shotname = shot[0]['code'])
	else:
		gui = cr.CreateTakeGui()
	gui.take_created.connect(lambda r: take_after_save_slot(page, r))
	gui.show()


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


def take_after_save_slot(page, records):
	if not isinstance(records, (list,tuple)):
		records = [records]
	ids = [r.id for r in records]
	page.GRID.reload(filters=None, force_load=ids, select_rows=ids)