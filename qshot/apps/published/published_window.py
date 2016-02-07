import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

#os.environ['QSHOT_SQLITE'] = 'True'

from qshot.qt import QtGui, QtCore, Qt
import qshot
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.qt.widgets.stateful as stateful
import qshot.qt.window
import qshot.qt.projexui.xtreewidget as xtreewidget
import qshot.entities.publishevent.page.publishevent_page as publishevent_page
import qshot.entities.publishfile.page.publishfile_page as publishfile_page
import qshot.qt.tank.debug as qtdb

class PublishedWindow(qshot.qt.window.MainWindow):
	__id__ = qshot.__id__[0], qshot.__id__[1]+'-PublishedWindow'

	def __init__(self, parent, pageConfig, project=None):
		super(PublishedWindow, self).__init__(parent,
		                                      _refactor_restoreSettings = True,
		                                      app_id=self.__id__)

		self.config_global = main_config.Config(self, app_id=self.__id__)

		self.pageConfig = pageConfig
		project = project or (self.qsettings().value('project') or 'odd')
		if isinstance(project, basestring):
			self.project = {'code': project}
		else:
			self.project = project

		self.page_type = 'Asset'
		self.currentEntity = None
		self.setWindowTitle('Create Files & Folders')
		self.setWindowIcon(qicons.filetypes.folders.folder_open_add.QIcon)

		self.widget = QtGui.QWidget(self)
		self.setCentralWidget(self.widget)
		self.build()

	def closeEvent(self, event):
		if 'maya' in sys.executable:
			self.hide()
			print 'DONT DIE ON ME, ARGENTINA'
			event.ignore()
		else:
			super(PublishedWindow, self).closeEvent(event)

##class PublishedDialog(QtGui.QDialog):
##	__id__ = qshot.__id__[0], qshot.__id__[1]+'-PublishedWindow'
##
##	def __init__(self, parent, pageConfig, project=None):
##		super(PublishedDialog, self).__init__(parent)
####		                                      _refactor_restoreSettings = True,
####		                                      app_id=self.__id__)
##
##		self.config_global = main_config.Config(self, app_id=self.__id__)
##
##		self.pageConfig = pageConfig
##		project = project or 'odd'
####		project = project or (self.qsettings().value('project') or 'odd')
##		if isinstance(project, basestring):
##			self.project = {'code': project}
##		else:
##			self.project = project
##
##		self.page_type = 'Asset'
##		self.currentEntity = None
##		self.setWindowTitle('Create Files & Folders')
##		self.setWindowIcon(qicons.filetypes.folders.folder_open_add.QIcon)
##
##		self.widget = self
##		#self.build()
##
##	def closeEvent(self, event):
##		self.hide()
##		print 'DONT DIE ON ME, ARGENTINA'
##		event.ignore()
##
##	@qtdb.dbg_info
##	def exec_(self):
##		super(PublishedDialog, self).exec_()
##		self.deleteLater()
####		def getChildren(widgets):
####			if not isinstance(widgets, list):
####				qtdb.monitor_qobject_lifetime(widgets, str(widgets))
####			else:
####				for w in widgets:
####					if isinstance(w, QtGui.QWidget):
####						qtdb.monitor_qobject_lifetime(w, str(w))
####						getChildren(w.children())
####					elif isinstance(w, QtCore.QObject):
####						qtdb.monitor_qobject_lifetime(w, str(w))
####		getChildren(self.children())
####
####		super(PublishedDialog, self).exec_()

##class PublishedWindow(PublishedWindow):
	def build(self):
		layout = QtGui.QHBoxLayout(self.widget)

		self._buildSidebar() # ads self.projectButton, self.assetList

		leftLayout = QtGui.QVBoxLayout(None)
		leftLayout.addWidget(self.projectButton)
		leftLayout.addWidget(self.assetList)
		self.assetList.setMinimumWidth(150)
		layout.addLayout(leftLayout)

		self.fileList = publishfile_page.standalone(self, None)
		layout.addWidget(self.fileList.widget)

		panel = QtGui.QLabel("""
<h3>Info about the stuff</h3>
<br>preproduction/Elias Assets/.../
<br>assets/02_movie01/model/props/BAR2
<br>qpublish_version: 11245
<br>maya_version: 2016
<br>hostname: knut
<br>pyblish_version: 1.2.3
<br>qshot_version: 3.0
<br>user: joju""")
		self.fileList.GUI.page_layout.mainSplitter_rightLayout\
		    .addWidget(panel)

		self.publishList = publishevent_page.standalone(self, None)
		# hacky ugliness 1
		self.fileList.GUI.page_layout.mainSplitter_rightLayout\
		    .addWidget(self.publishList.widget)
		self.fileList.GRID.CONTROLLER.\
		    signal_afterSelectionChanged_DATA.connect(lambda *x: self._onFileListClicked(*x))

		self.fileList.toolBar.filters_changed.connect(
		    lambda *x: self._onFileListFiltersChanged())



	def _buildSidebar(self):
		self.projectButton = projectmenu.ProjectMenuButton(self)
		if self.project:
			self.projectButton.setProject(self.project['code'])
			self.projectButton.setText(self.project.get('name', self.project['code']))
		self.projectButton.changed.connect(lambda prj: self.setProject(prj))

		self.assetList = xtreewidget.assetList(self.project.get('code'))
		self.assetList.setMaximumWidth(180)
		self.assetList.itemClicked.connect(lambda *x: self._onAssetListClicked(*x))


	def _onAssetListClicked(self, item, column):
		self.currentEntity = item.data(0,0)
		self.loadFileList([self.currentEntity])

	def _onFileListFiltersChanged(self):
		self.loadFileList([self.currentEntity])

	def _onFileListClicked(self, view, rowdata):
		self.publishList.load(rowdata)

	def _onPublishEventSelected(self, view, rowdata):
		print '_onPublishEventSelected'

	def loadFileList(self, entities):
		#self.fileList.load(entities[0])
		import qshot.entities.publishfile.page.publishfile_scratch as scratch
		reload(scratch)

		filters = self.projectFilesTab.toolBar.getFilters()
		files = scratch.load(parentEntity, **filters)

		self.projectFilesTab.GRID._afterLoad(files, emit_selection_changed=True,
		                                     caller='FileStructure Page.load')

		v = self.fileList.GRID.view()
		v.selectRows(0)
		#self.projectFilesTab.load(entities)

	def reloadFileLists(self):
		self.projectFilesTab.reloadShit()

	def selectedEntities(self):
		return self.projectFilesTab.content

	def setProject(self, projectname):
		if not isinstance(projectname, basestring):
			projectname = projectname['code']
		self.project, assets = xtreewidget.loadAssetList(self.assetList, projectname)
		self.settingsWrite()

	def settingsWrite(self):
		qsettings = super(PublishedWindow, self).settingsWrite()
		qsettings.setValue('project', self.project['code'])
		self.config_global.save_widgets(qsettings)
		self.config_global.save_grids(qsettings)
		self.assetList.saveSettings(qsettings)

##	def restoreSettings(self):
##		qsettings = super(PublishedWindow, self).restoreSettings()
##		if not self.project:
##			if qsettings.value('project'):
##				self.setProject(qsettings.value('project'))


"""
layout w splitters

	def build(self):
		self.widget = QtGui.QWidget(self)
		self.setCentralWidget(self.widget)
		layout = QtGui.QHBoxLayout(self.widget)

		self._buildSidebar() # ads self.projectButton, self.assetList

		self.mainFileList = publishfile_page.standalone(self, None)
		self.childFileList = publishfile_page.standalone(self, None)
		self.publishList = publishevent_page.standalone(self, None)

		panel = QtGui.QLabel('BOING')

		# LAYOUT ---------------------------------------------------------------

		leftLayout = QtGui.QVBoxLayout(None)
		leftLayout.addWidget(self.projectButton)
		leftLayout.addWidget(self.assetList)
		self.assetList.setMinimumWidth(150)
		layout.addLayout(leftLayout)

		splitter1 = stateful.StatefulSplitter(self, 'PublishedWindow-splitter1')
		splitter1.setOrientation(Qt.Horizontal)
		layout.addWidget(splitter1)

		splitter2 = stateful.StatefulSplitter(self, 'PublishedWindow-splitter2')
		splitter2.setOrientation(Qt.Vertical)
		splitter1.addWidget(splitter2)
		splitter1.addWidget(self.publishList.widget)

		splitter2.addWidget(self.mainFileList.widget)
		splitter2.addWidget(self.childFileList.widget

		self.mainFileList.GRID.CONTROLLER.\
		    signal_afterSelectionChanged_DATA.connect(lambda *x: self._onFileListClicked(*x))

		self.mainFileList.toolBar.filters_changed.connect(
		    lambda *x: self._onFileListFiltersChanged())
"""


SINGLETON_WIDGETS = {}

def gui(class_, parent=None, run=True, *args, **kwargs):
	name = str(class_)
	if name in SINGLETON_WIDGETS:
		SINGLETON_WIDGETS[name].show()
		return SINGLETON_WIDGETS[name]

	if 'maya' in sys.executable and parent is None:
		from qshot.qt import mayaWindow
		parent = mayaWindow()
	if run:
		app = QtGui.QApplication([])


	def _trackObjects(window):
		def getChildren(widgets):
			if not isinstance(widgets, list):
				qtdb.monitor_qobject_lifetime(widgets, str(widgets))
			else:
				for w in widgets:
					if isinstance(w, QtGui.QWidget):
						qtdb.monitor_qobject_lifetime(w, str(w))
						getChildren(w.children())
					elif isinstance(w, QtCore.QObject):
						qtdb.monitor_qobject_lifetime(w, str(w))

		getChildren(window.children())

	@qtdb.dbg_info
	def launch(class_, *args):
		window = class_(*args)
		_trackObjects(window.widget)

		if qshot.STANDALONE:
			import qshot.qt.darkscheme as dar
			dar.applyScheme(window.widget)
		window.show()
		return window

	window = launch(PublishedWindow, None, None)
	SINGLETON_WIDGETS[name] = window
	if run:
		app.exec_()
	else:
		return window

##	import weakref
##	window = weakref.proxy(PublishedWindow(None, None))
##	window.exec_()
##	wrapper = qtdb.dbg_info(window.exec_)
##	window = wrapper(None, None)
##	_trackObjects(window)
##
##	import qshot.qt.darkscheme as dar
##	dar.applyScheme(window.widget)
##	window.exec_()
	#garbageCheck.teardown()

##	if run:
##		#app.goddamnWidget = window
##		app.exec_()
##		print 'CLOSE APP'
##		sys.exit(0)
##	else:
##		return window


if __name__=='__main__':
	app = QtGui.QApplication([])
	window1 = gui(None, True)
	window2 = gui(None, True)
	window3 = gui(None, True)
	sys.exit(app.exec_())