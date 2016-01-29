def projectFilesWindow(entity_type, projectname):
	import qshot.entities.projectfiles.page.projectfiles_window as gui
	reload(gui)
	return gui.loadWindow(entity_type, projectname)