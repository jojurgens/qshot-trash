from qshot.qt import QtGui
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
from qshot.sql.model import Playlist, Project
from datetime import datetime

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'PlayItem'

	def _addToolBarItemsFirst(self):
		butt1 = qtw.PushButton(' Create ',
							  styleSheet='QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: #4479BA;\n    color:  white;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = self.create,
							  )#parentLayout=self.mainLayout)
		self.mainLayout.addWidget(butt1)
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
		qtw.Label('  ', parentLayout=self.mainLayout)


	def _addToolBarItemsLast(self):
		##spacer = QtGui.QWidget()
		##spacer.setSizePolicy(QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Expanding)
		##self.mainLayout.addWidget(spacer)

		butt = qtw.PushButton(' Rename Playlist ',
							  styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = lambda x: self.signal_command.emit('renamePlaylist', {}),
							  )#parentLayout=self.mainLayout)
		self.mainLayout.addWidget(butt)
		self.mainLayout.addWidget(qtw.Label('  '))

		butt = qtw.PushButton(' Delete Playlist ',
							  styleSheet = 'QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: rgb(100,100,100);\n    color: #FFF;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::checked {\n    background: red;\n	color: white;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = lambda x: self.signal_command.emit('deletePlaylist', {}),
							  )#parentLayout=self.mainLayout)
		self.mainLayout.addWidget(butt)
		self.mainLayout.addWidget(qtw.Label(('   Drag and drop shots or version\n'
											'   from another Qshot to add stuff to a playlist'),
											styleSheet='color:yellow'))


	def create(self):
		project = Project.find_one(Project.id==self.page.project['id'])
		playlist = Playlist(
			code = datetime.now().strftime('%A, %b %d - %H:%M'),
			project = project
		)
		playlist.add_to_session(True)
		sb = self.page.sidebar
		box = sb.sideBarWidget.boxes['sbrev_playlists']
		box.content.reload()


