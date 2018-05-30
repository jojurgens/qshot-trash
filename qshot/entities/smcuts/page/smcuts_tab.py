import os, sys
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.tabs.tabpanel as tabpanel
import audioplay as audioplay


class SmCutsTab(tabpanel.PagePanel):
	_widget_namex = 'SmCutsTab'

##	def __init__(self, parent, config_page, _WIDGETNAMEX2='', APPX=None):
##		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/SmCutsTab'
##		self.appx = qshot.core.connect_to_app2(self, APPX, 'SmCutsTab')
##
##		#import qshot.entities.asset.page.linked_assets_toolbar as module
##		super(SmCutsTab, self).__init__(parent, self.appx, 'SmCuts', config_page,
##		                                initialView='gridView')

##	def __init__(self, parent, app,
##	             trf_pageType,
##	             trf_parentPage,
##	             trf_objectName = '',
##	             trf_initialView = 'boxView',
##	             trf_defaultGrouping = None,
##	             trf_sortBy = '',
##	             trf_tabConfig=None,
##	             trf_gridConfig=None,
##	             lazy = False):
	def __init__(self, *args, **kwargs):
		tabpanel.PagePanel.__init__(self, *args, **kwargs)
		fileTabParent = QtGui.QWidget(self)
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

		audioPanel = QtGui.QWidget(self)
		audioLayout = QtGui.QVBoxLayout(audioPanel)
		audioPanel.setContentsMargins(0,6,6,0)
		audioLayout.setMargin(0)
		self.audioFileView = AudioFileView(self)
		try:
			audioButton = audioplay.PlayAudioButton()
		except:
			audioButton = QtGui.QPushButton('')
			audioButton.hide()
		#audioButton.setAudio(CONFIG.FEATURE+'solan2/editorial/sequences/q349.8/audio/shots/q349.8_s001.0_v001__0000-0073__00-10.wav')
		self.audioFileView.audioButton = audioButton
		audioLayout.addWidget(self.audioFileView)
		audioLayout.addWidget(audioButton)

		self.xsheetFileView = XsheetFileView(self)

		self.fileTab.addTab(audioPanel, '  Audio  ')
		self.fileTab.addTab(self.xsheetFileView, '  X-Sheet  ')

		#self.addWidget(self.content.widget)
		self.addWidget(fileTabParent)

	def load(self, selectedEntities):
		assert selectedEntities[0]['entity_type'] == 'Sequence'
		projectname,seqname = (selectedEntities[0]['project']['code'],
		                       selectedEntities[0]['code'])
		self.content.loadManager.loadManagerLoad(projectname, seqname)

		# bug 2015-03-06 show correct projectdir from db
		if self.content.ENTITY_LIST2:
			self.audioFileView.setRoot(self.content.ENTITY_LIST2[0]['audio_shot'].parent)
			self.xsheetFileView.setRoot('G:/%s/footage/%s/xsheets/xsheet_%s.dgn' % (projectname,seqname,seqname))
		else:
			self.audioFileView.setRoot('')
			self.xsheetFileView.setRoot('')
		self.content.toolBar.PROJECTNAME = projectname
		self.content.toolBar.SEQNAME = seqname
		self.content.toolBar.seqNameLabel.setText(seqname)

	def _cleanup(self):
		"""Hide some gui stuff when running in new standalone mode. This is called by app"""
		self.fileTab.removeTab(1)
		tb = self.content.toolBar
		tb.buttons['create_xsheets'].setVisible(False)
		tb.buttons['open_xsheetdir'].setVisible(False)




class XsheetFileView(QtGui.QTreeView):
	def __init__(self, parent):
		assert parent is not None
		super(XsheetFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)
		self.setContentsMargins(0,10,0,0) # ltrb


	def setRoot(self, path):
		if not path or not os.path.exists(path):
			path = 'G:/solan3/footage'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)


class AudioFileView(QtGui.QTreeView):
	def __init__(self, parent):
		assert parent is not None
		super(AudioFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)

	def setRoot(self, path):
		if not path or not os.path.exists(path):
			path = 'G:/solan3/editorial/sequences'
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
##	window = QWavWindow()
##	darkscheme.applyScheme(window)
##	window.resize(1100, 600)
##	window.show()
##	splashscreen.hide()
##	window.gui.load('hakkebakke', 'q003.0')
##	qapp.exec_()