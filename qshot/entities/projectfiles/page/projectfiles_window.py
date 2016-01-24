import projectfiles_tab  
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.darkscheme as dar
import qshot.icons2 as qicons


if __name__=='__main__':
	class StupidHack(QtGui.QMainWindow):

		def __init__(self, parent, pageConfig):
			super(StupidHack, self).__init__(parent)
			self.pageConfig = pageConfig
			self.setWindowTitle('Create Files & Folders')
			self.setWindowIcon(qicons.filetypes.folders.folder_open_add.QIcon)
			self.build()
			
		def build(self):
			self.projectFilesTab = \
			    projectfiles_tab.SmCutsTab(self, self.pageConfig, 'qtake')
			self.projectFilesTab.content.HACKSHIT_EntityTabWidget_Page = self
			self.setCentralWidget(self.projectFilesTab)
			dar.applyScheme(self)
			
		def loadSubTab(self, entities):
			self.projectFilesTab.load(entities)

		#def reloadSubtabs(self):
		#	self.projectFilesTab.load(self.entities_HACK)				

		def selectedEntities(self):
			return self.projectFilesTab.content
			
if __name__=='__main__':
	app = QtGui.QApplication([])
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
	stupidHack = StupidHack(None, pageConfig)
	stupidHack.resize(1000, 800)
	stupidHack.show()

	stupidHack.loadSubTab([{'code': u'ludvigsen',
	                        'entity_type': 'Asset',
	                        'id': 4215,
	                        'projectname': u'knutsen'}])
	app.exec_()