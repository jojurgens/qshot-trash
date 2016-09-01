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
		task = self.first.celldata.value
		step = self.first.columnConfig.step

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
	if self.first.columnConfig.code == 'path_root':
		qth.makeAction(self,
		               'Fix Folder Paths',
		               lambda *x: fixPaths(self, self.selectedEntities()),
		               icon = qicons2.filetypes.folder)

	qth.makeAction(self,
	               'Open Asset Folder',
	               lambda *x: assact.openAssetFolders(self),
	               icon = qicons2.filetypes.folder)

	if 'maya' in sys.executable.lower():
		qth.makeAction(self,
			           'Create Reference',
			           lambda *x: assact.taskmenu_asset_commands__doThatShit(self, 'reference'),
			           icon = qicons2.filetypes.mb)

def fixPaths(parent, entities):
	#if not hasattr(parent, 'fixFilePathWidget'):
	from qshot.gui.widgets.filepath_widgets import FixAssetPathDialog as Dialog
	def getSelected():
		return [x.sourcedata for x in parent.parent().getSelected()]

	parent.fixFilePathWidget = Dialog(parent,
	                                  get_entities_function=getSelected)
	parent.fixFilePathWidget.show()
	parent.fixFilePathWidget.signal_result.connect(
	    lambda updates: on_made_path_changes(parent, entities, updates))

def on_made_path_changes(parent, entities, updates):
	app = qshot._get_app_from_parent(parent)
	grid = app.page().GRID
	updates2 = dict((x['id'], x['path_root']) for x in updates)
	grid.inject_column('path_root', updates2)