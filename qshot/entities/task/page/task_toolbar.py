import time
from qshot import api
from qshot.qt import QtCore, QtGui, Qt
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.gui.widgets as widgets
import qshot.gui.tooltips
import qshot.lib.helpers as h


class ToolBar(tb3.ToolBar, playback.PlaybackButtons):
	play_selected = QtCore.pyqtSignal()

	# Don't think any of this stuff currently works:

	"""
	def _addToolBarItems(self):
		self.addPlaySelectedButton(self, self.mainLayout)
		self.addPlaybackOptionsButton()
		self.addWidget(QtGui.QLabel('  '))

		if hasattr(self, 'createButton'):
			self.createButton.setToolTip(qshot.gui.tooltips.create_custom_task)
			self.createButton.setDisabled(True)
			self.createButton.setStatusTip(('Create custom tasks that are NOT linked '
			                                'to a specific shot or asset'))

		self.play_selected_button.setDisabled(True)
		self.playback_menu_button.setDisabled(True)
		self._addTaskStatusButton()
		if getattr(self.page, 'HACKSHIT_EntityTabWidget_Page', None):
			if self.page.HACKSHIT_EntityTabWidget_Page.page_type=='Sequence':
				label = QtGui.QLabel('  These tasks are updated automatically by Qshot. Please don\'t edit')
				label.setStyleSheet('color:lighgrey')
				self.mainLayout.addWidget(label)

	def refresh(self, sourceRows, selectedRows=None):
		etype = [x['link_type'] for x in sourceRows]
		isAsset = not sourceRows or list(set(etype)) == ['Asset']
		self.play_selected_button.setDisabled(isAsset)
		self.playback_menu_button.setDisabled(isAsset)
	_refreshAfterGridLoaded = refresh

	def gridSelectionChanged(self, sourceRows):
		etype = [x['link_type'] for x in sourceRows]
		isAsset = not sourceRows or list(set(etype)) == ['Asset']
		self.play_selected_button.setDisabled(isAsset)
		self.playback_menu_button.setDisabled(isAsset)
	"""