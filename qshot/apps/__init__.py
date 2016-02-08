def fileStructureWindow(entity_type, projectname):
	import qshot.entities.filestructure.page.filestructure_window as gui
	reload(gui)
	return gui.loadWindow(entity_type, projectname)