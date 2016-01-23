import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.entity_tabs

class SmCutsTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'ProjectFilesTab'

	def __init__(self, parent, config_page, _WIDGETNAMEX2=''):
		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/LinkedTakesTab'
		super(SmCutsTab, self).__init__(parent, 'ProjectFiles', config_page,
		                                initialView='gridView',
		                                grouping_NEW_CONFIG = 'step',
		                                toolbar_module = None)

		fileTabParent = QtGui.QWidget()
		fileTabParentLayout = QtGui.QVBoxLayout(fileTabParent)
		self.fileTab = QtGui.QTabWidget(self)
		self.fileTab.setDocumentMode(False)

		styleshit = """
        QTabWidget::pane { }
         QTabBar::tab {}
         QTabBar::tab:selected, QTabBar::tab:hover {}"""

		self.fileTab.setStyleSheet(styleshit)

		fileTabParentLayout.addWidget(self.fileTab)
		#self.sub_panel.setRoot(CONFIG.FEATURE+'solan2/editorial/sequences/q349.8/audio/shots')

		explorerPanel = QtGui.QWidget(self)
		audioLayout = QtGui.QVBoxLayout(explorerPanel)
		explorerPanel.setContentsMargins(0,6,6,0)
		audioLayout.setMargin(0)
		self.audioFileView = AudioFileView(self)
		audioLayout.addWidget(self.audioFileView)

		self.fileTab.addTab(explorerPanel, '  Explore  ')
		self.addWidget(fileTabParent)


	def load(self, assets):
		paths = self.content.load(assets)
		# bug 2015-03-06 show correct projectdir from db
		if paths:
			ppaths = sorted([x['code'] for x in paths])
			self.audioFileView.setRoot(ppaths[0])



class AudioFileView(QtGui.QTreeView):
	def __init__(self, parent=None):
		super(AudioFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)

	def setRoot(self, path):
		if not os.path.exists(path):
			path = path.replace('/shots','')
		if not os.path.exists(path):
			path = 'G:/hakkebakke/editorial/sequences'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)

	def selectionChanged(self, *x):
		super(AudioFileView, self).selectionChanged(*x)
		files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
		files = sorted(set(files))
		if files:
			self.audioButton.setAudio(files[0], False)
		else:
			self.audioButton.setAudio(None, False)


	def mouseDoubleClickEvent(self, event):
		super(AudioFileView, self).mouseDoubleClickEvent(event)
		files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
		files = sorted(set(files))
		self.audioButton.setAudio(files[0], True)


if __name__=='__main__':
	app = QtGui.QApplication([])
	page_config = {'app_id': ('qScripts', 'qShot_2.2.3'),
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
	widget = SmCutsTab(None, page_config, 'qtake')
	widget.load('q002.0')
	widget.show()
	app.exec_()