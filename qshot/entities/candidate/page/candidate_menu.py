import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.gui.menus
import qshot.loggers

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_items(self):
		self.addSeparator()
		icon = (qicons.Icon(__file__).parent / 'eye.png').QIcon
		qth.makeAction(self, 'Hide', self.hide, icon)

	def hide(self):
		entities = [('Candidate',x['id']) for x in self.selectedEntities()]
		self.signal_command.emit('save_multiple_sep2014',
		                         {'after_save_NEW_callback': None,
		                          'entities': entities,
		                          'reloadGrid': True,
		                          'key': 'hidden',
		                          'value': True})