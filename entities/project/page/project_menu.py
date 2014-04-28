from qshot.qt import QtCore
import qshot.qt.icons as qicons
import qshot.gui.menus


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	signal_go_to_project = QtCore.Signal(object, bool)

	def setup_menu(self):
		super(ViewContextMenu, self).setup_menu()

		self.makeAction('Jump to Project OH FUCK YEAH',
				        lambda x, kuk=self.first: self.signal_go_to_project.emit(kuk, True),
				        qicons.arrow.thin_right_12,
				        enabled=self.single)



def _on_show_contextmenu(page, menu):
	print "page.widget.signal_go_to_project.emit(lambda x, y: GOGOGO(page, x['sourcedata']))"
	# called from entities.project.page.project_page.Page._on_show_contextmenu
	#menu.signal_go_to_project.connect(lambda x, y: GOGOGO(page, x['sourcedata'], y))
	#page.widget.signal_go_to_project.emit(lambda x, y: GOGOGO(page, x['sourcedata']))

def GOGOGO(page, x, set_page):
	page.widget.signal_go_to_project.emit(x, set_page)