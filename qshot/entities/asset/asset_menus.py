import sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.entities.asset.asset_actions as assact

def taskmenu_asset_commands(self, parent_menu=None):
	"""Shown in top of Task summary menu"""
	# TODO: This menu is defined in several places

	parent_menu = parent_menu or self

	is_maya = 'maya' in sys.executable.lower()
	if self.first.sourcedata['entity_type']=='Task':
		task = self.first.sourcedata
		step = task['step']
	else:
		columnConfig = self.first['kolumnConfig']
		#task = self.first['treeItemx'].itemGet2019(columnConfig.code, 'value')
		item = self.first['treeItemx']
		task = item.rowInfo('value', columnConfig.code)
		step = columnConfig.step

	if assact.DONT_CREATE_IF_NO_TASK and (not task or not task.get('asset_id')):
		def no_task_warning(*x):
			from qshot.qt import QtGui
			QtGui.QMessageBox.critical(self,
			                        'No task' + ['',' f232'][CONFIG.LOCATE],
			                        "Please create the task first",
			                        QtGui.QMessageBox.Ok)
		qth.makeAction(parent_menu, 'Open %s Folder' % step.capitalize(),
		               no_task_warning, icon = qicons2.filetypes.folder)

		qth.makeAction(parent_menu, 'Create Files && Folders',
		               no_task_warning, icon = qicons2.filetypes.folder)
		return

	# todo: should maybe hide this if not proper project
	#if task['projectname'] in ('solan','pe'knutsen':
	#	return

	if step=='proxy':
		step = 'model'
	if step=='sim':
		step = 'rig'

	if step not in ('design', 'texture', 'setdress'):
		qth.makeAction(parent_menu,
                   'Open %s dev file' % step.capitalize(),
                   lambda *x: assact.taskmenu_asset_commands__doThatShit(self, 'open'),
                   icon = [qicons2.apps.maya, qicons2.filetypes.ma][is_maya])

		if is_maya:
			qth.makeAction(parent_menu,
				       'Create Reference',
				       lambda *x: assact.taskmenu_asset_commands__doThatShit(self, 'reference'),
				       icon = qicons2.filetypes.mb)
			qth.makeAction(parent_menu,
				       'Open master in new Maya',
				       lambda *x: assact.taskmenu_asset_commands__doThatShit(self, 'launch'),
				       icon = qicons2.apps.maya)
			self.addSeparator()

	qth.makeAction(parent_menu,
	               'Open %s Folder' % step.capitalize(),
	               lambda *x: assact.taskmenu_asset_commands__doThatShit(self, 'open_folder'),
	               icon = qicons2.filetypes.folder)


	def create_files(slef):
		assact.create_assetfiles(slef.parent(), slef.selected)

	qth.makeAction(parent_menu,
               'Create Files && Folders',
               lambda *x: create_files(self),
               icon = qicons2.filetypes.folder)


def assetmenu_file_operations(self):
##	if self.first.columnConfig.code == 'path_root':
##		def changePaths(parent):
##			if not getattr(parent,'_changePathsAction', None):
##				from qshot.gui.widgets.filepath_widgets import ChangePathsAction
##				parent.changePathsAction = ChangePathsAction(parent.appx, 'Asset', 'path_root',
##				                                             getEntitiesFunction=parent.selectedEntities)
##			parent.changePathsAction.showGui(self)
##
##		qth.makeAction(self,
##		               'Search/Replace Paths',
##		               lambda *x: changePaths(self),
##		               icon = qicons2.filetypes.folder)

	qth.makeAction(self,
	               'Open Asset Folder',
	               lambda *x: assact.openAssetFolders(self),
	               icon = qicons2.filetypes.folder)

	if 'maya' in sys.executable.lower():
		qth.makeAction(self,
			           'Create Reference',
			           lambda *x: assact.taskmenu_asset_commands__doThatShit(self, 'reference'),
			           icon = qicons2.filetypes.mb)

	def checkPaths():
		import qshot.sql._maintenance.maintenance_2_6_x as maint
		ents = self.selectedEntities()
		maint.check_assetpaths(ents[0]['projectname'],
		                       [x['id'] for x in ents])
		self.signal__reload_data.emit()
	qth.makeAction(self, 'Check paths', checkPaths)