from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.gui.actions as actions
import qshot.gui.widgets as widgets

class ToolBar(tb3.ToolBar, playback.PlaybackButtons):
	play_selected = QtCore.pyqtSignal()
	def add_items(self):
		super(ToolBar, self).add_items()
		self.add_play_selected_button(self, self.mainLayout)
		self.add_playback_menu()
		self.addWidget(QtGui.QLabel('  '))

##		if self.project['code'] in ('knutsen','rulletrappen'):
##			b = self.status_gui_button = widgets.FlatHoverButt(self, 'Status Summary',
##		                                                   tip='Show task status summary',
##		                                                   icon=qicons2.view.bar_chart_grey.getQIcon(),
##		                                                   width = 125)
##
##			self.statusMenu = QtGui.QMenu(self)
##			ac = actions._show_task_status_action(
##				               self, 'action', 'Asset', 'knutsen', 'Knutsen Assets')
##			self.statusMenu.addAction(ac)
##			ac = actions._show_task_status_action(
##				               self, 'action', 'Shot', 'knutsen', 'Knutsen Shots')
##			self.statusMenu.addAction(ac)
##			b.setMenu(self.statusMenu)
##
##			self.addWidget(self.status_gui_button)