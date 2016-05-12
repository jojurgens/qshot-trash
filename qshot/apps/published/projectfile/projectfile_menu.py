import sys
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.qt.qthelpers as qth
import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.lib.spyder.icon_manager as ima
from qshot.apps.published.actions import _ACTIONS
MAYA = 'maya' in sys.executable or 'qshot-dev' in __file__

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		conf = self.first.columnConfig
		data = self.first.sourcedata
		entity_arg = {'entities': self.selectedEntities()}
		emit = self.signal_command.emit

		file_exists = Path(data['code']).exists()

		if conf.code=='thumbnail':
			qth.makeAction(self, 'Update Thumbnail',
		                   lambda: emit('integrator_create_thumbnail', entity_arg),
			               qicons.film.camera_negative,
			               enabled = self.single and data['id'] is not None)
			if qshot.USERNAME in ('jo','joju'):
				self._addThumbnailMenu()
			self.addSeparator()

		if not file_exists:
			qth.makeAction(self, 'Create File',
				           lambda: emit('integrator_create_file', entity_arg),
				           qicons.filetypes.ma,
			               enabled = self.single)
		else:
			if data['id'] is None:
				qth.makeAction(self, 'Register File',
					           lambda: emit('register_existing_file', entity_arg),
				               qicons.actions.database_add,
				               enabled = self.single)
			if not MAYA:
				qth.makeAction(self,  callback=lambda: emit('integrator_launch_file', entity_arg),
		                   **_ACTIONS['integrator_launch_file'])

##				qth.makeAction(self, 'Launch',
##					           lambda: emit('integrator_launch_file', entity_arg),
##					           qicons.apps.maya,
##				               enabled = self.single)
			else:
				import pymel.all as pc
				file_is_open = data['code']==pc.sceneName()
				qth.makeAction(self,  
				    callback = lambda: emit('integrator_open_file', entity_arg),
				    **_ACTIONS['integrator_open_file'])

				qth.makeAction(self, 'Import',
					           lambda: self.signal_command.emit('maya_import', entity_arg),
					           qicons.filetypes.ma,
				               enabled = self.single)
				qth.makeAction(self, 'Create Reference',
					           lambda: self.signal_command.emit('maya_reference', entity_arg),
					           qicons.filetypes.mb,
				               enabled=not file_is_open)
				self.addSeparator()

		qth.makeAction(self, 'Open Parent Folder',
	                   lambda: self.signal_command.emit('open_parent', {}),
		               ima.icon('fileopen'),
		               enabled = self.single)
		self.addSeparator()

		qth.makeAction(self, 'Save Snapshot',
	                   lambda: emit('integrator_save_snapshot', entity_arg),
	                   qicons.actions.save_grey,
	                   tooltip = 'Nigger banana',
	                   enabled = self.single and file_exists)
		self.addSeparator()

		qth.makeAction(self, 'Copy Folder Path',
	                   lambda: self.signal_command.emit('copy_path', {'what': 'parent'}),
	                   ima.icon('editpaste'))
		qth.makeAction(self, 'Copy File Path',
	                   lambda: self.signal_command.emit('copy_path', {'what': 'file'}),
	                   ima.icon('editpaste'))
##				qth.makeAction(self, 'ScreenGrab',
##					           lambda: self.signal_command.emit('integrator_create_thumbnail'),
##					           qicons.gui.thumbnail_refresh)


		#conf.code=='thumbnail':
		#	self._addThumbnailMenu()



	def add_items_first(self):
		pass
	def add_items_last(self):
		pass
##		conf = self.first.columnConfig
##		if conf.code!='summary':
##			super(ViewContextMenu, self).add_items_first()

	def _addCopyMenu(self):
		pass

	def _addSelectionMenu(self):
		pass