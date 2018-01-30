import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.gui.menus
import qshot.entities.asset.asset_actions as assact


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	#__logname = 'qgui.menus.ViewContextMenu'
	#__debug = qshot.loggers.register_logger(__logname).debug
	#__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		self.__debug('')
		qth.makeAction(self, 'Open Asset Folder', self._openDirCommand,
		               icon = qicons.actions.nounproject_folder_open)

	def _openDirCommand(self): # @open_dir_2018
		# When emitting `signal_command`, it will be picked up by
		# Page._command_delegator and passed on to App.
		# ...but we bypass that and call App directly - for now, anyway
		# No... we ought to pass along page, which gets a bit tricky pretty fast with subtabs and all
		self.signal_command.emit('open_dir_2018', {})
		#self.APP.open_dir(entities = self.selectedEntities(),
		#                  page = )

def __checkPaths():
	import qshot.sql._maintenance.maintenance_2_6_x as maint
	ents = self.selectedEntities()
	maint.check_assetpaths(ents[0]['projectname'],
                           [x['id'] for x in ents])
	self.signal__reload_data.emit()


def __assetmenu_file_operations_TRASH(self):
	if self.first.columnConfig.code == 'path_root':
		def changePaths(parent):
			if not getattr(parent,'_changePathsAction', None):
				from qshot.gui.widgets.filepath_widgets import ChangePathsAction
				parent.changePathsAction = ChangePathsAction(parent.APP, 'Asset', 'path_root',
				                                             getEntitiesFunction=parent.selectedEntities)
			parent.changePathsAction.showGui(self)

		qth.makeAction(self,
		               'Search/Replace Paths',
		               lambda *x: changePaths(self),
		               icon = qicons.filetypes.folder)

	qth.makeAction(self, 'Check paths', checkPaths)

	def __changePaths(parent):
		if not getattr(parent,'_changePathsAction', None):
			from qshot.gui.widgets.filepath_widgets import ChangePathsAction
			parent.changePathsAction = ChangePathsAction(parent.APP, 'Asset', 'path_root',
				                                         getEntitiesFunction=parent.selectedEntities)
		parent.changePathsAction.showGui(self)

##class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
##
##
####	def doMAyarefDoodDah(self, *x):
####		from qshot.programs.maya import MayaConnection
####		maya = MayaConnection()
####
####		data = [s.sourcedata for s in self.selected]
####		if len(data)>20:
####			# todo: menu error signal
####			raise Exception('Too many items selected')
####		refs = [d['path_ref'] for d in data if d['path_ref']]
######		for d in data:
######			if d['path_ref']:
######				prinxt d['path_ref']
####		maya.send('reference', path=refs)
##
##	def doOpenaba(self, *x):
##		data = [s.sourcedata for s in self.selected]
##		if len(data)>20:
##			# todo: menu error signal
##			raise Exception('Too many items selected')
##		for d in data:
##			if d['path_root']:
##				os.startfile(d['path_root'])
##
##
##	def add_items(self):
##		data = self.first.sourcedata
##		data = [s.sourcedata for s in self.selected]
##
##		#if data.get('entity_type')=='Asset' and data['path_root']:
##		self.makeAction('Open Root Folder',
##		                self.doOpenaba,
##	                    qicons.filetype_folder_open,
##		                enabled = any([d['path_root'] not in ('',None) for d in data]))
##
####		self.makeAction('Create Maya Reference',
####		                self.doMAyarefDoodDah,
####	                    qicons.filetypes.mb.getQIcon(),
####	                    enabled = any([d['path_ref'] not in ('',None) for d in data]))
##
##
##		self.addSeparator()
##
##
