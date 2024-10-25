from qshot.qt import QtGui
import qshot.icons2 as qicons
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
##import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.widgets as widgets
##from qshot.qt.style import stylesheet
##from qshot.sql.model import Playlist, Project
##from datetime import datetime

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'PlayItem'

	def _addToolBarItemsFirst(self):
		widgets.createCommandButton(
			self.mainLayout,
			"Add Shots",
			lambda *x: self.signal_command.emit(
				'showAddEntitiesWindow',
				{'entity_type': 'Shot',
				 'guiMessage': 'Drag shots from this window and drop it in the PlayList'}
				),
			qicons.actions.link.QIcon,
			flat=False,
			objectName=self.objectName()+'/showShotsWindow',
		)
		#butt.setStyleSheet(stylesheet.dark_button.BUTTON_CSS['grey'])
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		butt = widgets.createCommandButton(
			self.mainLayout,
			"Add Versions",
			lambda *x: self.signal_command.emit(
				'showAddEntitiesWindow',
				{'entity_type': 'Version',
				 'guiMessage': 'Drag versions from this window and drop it in the PlayList'}
				),
			qicons.actions.link.QIcon,
			flat=False,
			objectName=self.objectName()+'/showShotsWindow',
		)
		#butt.setStyleSheet(stylesheet.dark_button.BUTTON_CSS['grey'])
		self.mainLayout.addWidget(QtGui.QLabel('  '))


		qtw.PushButton(
			' Reorder ',
			#styleSheet = stylesheet.dark_button.BUTTON_CSS['grey'],
			clicked = lambda x: self.signal_command.emit('reorderPlaylist', {}),
			parentLayout=self.mainLayout
		)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		qtw.PushButton(
			' Remove Selected ',
			#styleSheet = stylesheet.dark_button.BUTTON_CSS['grey'],
			clicked = lambda x: self.signal_command.emit('removeFromPlayList', {}),
			parentLayout=self.mainLayout
		)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		##butt4 =
		#qtw.PushButton(
		#	' Default Layout ',
		#	#styleSheet = stylesheet.dark_button.BUTTON_CSS['grey'],
		#	clicked = lambda x: self.signal_command.emit('playlistDefaultLayout', {}),
		#	parentLayout=self.mainLayout
		#)
		self.mainLayout.addWidget(QtGui.QLabel('  '))