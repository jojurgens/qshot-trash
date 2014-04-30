##'''
##Example of how to override CutList classes. You can do it the old way as
##well, of course, but this may be easer (and it'll do for now). Each class gets the classes they're
##going to instnace from ``self.get_class()``, so changing which class to return
##there provides a simple way of injecting project specific functionality.
##'''
###import treeview.editabletreemodel as treeview
##import cutlist
##import cutlist_gui
##import publish
##import finalcut.fcp_read as fcp_read
##import ui.qcut_ui as qcut_ui
##import projectpaths
##
##class CutList_custom(cutlist.CutList):
##	def _get_class(self, name):
##		if name=='Importer':
##			return Importer_custom
##		if name=='Publish':
##			return Publish_custom
##		if name=='ProjectPaths':
##			return ProjectPaths_custom
##		return super(self.__class__, self)._get_class(name)
##
##class Importer_custom(fcp_read.Importer):
##	def __init__(self, *args, **kwargs):
##		super(self.__class__, self).__init__(*args, **kwargs)
##
##class ProjectPaths_custom(projectpaths.Paths):
##	pass
##
##class Publish_custom(publish.Publish):
##	def _get_class(self, name):
##		if name=='CutListToShotgun':
##			return CutListToShotgun_custom
##		return super(self.__class__, self)._get_class(name)
##
##class CutListToShotgun_custom(publish.CutListToShotgun):
##	def submit(self, requests):
##		print requests
##
##class CutListController_custom(cutlist_gui.CutListController):
##	def testing_schmesting(self):
##		return 1
##
##class CutListGui_custom(CutListController_custom, cutlist_gui.CutListGui): # treeview.TreeViewWindowBase, qcut_ui.Ui_MainWindow,
##
##	def __init__(self, *args, **kwargs):
##		self.testing_schmesting()
##		super(self.__class__, self).__init__(*args, **kwargs)
##
##	def _get_class(self, name):
##		if name=='CutList':
##			return CutList_custom
##		return super(self.__class__, self)._get_class(name)
##
##if __name__=='__main__':
##	CutListGui_custom.launch(projectname='pelle2')