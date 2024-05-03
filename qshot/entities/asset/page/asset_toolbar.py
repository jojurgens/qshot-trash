import qshot
import qshot.gui.toolbar3 as tb3
import qshot.qt.qtwidgets2 as qtw
from qshot.qt import QtGui as qg

class ToolBar(tb3.ToolBar):
	page_type = 'Asset'

	def addItems(self):
		if self.page.project['code']!='qvisten_assets':
			#qtw.Widget(
			#	self, parentLayout=self,
			#	sizePolicy = (qg.QSizePolicy.Expanding, qg.QSizePolicy.Minimum)
			#)
			qtw.PushButton(
				self, 'All Qvisten Assets',
				flat = True,
				clicked = self.goToProject,
				parentLayout = self,
				styleSheet = (
					"QPushButton { text-decoration: none; color: lightblue; }"
					"QPushButton:hover { text-decoration: underline; color: orange; }"
				)
			)

	def goToProject(self):
		# hack schmac
		qshot.get_app(self).window.setPage(
			'Asset', {
				'code': 'qvisten_assets',
				'name': 'Qvisten Assets',
				'entity_type': 'Project',
				'path_template': 1938
			},
		)
