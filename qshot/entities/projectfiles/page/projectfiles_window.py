# ------------------------------------------------------------------------------
if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import projectfiles_tab 
import qshot 
from qshot.qt import QtGui, QtCore, Qt, mayaWindow
import qshot.qt.darkscheme as dar
import qshot.icons2 as qicons
import qshot.qt.projexui.xtreewidget as xtreewidget 


class StupidHack(QtGui.QMainWindow):

	def __init__(self, parent, pageConfig, entity_type='', projectname='knutsen'):
		super(StupidHack, self).__init__(parent)
		self.pageConfig = pageConfig
		self.projectname = projectname
		self.page_type = entity_type
		self.setWindowTitle('Create Files & Folders')
		self.setWindowIcon(qicons.filetypes.folders.folder_open_add.QIcon)
		self.build()

	def build(self):
		self.widget = QtGui.QWidget(self)
		self.setCentralWidget(self.widget)
		layout = QtGui.QHBoxLayout(self.widget)

		self.assetList = xtreewidget.assetList(self.projectname)
		self.assetList.setMaximumWidth(180)
		self.assetList.itemClicked.connect(lambda *x: self.onListClicked(*x))
		layout.addWidget(self.assetList)

		self.projectFilesTab = \
	        projectfiles_tab.SmCutsTab(self, self.pageConfig, 'qtake')
		self.projectFilesTab.content.HACKSHIT_EntityTabWidget_Page = self
		layout.addWidget(self.projectFilesTab)
		dar.applyScheme(self)

	def onListClicked(self, item, column):
		entity = item.data(0,0).copy()
		entity.update({
	        'projectname': 'knutsen',
	        'entity_type': 'Asset'
	    })
		self.loadSubTab([entity])

	def loadSubTab(self, entities):
		self.projectFilesTab.load(entities)

	def reloadSubtabs(self):
		self.projectFilesTab.reloadShit()				

	def selectedEntities(self):
		return self.projectFilesTab.content.selectedEntities()


def _demo(parent, entity_type, projectname):
	import qshot.qt.darkscheme as dar
	pageConfig = {'app_id': ('qScripts', 'qShot_2.2.3'),
		          'auto_load': True,
		          'classes2': {},
		          'config_global': {'app_id': ('qScripts', 'qShot_2.2.3'),
		                            'app_id_REFACTOR_2015': ('qScripts', 'qShot_2.2.3')},
		          'project': {u'code': u'solan2',
		                      u'id': 409,
		                      u'name': u'Solan og Ludvig 2',
		                      u'project_type': u'Feature Film',
		                      u'status': u'Active'},
		          'projectname': u'solan2',
		          'viewLayout_box': False,
		          'viewLayout_card': False}
	stupidHack = StupidHack(parent, pageConfig, entity_type, projectname)
	stupidHack.resize(1200, 750)
	dar.applyScheme(stupidHack)

##	stupidHack.loadSubTab([{'code': u'ludvigsen',
##		                    'entity_type': 'Asset',
##		                    'id': 4215,
##		                    'projectname': u'knutsen'}])
	return stupidHack

def loadWindow(entity_type, projectname):
	if qshot.EXECUTABLE == 'maya':
		window = _demo(mayaWindow(), entity_type, projectname)
		import qshot.configg.colors.dark as dark
		stylesheet = dark.default_stylesheet()
		window.setStyleSheet(stylesheet)
		window.show()
		return window
	else:
		app = QtGui.QApplication([])
		import qshot.qt.darkscheme as dar
		gui = _demo(None, entity_type, projectname)
		dar.applyScheme(gui)
		gui.show()
		app.exec_()

if __name__=='__main__':
	loadWindow('Asset', 'knutsen')
