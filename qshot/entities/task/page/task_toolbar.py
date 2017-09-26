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
		self.addPlaybackOptionsButton()
		self.addWidget(QtGui.QLabel('  '))

		if hasattr(self, 'createButton'):
			self.createButton.setToolTip(qshot.help.create_custom_task)
			self.createButton.setStatusTip(('Create custom tasks that are NOT linked '
			                                'to a specific shot or asset'))

		self.play_selected_button.setDisabled(True)
		self.playback_menu_button.setDisabled(True)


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
	                                  qicons2.view.bar_chart_grey.QIcon, flat=False,
		                              objectName=self.objectName()+'/TaskStatusButton')
		self.appx.gui.set_widget_stylesheet('greyButton2', self.status_gui_button)


	def add_items_last(self):
		self.tripLabel = tb3.TripleTexLabel(self)
		self.addWidget(self.tripLabel)


	def gridLoaded(self, sourceRows):
		etype = [x['link_type'] for x in sourceRows]
		isAsset = not sourceRows or list(set(etype)) == ['Asset']
		self.play_selected_button.setDisabled(isAsset)
##			ac = actions._show_task_status_action(
		self.playback_menu_button.setDisabled(isAsset)

	def gridSelectionChanged(self, sourceRows):
		etype = [x['link_type'] for x in sourceRows]
		isAsset = not sourceRows or list(set(etype)) == ['Asset']
		self.play_selected_button.setDisabled(isAsset)
		self.playback_menu_button.setDisabled(isAsset)

