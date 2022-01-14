from qshot.qt import QtGui
import qshot.icons2 as qicons
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.widgets as widgets
from qshot.sql.model import Playlist, Project
from datetime import datetime

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'PlayItem'

	def _addToolBarItemsFirst(self):
		butt = widgets.createCommandButton(self.mainLayout, "Add Shots",
										   lambda *x: self.signal_command.emit('showAddEntitiesWindow',
																			   {'entity_type': 'Shot',
																				'guiMessage': 'Drag shots from this window and drop it in the PlayList'}),
										   qicons.actions.link.QIcon,
										   #styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
										   flat=False,
										   objectName=self.objectName()+'/showShotsWindow')
		butt.setStyleSheet('QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }')

		self.mainLayout.addWidget(qtw.Label('  '))

		butt2 = qtw.PushButton(' Reorder ',
							  styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = lambda x: self.signal_command.emit('reorderPlaylist', {}),
							  )#parentLayout=self.mainLayout)
		self.mainLayout.addWidget(butt2)
		self.mainLayout.addWidget(qtw.Label('  '))

		butt2 = qtw.PushButton(' Remove Selected ',
							  styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = lambda x: self.signal_command.emit('removeFromPlayList', {}),
							  )
		self.mainLayout.addWidget(butt2)