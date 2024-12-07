# -*- coding: utf-8 -*-
import sys
import os
import subprocess

import qshot
from qshot.qt import QtGui, QtCore, Qt, QT_VERSION, _PYQT4
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
from qshot import Path
from qshot.sql.model import Project
from qshot.gui.pages import entity_page
from qshot.entities.project.form import project_form
from qshot.gui.explorer import explorer_widget
from qshot.filesys.stuff import open_projectdir
from qshot.gui.pages import get_page_module
import qshot.qt.all as qt


_ENABLE_WEBVIEW = True
if _PYQT4:
	from PyQt4.QtWebKit import QWebView as QWebEngineView
else:
	try:
		from qtpy.QtWebEngineWidgets import QWebEngineView
	except:
		_ENABLE_WEBVIEW = False


class BannerWidget(QtGui.QWidget):
	_blueButt = """
		QPushButton {
			padding: 7px;
			font-weight: bold;
			background: #4479BA;
			color: white;
			border: solid 1px #20538D;
			border-radius: 4px;
		}
		QPushButton::hover {
			background: orange;
			color: black;
		}
	"""
	def __init__(self, project, parent=None):
		super(BannerWidget, self).__init__(parent)
		self.project = project
		self._filebrowser_startdir = ''
		if Path('S:/').exists():
			self._filebrowser_startdir = 'S:/'

		with qtw.VBoxLayout(self) as self.mainLayout:
			self._addWebView()

			# Horizontal layout for buttons
			with qtw.HBoxLayout() as buttonLayout:
				#layout.addLayout(buttonLayout)
				buttonLayout.addStretch()

				self.change_picture_button = qtw.PushButton(
					'Change Picture...', self,
					styleSheet = 'color: rgb(200,200,200)',
					flat = True,
					clicked = self.setBanner
				)

				self.open_project_folder_button = qtw.PushButton(
					'Open Folder', self,
					styleSheet = self._blueButt,
					flat = True,
					clicked = self.openProjectDir
				)

		self.setLayout(self.mainLayout)
		_zeroMargins(self, self.mainLayout, buttonLayout)
		self.setFixedHeight(275)
		self.loadBanner()

	def _addWebView(self):
		if _ENABLE_WEBVIEW:
			# Use QWebEngineView
			self.webView = QWebEngineView()
			self.webView.setMaximumSize(QtCore.QSize(16777215, 222))
			self.mainLayout.addWidget(self.webView)

			if _PYQT4:
				self.webView.page().mainFrame().setScrollBarPolicy(
					QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff
				)
				self.webView.page().mainFrame().setScrollBarPolicy(
					QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff
				)
			elif _ENABLE_WEBVIEW:
				from qtpy.QtWebEngineWidgets import QWebEngineSettings
				self.webView.settings().setAttribute(QWebEngineSettings.PluginsEnabled, True)
				self.webView.page().runJavaScript("document.body.style.overflowX = 'hidden';")
				self.webView.page().runJavaScript("document.body.style.overflowY = 'scroll';")
		else:
			# Use _PlaceholderBannerButton
			self.webView = _PlaceholderBannerButton()
			self.webView.setStyleSheet('background-color: red')
			self.mainLayout.addWidget(self.webView)
		self.webView.setFixedHeight(222)

	def loadBanner(self, cache=True):
		banner_path = qshot.environment.storage('project_banners')
		if not banner_path.exists():
			return
		images = banner_path.files(types=['jpg', 'png', 'jpeg'])
		images = dict((f.stem, f) for f in images)
		code = self.project['code']

		if not _ENABLE_WEBVIEW:
			self.webView.setImage(images[code])
			return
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
			jquery = 'file:///%s/resources/jQuery-Ez-Background-Resize/' % qshot.PACKAGE_ROOT
		)
		if not cache and hasattr(self.webView, 'settings'):
			if _PYQT4:
				self.webView.settings().setObjectCacheCapacities(0, 0, 0)
			else:
				# Not properly tested:
				settings = self.webView.settings()
				settings.setAttribute(settings.LocalStorageEnabled, False)  # Example of disabling local storage
				##settings.setAttribute(settings.DiskCacheEnabled, False)     # Disable disk cache
				settings.setAttribute(settings.JavascriptCanAccessClipboard, False)  # Example additional setting

		if _PYQT4:
			self.webView.setHtml(html)
		else:
			self.webView.setHtml(
				html.replace('file:///S:/pipeline/qshot_storage2/', ''),
				baseUrl=QtCore.QUrl.fromLocalFile('S:/pipeline/qshot_storage2/')
			)
			self.webView.setMinimumHeight(222)

	def setBanner(self):
		filename = QtGui.QFileDialog.getOpenFileName(
		    self, 'Select Image', self._filebrowser_startdir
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
			self.project['code'] + filename.ext
		)
		filename.copy(target, overwrite=True)
		self.loadBanner(cache=False)

	def openProjectDir(self):
		open_projectdir(self.project, self)


class _PlaceholderBannerButton(QtGui.QWidget):
	def __init__(self, parent=None):
		super(_PlaceholderBannerButton, self).__init__(parent)
		layout = qt.QVBoxLayout(self)
		self.scrollArea = qt.QScrollArea()
		self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.scrollArea.setWidgetResizable(True)
		layout.addWidget(self.scrollArea)
		self.label = qt.QLabel()
		self.label.setAlignment(Qt.AlignCenter)
		self.scrollArea.setWidget(self.label)
		self.setLayout(layout)

	def setImage(self, image_path):
		pixmap = QtGui.QPixmap(image_path)
		if not pixmap.isNull():
			self.label.setPixmap(pixmap.scaled(
				self.scrollArea.width(),
				self.scrollArea.height(),
				Qt.KeepAspectRatio,
				Qt.SmoothTransformation
			))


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

	def buildPage(self, *x, **xx):
		mainLayout = qt.QVBoxLayout(self.widget)

		# Add the BannerWidget at the top
		self.bannerWidget = BannerWidget(self.project, self.widget)
		mainLayout.addWidget(self.bannerWidget)
		self.widget.setLayout(mainLayout)

		# Add the bottom splitter
		splitter = qt.QSplitter(Qt.Horizontal)
		mainLayout.addWidget(splitter)

		# Left panel: tabWidget with Project details and Gallery
		leftWidget = qt.QWidget()
		leftLayout = qt.QVBoxLayout(leftWidget)
		self.tabWidget = qt.QTabWidget()
		leftLayout.addWidget(self.tabWidget)
		leftWidget.setLayout(leftLayout)
		splitter.addWidget(leftWidget)

		# Add tabs to the tabWidget
		# Project details tab
		self.gallery = self._addGallery()
		self.projectDetailsForm = project_form.ProjectHorizontalForm(
			self.widget, self._pageApp
		)
		self.explorerWidget = explorer_widget.ExplorerWidget(
			self.widget, self.project['path_root']
		)
		splitter.addWidget(self.explorerWidget)
		splitter.setSizes([self._mainWindow.width()-500, 500])

		self.tabWidget.addTab(self.projectDetailsForm.widget, ' Project Details ')
		self.tabWidget.addTab(self.gallery.widget, ' Gallery ')

	def _addGallery(self):
		module = get_page_module('assetfile', self.projectname, 'page')
		self._WIDGETNAMEX = self.config_page['objectName2018']

		self.gallery = module.Page(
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
		self.gallery.buildPage()
		self.gallery.toolBar.view_buttons.viewSlider_thumbnails.setMaximum(320)

		qth.setValue(self.gallery.toolBar.linkTypeCombo, 0, blockSignals=True)

		self.loadGallery(
			parentEntities = [{
				'entity_type': 'Project',
				'code': self.project['code'],
				'projectname': self.project['code'],  # hacky; dont rememember why exactly
				'id': self.project['id'],
			}],
		)
		return self.gallery

	def loadGallery(
	        self,
	        filters = None,
	        parentEntities = None,
	        clear = True,
	        force = False,
	        inject = None,
	    ):
		filters = filters or {}
		conditions = [
		    ['project_id', 'is', self.config_page.project['id']],
		    ['show_in_project_gallery', 'is', True],
		]

		conditions = {'conditions': {'operator': 'and', 'conditions': conditions}}

		self.gallery.pageGrid.LOADER.load17(
		    conditions, clear=clear, force=force, inject=inject
		)
		self.gallery.widget.setCursor(Qt.ArrowCursor)
		return parentEntities  # emit on loaded

	def reloadGrid(self, *args, **kwargs):
		self.gallery.reloadGrid(*args, **kwargs)

	def _initialLoad(self):
		values = self.project.copy()
		self.projectDetailsForm.loadForm([values])

	def saveSettings(self):
		pass

def _zeroMargins(*widgets):
	for widget in widgets:
		widget.setContentsMargins(0, 0, 0, 0)

if __name__ == "__main__":
	qshot.application.EntityWindow.project_overview()
