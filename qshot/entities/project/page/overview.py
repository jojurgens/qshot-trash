# -*- coding: utf-8-*-
# Butt ugly code. This is just a quick hack that isn't really supported any longer
import qshot
from qshot.qt import QtGui, QtCore, Qt, QT_VERSION
from qshot.qt.QtWebKit import _ENABLE_QTWEBKIT
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
from qshot import Path
import qshot.entities.project.page.ui.project_homepage_ui as ui
from qshot.sql.model import Project
import qshot.gui.pages.entity_page as entity_page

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


class Page(entity_page.EntityPage):
	page_type = 'Overview'

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		# yeah baby, why aint build called (through after page selected)
		self.project = Project.find_one(Project.code==self.projectname)
		self.project = self.project.extract()
		self._filebrowser_startdir = ''
		if Path('S:/').exists():
			self._filebrowser_startdir = 'S:/'
		self.sidebar = None
		self.buildPage()

	def buildPage(self):
		if hasattr(self, 'gui'):
			return
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self.widget)
		self.widget.daddy = self

		import qshot.entities.project.page.project_details_form as form
		import qshot.entities.project.page.ui.project_details_horizontal_ui as horizontal_ui

		self.detailsTabHack = form.DetailsForm(self.widget, self.app18, ui=horizontal_ui)
		self.detailsTabHack.setMaximumWidth(900)
		self.gui.horizontalLayout.addWidget(self.detailsTabHack)
		self.gui.verticalLayout_4.insertWidget(0, self.detailsTabHack.thumbnail)
		self.gui.tabWidget.addTab(self.detailsTabHack, 'Project Details')

		if _ENABLE_QTWEBKIT and QT_VERSION=='PyQt4':
			self.gui.webView.page().mainFrame().setScrollBarPolicy(
			    QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
			self.gui.webView.page().mainFrame().setScrollBarPolicy(
				QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
			self.load_image()

		self.gui.button_change_picture.clicked[bool].connect(
			lambda *x: self.set_picture())
		self.gui.pushButton.clicked[bool].connect(
			lambda *x: self.cmd_open_projectdir(*x))

		self._set_projectdata()
		self._add_view_HACKSCHMACK()

		# Hacketi - has_subtabs=False isnt passed properly, so subtabs ARE built.
		# Just hide them here.
		if hasattr(self.content, 'sub_tabs') and self.content.sub_tabs:
			self.content.sub_tabs.parent().hide()

	def cmd_open_projectdir(self, *x):
		import qshot.commands
		qshot.commands.open_projectdir(self.project, self.widget)

	def load_image(self, cache=True):
		banner_path = qshot.storage('project_banners')
		if not banner_path.exists():
			return
		images = banner_path.files(types=['jpg','png','jpeg'])
		images = dict((f.stem,f) for f in images)
		code = self.project['code']
		if code in images:
			image = "file:///" + str(images[code])
		else:
			image = "file:///"+banner_path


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
		                           qshot_rootdir = qshot.ROOT,
		                           script = script,
		                           jquery = 'file:///%s/entities/project/page/ui/jQuery-Ez-Background-Resize/jquery-1.11.0.min.js' % qshot.ROOT,
		                           resize = 'file:///%s/entities/project/page/ui/jQuery-Ez-Background-Resize/jquery.ez-bg-resize.js' % qshot.ROOT,
		                           css    = 'file:///%s/entities/project/page/ui/jQuery-Ez-Background-Resize/lib.css' % qshot.ROOT
		                           )
		if not cache:
			self.gui.webView.settings().setObjectCacheCapacities(0,0,0)
		self.gui.webView.setHtml(html)


	def _add_view_HACKSCHMACK(self):
		try:
			# @import_error_wtf 2019-10-10
			# Importing page class here suddenly started failing, then the problem was (mostly) gone after machine restart!
			import qshot.entities.assetfile.page.assetfile_page as page
		except AttributeError:
			qshot.report_exception()
			page = qshot.core.support.get_page_module('assetfile', self.projectname, 'page', None, None)

		config_page = self.config_page
		self._WIDGETNAMEX = config_page['objectName2018']

		self.content = page.Page(self.widget, self.app18,
				                 project     = config_page['project'],
				                 initialView = 'boxView',
				                 objectName2018= config_page['objectName2018']+'/assetfileHACKSCHMACK',
				                 subtab = True,
				                 has_sidebar = False,
				                 has_details = False,
				                 has_subtabs = False
				                 )
		self.content.buildPage()
		self.content.toolBar.view_buttons.viewSlider_thumbnails.setMaximum(320)

		qth.setValue(self.content.toolBar.linkTypeCombo, 0, blockSignals=True)
		#self.content.toolBar.link_type.hide()

		self.gui.verticalLayout_2.addWidget(self.content.widget)
		self.gui.verticalLayout_2.setMargin(0)

		self.uglyOldGalleryLoadingFunction(step=None,
		                                   parentEntities = [
		                                       {'entity_type': 'Project',
		                                        'code': self.project['code'],
		                                        'projectname': self.project['code'], # hacky; dont rememember why exactly
		                                        'id': self.project['id']}])

	def reloadGrid(self, *args, **kwargs):
		self.content.reloadGrid(*args, **kwargs)

	def set_picture(self):
		filename = QtGui.QFileDialog.getOpenFileName(self.widget,
				                                     'Select Image',
				                                     self._filebrowser_startdir)
		if not filename:
			return
		filename = Path(filename)
		self._filebrowser_startdir = filename.parent
		target = (qshot.storage('project_banners') /
				  self.config_page['projectname']+filename.ext)
		filename.copy(target, overwrite=True)
		self.load_image(cache=False)



	def _set_projectdata(self):
		values = qshot.core.compatibility.copy_data(self.project)
		self.detailsTabHack.loadForm([values])

		self.gui.label.setText(u'''
<table>
    <tr><td><b>Client/Product:</b></td><td>{client}</td></tr>
    <tr><td><b>Year:</b></td>          <td>{year}</td></tr>
    <tr><td><b>Description:</b>        </td><td>{description}</td></tr>
    <tr><td><b>Database Id:</b></td>   <td>{id}</td></tr>
    <tr><td><b>Status:</b></td>        <td>{status}</td></tr>
    <tr><td><b>Project Type:</b></td>  <td>{project_type}</td></tr>
    <tr><td><b>Technique:</b></td>     <td>{technique}</td></tr>
    <tr><td><b>Tags:</b></td>          <td>{tag_str}</td></tr>
    <tr><td><b>Fps:</b>                </td><td>{fps}</td></tr>
    <tr><td><b>Resolution:</b>         </td><td>{resolution}</td></tr>
</table>'''.format(**self.project))

	def _after_page_selected(self, *args, **kwargs):
		pass
	def settings_save(self):
		pass

	def uglyOldGalleryLoadingFunction(self,
		                              filters = None,
		                              FILTER_GETTER_HACK = None,
		                              parentEntities=None,
		                              clear=True,
		                              force=False,
		                              inject=None,
		                              maintain_selection=True,
		                              caller='Assetfile-page',
		                              injectRows2018 = False,
		                              step=''):

		filters = filters or {}
		conditions =  [
			['project_id', 'is', self.config_page.project['id']],
			['show_in_project_gallery', 'is', True]]

		conditions = {
			'conditions': {
			    'operator': 'and',
			    'conditions': conditions
			    }
		}

		self.content.pageGrid.LOADER.load17(conditions,
			                             clear = clear,
			                             force = force,
			                             inject = inject,
			                             caller = caller)
		self.content.widget.setCursor(Qt.ArrowCursor)
		return parentEntities # emit on loaded


def demo():
	from qshot.qt.window import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(Demo, self).__init__(parent)

		def setupUi(self, parent):
			page = Page()
			self.setCentralWidget(page.widget)

	Demo.launch(parent=None, dark=True)


if __name__ == '__main__':
	demo()