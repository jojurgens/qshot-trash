from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.gui.toolbar3 as tb3
import qshot.gui.actions as actions

class ToolBar(tb3.ToolBar, tb3._PlaybackButtons):
	play_selected = QtCore.pyqtSignal()
	def add_items(self):
		super(ToolBar, self).add_items()
		self.add_play_selected_button(self, self.mainLayout)
		self.add_playback_menu()
		self.addWidget(QtGui.QLabel('  '))

		b = self.status_gui_button = QtGui.QPushButton(self)
		b.setText('Status Summary')
		b.setToolTip('Show task status summary')
		b.setStatusTip('Show task status summary')
		b.setIcon(qicons2.view.bar_chart_grey.getQIcon())

		self.statusMenu = QtGui.QMenu(self)
		ac = actions._show_task_status_action(
		                   self, 'action', 'Asset', 'knutsen', 'Knutsen Assets')
		self.statusMenu.addAction(ac)
		ac = actions._show_task_status_action(
		                   self, 'action', 'Shot', 'knutsen', 'Knutsen Shots')
		self.statusMenu.addAction(ac)
		b.setMenu(self.statusMenu)
		b.setMinimumWidth(120)

		self.addWidget(self.status_gui_button)