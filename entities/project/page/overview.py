from qshot.qt import QtGui, QtCore, Qt
import qshot.entities.project.page.ui.project_homepage_ui as ui
from qshot.sql.model import Project
from qshot.gui.pages.entity_page import EntityPage

#self.project = Project.find_one(Project.code=='big_buck_bunny').extract()


class Page(EntityPage):
	page_type = 'Overview'
	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		# yeah baby, why aint build called (through after page selected)
		self.project = Project.find_one(Project.code==self.projectname)
		self.project = self.project.extract()
		self.build()
####		#----------------------------------------------------------------------
####		# required on ALL pages:
####		# should be done by EnttyPage - or maybe a Page superclass that is entity agnostic
####		self.widget = EntityPage_mainWidget(parent, 'Overview')
####		self._PAGE_NAME = '%s/%s' % (projectcode, self.__class__.__name__)
####		#-----------------------------------------------------------------------

	def build(self):
		if hasattr(self, 'gui'):
			return
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self.widget)
		self.widget.daddy = self

		self._set_projectdata()
		self._add_view_HACKSCHMACK()

	def _add_view_HACKSCHMACK(self):
		import qshot.entities.assetfile.page.assetfile_page as page

		config_page = self.config_page
		self._WIDGETNAMEX = config_page['name']

		self.content = page.Page(self.widget,
		                         project     = config_page['project'],
		                         projectname = config_page['projectname'],
		                         app_id      = config_page['app_id'],
		                         initialView = 'boxView',
		                         widget_name = config_page['name']+'/assetfileHACKSCHMACK',
		                         #hide_toolbar = False,
		                         config_page = {
		                             'has_sidebar': False,
		                             'has_details': False,
		                             'has_subtabs': False
		                         })
		self.content.build()
		self.content.toolBar.view_buttons.viewSlider_thumbnails.setMaximum(320)

		self.gui.verticalLayout_2.addWidget(self.content.widget)

		self.content.load([{'entity_type': 'Project',
		                    'projectname': self.project['code'],
		                    'id': self.project['id']}])


		#self.content.build()
		#self.setContentsMargins(0,0,0,0)
		#self.content.widget.setContentsMargins(0,0,0,0)



	def _set_projectdata(self):
		if self.project['path_thumbnail']:
			icon = QtGui.QIcon()
			icon.addPixmap(
		        QtGui.QPixmap(self.project['path_thumbnail'].split('|')[0]%320))
			self.gui.thumbnail_placeholder.setIcon(icon)
		else:
			self.gui.thumbnail_placeholder.hide()

		self.gui.title_label.setText(self.project['name'])

		self.gui.label.setText('''
<table>
    <tr><td><b>Client/Product:</b></td><td>{client}</td></tr>
    <tr><td><b>Year:</b></td><td>{year}</td></tr>
    <tr><td><b>Project Id:</b></td><td>{project_id}</td></tr>
    <tr><td><b>Status:</b></td><td>{status}</td></tr>
    <tr><td><b>Project Type:</b></td><td>{project_type}</td></tr>
    <tr><td><b>Technique:</b></td><td>{technique}</td></tr>
    <tr><td><b>Tags:</b></td><td>{tag_str}</td></tr>
    <tr><td><b>Description:</b></td><td>{description}</td></tr>
</table>'''.format(**self.project))

	def _after_page_selected(self, *args, **kwargs):
		pass
	def settings_save(self):
		pass



def demo():
	from qshot.qgrid._dependencies.window3 import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)

		def setupUi(self, parent):
			page = Page()
			self.setCentralWidget(page.widget)

	Demo.launch(dark=True)


if __name__ == '__main__':
	demo()