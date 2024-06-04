# -*- coding: utf-8-*-
# Butt ugly code. This is just a quick hack that isn't really supported any longer

import qshot
from qshot.qt import QtGui, QtCore, Qt, QT_VERSION, _PYQT4
import qshot.qt.qthelpers as qth
from qshot import Path
import qshot.entities.project.page.ui.project_homepage_ui as ui
from qshot.sql.model import Project
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.project.form.project_form as form
from qshot.filesys.stuff import open_projectdir
from qshot.gui.pages import get_page_module


class Page(entity_page.EntityPage):
	page_type = 'Overview'

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		self.project = Project.find_one(Project.code == self.projectname)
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

		self.detailsTabHack = form.ProjectHoriozontalForm(self.widget, self._pageApp)
		self.gui.horizontalLayout.addWidget(self.detailsTabHack.widget)
		self.gui.verticalLayout_4.insertWidget(0, self.detailsTabHack.widget.gui.thumbnailButton)
		self.gui.tabWidget.insertTab(0, self.detailsTabHack.widget, ' Details ')
		self.gui.tabWidget.setCurrentIndex(0)
		self.gui.tabWidget.setTabText(1, 'Gallery')

		if _PYQT4:
			self.gui.webView.page().mainFrame().setScrollBarPolicy(
			    QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff
			)
			self.gui.webView.page().mainFrame().setScrollBarPolicy(
			    QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff
			)
		elif qshot.qt._ENABLE_WEBVIEW:
			try:
				from qtpy.QtWebEngineWidgets import QWebEngineSettings
				self.gui.webView.settings().setAttribute(QWebEngineSettings.PluginsEnabled, True)
				self.gui.webView.page().runJavaScript("document.body.style.overflowX = 'hidden';")
				self.gui.webView.page().runJavaScript("document.body.style.overflowY = 'scroll';")
			except Exception as err:
				print('#0e4u74e90', repr(err))
		else:
			print('Disabled webview')


		self.loadBanner()

		self.gui.button_change_picture.clicked[bool].connect(
		    lambda *x: self.setBanner()
		)
		self.gui.pushButton.clicked[bool].connect(lambda *x: self.openProjectDir(*x))

		self._addGallery()

		# Hacketi - has_subtabs=False isnt passed properly, so subtabs ARE built.
		# Just hide them here.
		if hasattr(self.content, 'sub_tabs') and self.content.sub_tabs:
			self.content.sub_tabs.parent().hide()

	def openProjectDir(self, *x):
		open_projectdir(self.project, self.widget)

	def loadBanner(self, cache=True):
		banner_path = qshot.environment.storage('project_banners')
		if not banner_path.exists():
			return
		images = banner_path.files(types=['jpg', 'png', 'jpeg'])
		images = dict((f.stem, f) for f in images)
		code = self.project['code']

		if code in images:
			image = "file:///" + str(images[code])
		else:
			image = "file:///" + banner_path

		script = '''
		$(document).ready(function() {
				$("body").ezBgResize({
					img     : "IMAGE",
					opacity : 1, // Opacity. 1 = 100%.  This is optional.
					center  : true // Boolean (true or false). This is optional. Default is true.
				});
			});'''.replace('IMAGE', image)

		html = (u'''
		<head>
		   <link rel="stylesheet"
			  href="{jquery}//lib.css"
			  type="text/css" media="screen" title="no title" charset="utf-8">
		   <script src="{jquery}/jquery-1.11.0.min.js" type="text/javascript" charset="utf-8"></script>
		   <script src="{jquery}/jquery.ez-bg-resize.js" type="text/javascript" charset="utf-8"></script>
		   <script>{script}</script>
		</head>
		<body style="overflowX:hidden; overflowY:hidden">
		   <div id="container">
			  <h1>{name}</h1>
		   </div>
		</body>
		</html>''').format(
			name = self.project['name'],
			qshot_rootdir = qshot.ROOT,
			script = script,
			jquery = (
				u'file:///%s/entities/project/page/ui/'
				u'jQuery-Ez-Background-Resize/' % qshot.ROOT
			)
		)
		if not cache and hasattr(self.gui.webView, 'settings'):
			self.gui.webView.settings().setObjectCacheCapacities(0, 0, 0)
		if _PYQT4:
			self.gui.webView.setHtml(html)
		else:
			self.gui.webView.setHtml(
				html.replace('file:///S:/pipeline/qshot_storage2/', ''),
				baseUrl=QtCore.QUrl.fromLocalFile('S:/pipeline/qshot_storage2/')
			)
			self.gui.webView.setMinimumHeight(222)

	def _addGallery(self):
		page = get_page_module('assetfile', self.projectname, 'page')
		self._WIDGETNAMEX = self.config_page['objectName2018']

		self.content = page.Page(
		    self.widget,
		    self._pageApp,
		    project = self.config_page['project'],
		    initialView = 'boxView',
		    objectName2018 = self.config_page['objectName2018'] + '/assetfileHACKSCHMACK',
		    subtab = True,
		    has_sidebar = False,
		    has_details = False,
		    has_subtabs = False,
		)
		self.content.buildPage()
		self.content.toolBar.view_buttons.viewSlider_thumbnails.setMaximum(320)

		qth.setValue(self.content.toolBar.linkTypeCombo, 0, blockSignals=True)
		# self.content.toolBar.link_type.hide()

		self.gui.verticalLayout_2.addWidget(self.content.widget)
		self.gui.verticalLayout_2.setMargin(0)

		self.uglyOldGalleryLoadingFunction(
		    step = None,
		    parentEntities = [{
				'entity_type': 'Project',
				'code': self.project['code'],
				'projectname': self.project['code'],  # hacky; dont rememember why exactly
				'id': self.project['id'],
			}],
		)

	def reloadGrid(self, *args, **kwargs):
		self.content.reloadGrid(*args, **kwargs)

	def setBanner(self):
		filename = QtGui.QFileDialog.getOpenFileName(
		    self.widget, 'Select Image', self._filebrowser_startdir
		)
		if not filename:
			return
		if isinstance(filename, tuple):
			filename = Path(filename[0])
		else:
			filename = Path(filename)
		self._filebrowser_startdir = filename.parent
		target = Path(
		    qshot.environment.storage('project_banners'),
			self.config_page['projectname'] + filename.ext
		)
		filename.copy(target, overwrite=True)
		self.loadBanner(cache=False)

	def _initialLoad(self):
		values = self.project.copy()
		self.detailsTabHack.loadForm([values])

		self.gui.label.setText(u'''
	<table>
	    <tr><td><b>Year:</b></td>          <td>{year}</td></tr>
	    <tr><td><b>Description:</b>        </td><td>{description}</td></tr>
	    <tr><td><b>Database Id:</b></td>   <td>{id}</td></tr>
	    <tr><td><b>24/7 Id:</b></td>       <td>{tb}</td></tr>
	    <tr><td><b>Status:</b></td>        <td>{status}</td></tr>
	    <tr><td><b>Project Type:</b></td>  <td>{project_type}</td></tr>
	    <tr><td><b>Technique:</b></td>     <td>{technique}</td></tr>
	    <tr><td><b>Tags:</b></td>          <td>{tag_str}</td></tr>
	    <tr><td><b>Fps:</b>                </td><td>{fps}</td></tr>
	    <tr><td><b>Resolution:</b>         </td><td>{resolution}</td></tr>
	</table>'''.format(**self.project))

	def saveSettings(self):
		pass

	def uglyOldGalleryLoadingFunction(
	    self,
	    filters = None,
	    FILTER_GETTER_HACK = None,
	    parentEntities = None,
	    clear = True,
	    force = False,
	    inject = None,
	    maintain_selection = True,
	    caller = 'Assetfile-page',
	    injectRows2018 = False,
	    step = '',
	    ):
		filters = filters or {}
		conditions = [
		    ['project_id', 'is', self.config_page.project['id']],
		    ['show_in_project_gallery', 'is', True],
		]

		conditions = {'conditions': {'operator': 'and', 'conditions': conditions}}

		self.content.pageGrid.LOADER.load17(
		    conditions, clear=clear, force=force, inject=inject, caller=caller
		)
		self.content.widget.setCursor(Qt.ArrowCursor)
		return parentEntities  # emit on loaded
