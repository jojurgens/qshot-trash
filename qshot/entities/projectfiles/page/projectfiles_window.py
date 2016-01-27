import projectfiles_tab  
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.qt.window
import qshot.qt.projexui.xtreewidget as xtreewidget 
 

class ProjectFilesWindow(qshot.qt.window.MainWindow):

	def __init__(self, parent, pageConfig, project=None):
		super(ProjectFilesWindow, self).__init__(parent, 
		                                         _refactor_restoreSettings = True,
		                                         app_id=['qshot','ProjectFilesWindow'])
		self.pageConfig = pageConfig
		project = project or self.qsettings().value('project')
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
		
		self.projectButton = projectmenu.ProjectMenuButton(self)
		if self.project:
			self.projectButton.setProject(self.project['code'])
			self.projectButton.setText(self.project.get('name', self.project['code']))
		self.projectButton.changed.connect(lambda prj: self.setProject(prj))

		self.assetList = xtreewidget.assetList(self.project.get('code'))
		self.assetList.setMaximumWidth(180)
		self.assetList.itemClicked.connect(lambda *x: self.onListClicked(*x))

		leftLayout = QtGui.QVBoxLayout(None)
		leftLayout.addWidget(self.projectButton)
		leftLayout.addWidget(self.assetList)
		layout.addLayout(leftLayout)

		self.projectFilesTab = \
	        projectfiles_tab.SmCutsTab(self, self.pageConfig, 'qtake')
		self.projectFilesTab.content.HACKSHIT_EntityTabWidget_Page = self
		layout.addWidget(self.projectFilesTab)

	def onListClicked(self, item, column):
		entity = item.data(0,0)
		self.loadSubTab([entity])
		
	def loadSubTab(self, entities):
		self.projectFilesTab.load(entities)

	def reloadSubtabs(self):
		self.projectFilesTab.reloadShit()				

	def selectedEntities(self):
		return self.projectFilesTab.content

	def setProject(self, projectname):
		if not isinstance(projectname, basestring):
			projectname = projectname['code']
		self.project, assets = xtreewidget.loadAssetList(self.assetList, projectname)

	def settingsWrite(self):	
		qsettings = super(ProjectFilesWindow, self).settingsWrite()
		qsettings.setValue('project', self.project['code'])

##	def restoreSettings(self):
##		qsettings = super(ProjectFilesWindow, self).restoreSettings()	
##		if not self.project:
##			if qsettings.value('project'):
##				self.setProject(qsettings.value('project'))
			

def _demo():
	pageConfig = {'app_id': ('qScripts', 'qShot_2.2.3'),
	               'auto_load': True,
	               'classes2': {},
	               'config_global': {},
	               'project': {u'code': u'solan2',
	                           u'id': 409,
	                           u'name': u'Solan og Ludvig 2',
	                           u'project_type': u'Feature Film',
	                           u'status': u'Active'},
	               'projectname': u'solan2',
	               'viewLayout_box': False,
	               'viewLayout_card': False}
	stupidHack = ProjectFilesWindow(None, pageConfig, 'elias')
	stupidHack.resize(1200, 750)

	import qshot.qt.darkscheme as dar
	dar.applyScheme(stupidHack)

	stupidHack.show()	
	return stupidHack
	
if __name__=='__main__':
	app = QtGui.QApplication([])
	_demo()
	app.exec_()