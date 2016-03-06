import sys
from qshot.qt import QtGui, QtCore, Qt
from qshot import Path
import qshot.qt.qthelpers as qth
import qshot.gui.menus
import qshot.icons2 as qicons
MAYA = 'maya' in sys.executable

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		conf = self.first.columnConfig
		data = self.first.sourcedata

		file_exists = Path(data['code']).exists()

		if conf.code=='thumbnail':
			qth.makeAction(self, 'Update Thumbnail',
		                   lambda: self.signal_command.emit('maya_thumbnail', {}),
			               qicons.film.camera_negative,
			               enabled = data['id'] is not None)
			self.addSeparator()

		if not file_exists:
			qth.makeAction(self, 'Create File',
				           lambda: self.signal_command.emit('create_file', {}),
				           qicons.filetypes.ma)
		else:
			if data['id'] is None:
				qth.makeAction(self, 'Register File',
					           lambda: self.signal_command.emit('register_file', {}),
					           tooltip = 'Nigger banana')
			if not MAYA:
				qth.makeAction(self, 'Open',
					           lambda: self.signal_command.emit('maya_launch', {}),
					           qicons.apps.maya)
			else:
				import pymel.all as pc
				file_is_open = data['code']==pc.sceneName()
				qth.makeAction(self, 'Open',
					           lambda: self.signal_command.emit('maya_open', {}),
					           qicons.filetypes.ma)
				qth.makeAction(self, 'Import',
					           lambda: self.signal_command.emit('maya_import', {}),
					           qicons.filetypes.ma)
				qth.makeAction(self, 'Create Reference',
					           lambda: self.signal_command.emit('maya_reference', {}),
					           qicons.filetypes.mb,
				               enabled=not file_is_open)
				self.addSeparator()

			qth.makeAction(self, 'Open Parent Folder',
				           lambda: self.signal_command.emit('open_parent', {}),
				           qicons.filetype_folder_open)
##				qth.makeAction(self, 'ScreenGrab',
##					           lambda: self.signal_command.emit('maya_thumbnail'),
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