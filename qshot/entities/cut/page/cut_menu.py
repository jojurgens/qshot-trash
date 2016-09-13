from qshot.entities.shot.page.shot_menu import *


class ViewContextMenu(ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items_first(self):
		self.__debug('')
		#self.setup_rv_actions()
		#self.addSeparator()
		self.copyMenu = qshot.gui.menus.CopyMenu(self, {'page_type': 'Shot'})
		self.addMenu(self.copyMenu)
		self.copyMenu.setTitle('Copy')
		self.copyMenu.setIcon(qicons2.actions.paste.getQIcon())

##	def add_items(self):
##		self.__debug('')
##		self.addSeparator()
##		self.makeAction("Load All Shots in Sequence",
##		                self.load_siblings,
##		                icon = qicons2.arrow.thin_right_12)
##
##		self.setup_path_actions()
##		self.addSeparator()

##	def setup_path_actions(self):
##		self.__debug('')
##		d = self.first['sourcedata']
##		ff = self.make_folder_action3
##		ff(self, 'Open Version Folder', Path(d['footage']).parent)
##		ff(self, 'Open Movie Folder', Path(d['movie']).parent)



