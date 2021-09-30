import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
from qshot.sql.model import Playlist, Project
from datetime import datetime
class ToolBar(shot_toolbar.ToolBar):
	page_type = 'PlayItem'

	def _addToolBarItemsFirst(self):
		butt = qtw.PushButton('Create',
							  styleSheet='QPushButton {\n	padding: 7px;\n	font-weight: bold;\n    background: #4479BA;\n    color:  white;\n    border: solid 1px #20538D;\n    border-radius: 4px;\n }\nQPushButton::hover {\n    background: orange;\n	color: black;\n }\nQPushButton::disabled {\n    background:  rgb(85,85,85);\n	color:  rgb(125,125,125);\n }',
							  clicked = self.create)

		self.mainLayout.addWidget(butt)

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


