import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.entity_tabs

class SmCutsTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'SmCutsTab'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(SmCutsTab, self).__init__(parent, 'SmCuts', config_page,
		                                      initialView='gridView',
		                                      toolbar_module = None)

		fileTabParent = QtGui.QWidget()
		fileTabParentLayout = QtGui.QVBoxLayout(fileTabParent)
		self.fileTab = QtGui.QTabWidget(self)
		self.fileTab.setDocumentMode(True)
		fileTabParentLayout.addWidget(self.fileTab)
		#self.sub_panel.setRoot(CONFIG.FEATURE+'solan2/editorial/sequences/q349.8/audio/shots')

		audioPanel = QtGui.QWidget(self)
		audioLayout = QtGui.QVBoxLayout(audioPanel)
		audioPanel.setContentsMargins(0,6,6,0)
		audioLayout.setMargin(0)
		self.audioFileView = AudioFileView(self)
		import qshot.qt.phonon as phonon
		audioButton = phonon.PlayAudioButton()
		#audioButton.setAudio(CONFIG.FEATURE+'solan2/editorial/sequences/q349.8/audio/shots/q349.8_s001.0_v001__0000-0073__00-10.wav')
		self.audioFileView.audioButton = audioButton
		audioLayout.addWidget(self.audioFileView)
		audioLayout.addWidget(audioButton)

		self.xsheetFileView = XsheetFileView(self)

		self.fileTab.addTab(audioPanel, 'Audio')
		self.fileTab.addTab(self.xsheetFileView, 'X-Sheet')


		#self.sub_panel.audioButton = self.audioButton
		#self.sub_panel.setContentsMargins(35,35,35,35)

		#self.addWidget(self.content.widget)
		self.addWidget(fileTabParent)

	def load(self, seqname):
		self.content.load('solan2', seqname)
		self.audioFileView.setRoot(CONFIG.FEATURE+'solan2/editorial/sequences/%s/audio/shots' % seqname)
		self.xsheetFileView.setRoot(CONFIG.FEATURE+'solan2/footage/%s/xsheets/xsheet_%s.dgn' % (seqname,seqname))
		self.content.toolBar.PROJECTNAME = 'solan2'
		self.content.toolBar.SEQNAME = seqname





class XsheetFileView(QtGui.QTreeView):
	def __init__(self, parent=None):
		super(XsheetFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)

	def setRoot(self, path):
		if not os.path.exists(path):
			path = CONFIG.FEATURE +  r'solan2/footage'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)


class AudioFileView(QtGui.QTreeView):
	def __init__(self, parent=None):
		super(AudioFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)

	def setRoot(self, path):
		if not os.path.exists(path):
			path = CONFIG.FEATURE +  r'solan2/editorial/sequences'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)

	def selectionChanged(self, *x):
		super(AudioFileView, self).selectionChanged(*x)
		files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
		files = sorted(set(files))
		self.audioButton.setAudio(files[0], False)

	def mouseDoubleClickEvent(self, event):
		super(AudioFileView, self).mouseDoubleClickEvent(event)
		files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
		files = sorted(set(files))
		self.audioButton.setAudio(files[0], True)