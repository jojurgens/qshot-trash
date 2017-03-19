from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons2
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.gui.actions as actions
import qshot.gui.widgets as widgets
import qshot.help


class ToolBar(tb3.ToolBar, playback.PlaybackButtons):
	play_selected = QtCore.pyqtSignal()
	def add_items(self):
		super(ToolBar, self).add_items()
		self.add_play_selected_button(self, self.mainLayout)
		self.add_playback_menu()
		self.addWidget(QtGui.QLabel('  '))

		if hasattr(self, 'createButton'):
			self.createButton.setToolTip(qshot.help.create_custom_task)
			self.createButton.setStatusTip(('Create custom tasks that are NOT linked '
			                                'to a specific shot or asset'))

		def callback():
			# this is such shit, but will refactor in Qshot 3
			if hasattr(self, 'scheduleWindow'):
				self.scheduleWindow.window.show()
			else:
				self.scheduleWindow = actions.showScheduleWindow(self.mainWindow(),
					                                             entity_type='Shot',
					                                             projectname='',
					                                             forceTab = True)
		self.status_gui_button = \
	        actions.makeCommandButton(self.mainLayout, 'Task Status', callback,
	                                  qicons2.view.bar_chart_grey.QIcon, flat=False)


	def add_items_last(self):
		self.tripLabel = tb3.TripleTexLabel(self)
		self.addWidget(self.tripLabel)

##		if self.project['code'] in ('knutsen','rulletrappen'):
##			b = self.status_gui_button = widgets.FlatHoverButt(self, 'Status Summary',
##		                                                   tip='Show task status summary',
##		                                                   icon=qicons2.view.bar_chart_grey.getQIcon(),
##		                                                   width = 125)
##
##			self.statusMenu = QtGui.QMenu(self)
##			ac = actions._showTaskStatusAction(
##				               self, 'action', 'Asset', 'knutsen', 'Knutsen Assets')
##			self.statusMenu.addAction(ac)
##			ac = actions._showTaskStatusAction(
##				               self, 'action', 'Shot', 'knutsen', 'Knutsen Shots')
##			self.statusMenu.addAction(ac)
##			b.setMenu(self.statusMenu)
##
##			self.addWidget(self.status_gui_button)