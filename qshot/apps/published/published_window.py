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
import qshot.qt.window
import qshot.qt.projexui.xtreewidget as xtreewidget
import qshot.entities.publishevent.page.publishevent_page as publishevent_page
import qshot.entities.publishfile.page.publishfile_page as publishfile_page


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
		self.setWindowTitle('Create Files & Folders')
		self.setWindowIcon(qicons.filetypes.folders.folder_open_add.QIcon)
		self.build()


	def build(self):
		self.widget = QtGui.QWidget(self)
		self.setCentralWidget(self.widget)
		layout = QtGui.QHBoxLayout(self.widget)

		self._buildSidebar() # ads self.projectButton, self.assetList

		leftLayout = QtGui.QVBoxLayout(None)
		leftLayout.addWidget(self.projectButton)
		leftLayout.addWidget(self.assetList)
		self.assetList.setMinimumWidth(150)
		layout.addLayout(leftLayout)

		self.fileList = publishfile_page.standalone(self, None)
		layout.addWidget(self.fileList.widget)

		self.publishList = publishevent_page.standalone(self, None)
		# hacky ugliness 1
		self.fileList.GUI.page_layout.mainSplitter_rightLayout\
		    .addWidget(self.publishList.widget)
		self.fileList.GRID.CONTROLLER.\
		    signal_afterSelectionChanged_DATA.connect(lambda *x: self._onFileListClicked(*x))

		"""
		layout.addWidget(self.publishList.widget)

		self.publishList.GRID.CONTROLLER.\
		    signal_afterSelectionChanged_DATA.connect(self._onPublishEventSelected)

		# hacky ugliness 1
		self.publishList.GUI.page_layout.mainSplitter_rightLayout\
		    .addWidget(self.fileList.widget)
		"""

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
		entity = item.data(0,0)
		self.loadFileList([entity])

	def _onFileListClicked(self, view, rowdata):
		self.publishList.load(rowdata)

	def _onPublishEventSelected(self, view, rowdata):
		print '_onPublishEventSelected'

	def loadFileList(self, entities):
		self.fileList.load(entities[0])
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


##class PublishList(xtreewidget.XTreeWidget):
##	def __init__(self, parent):
##		header = QtGui.QTreeWidgetItem(['',"Name"])
##		widget.setHeaderItem(header)

def gui(run=False):
	if run:
		app = QtGui.QApplication([])

##	from qshot.gui.main_config import Config
##	pageConfig = {'app_id': ('qScripts', 'qShot_2.2.3'),
##	               'auto_load': True,
##	               'classes2': {},
##	               'config_global': {},
####	               'project': {u'code': u'solan2',
####	                           u'id': 409,
####	                           u'name': u'Solan og Ludvig 2',
####	                           u'project_type': u'Feature Film',
####	                           u'status': u'Active'},
##	               'projectname': u'solan2',
##	               'viewLayout_box': False,
##	               'viewLayout_card': False}
	stupidHack = PublishedWindow(None, None)#, pageConfig)
	stupidHack.resize(1800, 750)

	import qshot.qt.darkscheme as dar
	dar.applyScheme(stupidHack)

	stupidHack.show()

	if run:
		app.goddamnWidget = stupidHack
		sys.exit(app.exec_())
	else:
		return stupidHack

if __name__=='__main__':
	gui(True)