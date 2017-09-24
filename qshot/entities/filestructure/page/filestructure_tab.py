import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.entity_tabs

class SmCutsTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'ProjectFilesTab'

	def __init__(self, parent, APPX, config_page, _WIDGETNAMEX2=''):
		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/LinkedTakesTab'
		super(SmCutsTab, self).__init__(parent, APPX, 'FileStructure', config_page,
		                                initialView='gridView',
		                                defaultGrouping = 'step',
		                                toolbar_module = None)
		self.currentlyLoadedShit = None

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
		#self.sub_panel.setRoot(CONFIG.FEA TURE+'solan2/editorial/sequences/q349.8/audio/shots')

		explorerPanel = QtGui.QWidget(self)
		audioLayout = QtGui.QVBoxLayout(explorerPanel)
		explorerPanel.setContentsMargins(0,6,6,0)
		audioLayout.setMargin(0)
		self.audioFileView = AudioFileView(self)
		audioLayout.addWidget(self.audioFileView)

		self.fileTab.addTab(explorerPanel, '  Explore  ')
		self.addWidget(fileTabParent)


	def load(self, assets):
		self.currentlyLoadedShit = assets
		asses = [{'id':x['id'],'entity_type':x['entity_type'],'code':x['code'],
		          'projectname': x['projectname']} for x in assets]
		paths = self.content.load(asses)
		# bug 2015-03-06 show correct projectdir from db
		if paths:
			ppaths = sorted([x['code'] for x in paths])
			self.audioFileView.setRoot(ppaths[0])

	def reloadShit(self):
		self.load(self.content._parentPageAssets_hackBang)



class AudioFileView(QtGui.QTreeView):
	def __init__(self, parent):
		assert parent is not None
		super(AudioFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)

	def setRoot(self, path):
		if not os.path.exists(path):
			if 'asset' in path:
				path = path.split('asset')[0] + '/asset'
			else:
				path = path.split('footage')[0] + '/footage'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)

	@qshot.catch_errors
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