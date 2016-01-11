from qshot.qt import QtGui
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.icons2 as qicons

class ToolBar(shot_toolbar.ToolBar):

	def add_items(self):
		self.__debug('')
		super(ToolBar, self).add_items()
		if self.config_page['projectname'] == 'hakkebakke':
			def booger():
				import webbrowser
				webbrowser.open_new_tab('https://docs.google.com/spreadsheets/d/1z0GqiXlkENjtAnyQwPTGKyRPYiXimg3WWaqbhbyNTrU/edit#gid=0&vpid=A2')
			butt = QtGui.QPushButton('Editorial Status')
			butt.clicked.connect(booger)
			butt.setIcon(qicons.logos.google_blue.QIcon)
			self.addWidget(butt)