import qshot
import qshot.gui.toolbar3 as tb3
import qshot.qt.qtwidgets2 as qtw
from qshot.qt import Qt

class ToolBar(tb3.ToolBar):
	page_type = 'Asset'

	def addItems(self):
		if self.page.project['code']!='qvisten_assets':
			label = qtw.PushButton(
				self, 'All Qvisten Assets',
				flat = True,
				clicked = self.goToProject,
				styleSheet = (
					"QPushButton { text-decoration: none; color: lightblue; }"
					"QPushButton:hover { text-decoration: underline; color: orange; }"
				)
			)
			self.addWidget(label)

	def goToProject(self):
		# hack schmac
		qshot.get_app(self).window.setPage(
			'Asset',
			{
				'code': 'qvisten_assets',
				'name': 'Qvisten Assets',
				'entity_type': 'Project',
			},
		)
