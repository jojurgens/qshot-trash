# -*- coding: utf-8-*-
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.entities.project.page.ui.project_homepage_ui as ui
from qshot.sql.model import Project
from qshot.gui.pages.entity_page import EntityPage

#self.project = Project.find_one(Project.code=='big_buck_bunny').extract()

##class WebView(QWebView):
##    def mousePressEvent(self, event):
##        url = self.page().currentFrame().hitTestContent(event.pos()).linkUrl()
##        if url.isValid():
##			print url.toString()
##        event.accept()
##
##    def contextMenuEvent(self, event):
##        event.accept()


class Page(EntityPage):
	page_type = 'Overview'
	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		# yeah baby, why aint build called (through after page selected)
		self.project = Project.find_one(Project.code==self.projectname)
		self.project = self.project.extract()
		self._filebrowser_startdir = ''
		if Path('S:/').exists():
			self._filebrowser_startdir = 'S:/'
		self.build()

	def build(self):
		if hasattr(self, 'gui'):
			return
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self.widget)
		self.widget.daddy = self

		import qshot.entities.project.page.project_details_form as form
		import qshot.entities.project.page.ui.project_details_horizontal_ui as horizontal_ui

		self.detailsTabHack = form.DetailsForm(self.widget, ui=horizontal_ui)
		self.detailsTabHack.setMaximumWidth(900)
		self.gui.horizontalLayout.addWidget(self.detailsTabHack)
		self.gui.verticalLayout_4.insertWidget(0, self.detailsTabHack.thumbnail)
		self.gui.tabWidget.addTab(self.detailsTabHack, 'Project Details')

		self.gui.webView.page().mainFrame().setScrollBarPolicy(
		    QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
		self.gui.webView.page().mainFrame().setScrollBarPolicy(
		    QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
		self.load_image()

		self.gui.button_change_picture.clicked[bool].connect(
		    lambda *x: self.set_picture())
		self.gui.pushButton.clicked[bool].connect(
		    lambda *x: self.cmd_open_dir(*x))

		self._set_projectdata()
		self._add_view_HACKSCHMACK()

		# Hacketi - has_subtabs=False isnt passed properly, so subtabs ARE built.
		# Just hide them here.
		if hasattr(self.content, 'sub_tabs') and self.content.sub_tabs:
			self.content.sub_tabs.parent().hide()

	def cmd_open_dir(self, *x):
		if not self.project['path_root']:
			self.show_error2('No idea where this is',
			                'No root folder has been defined for this project')
		elif Path(self.project['path_root']).exists():
			Path(self.project['path_root']).startfile()
		else:
			self.show_error2('Lost in space',
			                ("Could not find folder %s. \n"
			                "It may have been archived, or some monkey with a Wacom\n"
			                "has dragged it into another project folder.") % self.project['path_root'])


	def load_image(self, cache=True):
		if not Path('S:/pipeline/qshot_storage/project_banners').exists():
			return
		images = Path('S:/pipeline/qshot_storage/project_banners').files(types=['jpg','png','jpeg'])
		images = dict((f.stem,f) for f in images)
		code = self.project['code']
		if code in images:
			image = "file:///" + str(images[code])
		else:
			image = "file:///S:/pipeline/qshot_storage/project_banners/placeholder.jpg"


		script = '''$(document).ready(function() {
		                     $("body").ezBgResize({
		                         img     : "IMAGE",
		                         opacity : 1, // Opacity. 1 = 100%.  This is optional.
		                         center  : true // Boolean (true or false). This is optional. Default is true.
		                     });
		                 });'''.replace('IMAGE', image)
		html = u'''
		        <head>
		             <link rel="stylesheet"
		                   href="file:///{qshot_rootdir}/entities/project/page/ui/jQuery-Ez-Background-Resize/lib.css"
		                   type="text/css" media="screen" title="no title" charset="utf-8">
		             <script src="file:///{qshot_rootdir}/entities/project/page/ui/jQuery-Ez-Background-Resize/jquery-1.11.0.min.js" type="text/javascript" charset="utf-8"></script>
		             <script src="file:///{qshot_rootdir}/entities/project/page/ui/jQuery-Ez-Background-Resize/jquery.ez-bg-resize.js" type="text/javascript" charset="utf-8"></script>
		             <script>
		                 {script}
		             </script>
		         </head>
		         <body>
		             <div id="container">
		                 <h1>{name}</h1>
		             </div>
		         </body>
		         </html>'''.format(name = self.project['name'],
		                           qshot_rootdir = qshot.rootdir,
		                           script = script,
		                           jquery = 'file:///%s/entities/project/page/ui/jQuery-Ez-Background-Resize/jquery-1.11.0.min.js' % qshot.rootdir,
		                           resize = 'file:///%s/entities/project/page/ui/jQuery-Ez-Background-Resize/jquery.ez-bg-resize.js' % qshot.rootdir,
		                           css    = 'file:///%s/entities/project/page/ui/jQuery-Ez-Background-Resize/lib.css' % qshot.rootdir
		                           )
		if not cache:
			self.gui.webView.settings().setObjectCacheCapacities(0,0,0)
		self.gui.webView.setHtml(html)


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
		                         subtab = True,
		                         config_global = self.config_global,
		                         config_page = {
		                             'has_sidebar': False,
		                             'has_details': False,
		                             'has_subtabs': False
		                         })
		self.content.build()
		self.content.toolBar.view_buttons.viewSlider_thumbnails.setMaximum(320)

		qth.setValue(self.content.toolBar.link_type, 0, blockSignals=True)
		#self.content.toolBar.link_type.hide()

		self.gui.verticalLayout_2.addWidget(self.content.widget)
		self.gui.verticalLayout_2.setMargin(0)

		self.content.load([{'entity_type': 'Project',
		                    'code': self.project['code'],
		                    'projectname': self.project['code'], # hacky; dont rememember why exactly
		                    'id': self.project['id']}])


		#self.content.build()
		#self.setContentsMargins(0,0,0,0)
		#self.content.widget.setContentsMargins(0,0,0,0)

	def reload(self, *args, **kwargs):
		self.content.GRID.reload(*args, **kwargs)

	def set_picture(self):
		filename = QtGui.QFileDialog.getOpenFileName(self.widget,
		                                             'Select Image',
		                                             self._filebrowser_startdir)
		if not filename:
			return
		filename = Path(filename)
		self._filebrowser_startdir = filename.parent
		target = Path('S:/pipeline/qshot_storage/project_banners',
		              self.config_page['projectname']+filename.ext)
		filename.copy(target, overwrite=True)
		self.load_image(cache=False)



	def _set_projectdata(self):
		if self.project['path_thumbnail']:
			icon = QtGui.QIcon()
			icon.addPixmap(
		        QtGui.QPixmap(self.project['path_thumbnail'].split('|')[0]%320))
		values = self.project.copy()
		self.detailsTabHack.set_values([values])


		self.gui.label.setText(u'''
<table>
    <tr><td><b>Client/Product:</b></td><td>{client}</td></tr>
    <tr><td><b>Year:</b></td>          <td>{year}</td></tr>
    <tr><td><b>Project Id:</b></td>    <td>{project_id}</td></tr>
    <tr><td><b>Database Id:</b></td>   <td>{id}</td></tr>
    <tr><td><b>Status:</b></td>        <td>{status}</td></tr>
    <tr><td><b>Project Type:</b></td>  <td>{project_type}</td></tr>
    <tr><td><b>Technique:</b></td>     <td>{technique}</td></tr>
    <tr><td><b>Tags:</b></td>          <td>{tag_str}</td></tr>
    <tr><td><b>Description:</b>        </td><td>{description}</td></tr>
</table>'''.format(**values))

	def _after_page_selected(self, *args, **kwargs):
		pass
	def settings_save(self):
		pass





##import qshot.entities.project.page
##class ProjectDetails(class SideBar(sidebar.SideBar):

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