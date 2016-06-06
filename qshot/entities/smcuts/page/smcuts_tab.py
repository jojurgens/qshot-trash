import os
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.entity_tabs

class SmCutsTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'SmCutsTab'

	def __init__(self, parent, config_page, _WIDGETNAMEX2=''):
		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/LinkedTakesTab'
		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(SmCutsTab, self).__init__(parent, 'SmCuts', config_page,
		                                initialView='gridView',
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

		self.fileTab.addTab(audioPanel, '  Audio  ')
		self.fileTab.addTab(self.xsheetFileView, '  X-Sheet  ')

		#self.addWidget(self.content.widget)
		self.addWidget(fileTabParent)

	def load(self, selectedEntities):
		assert selectedEntities[0]['entity_type'] == 'Sequence'
		projectname,seqname = (selectedEntities[0]['projectname'],
		                   selectedEntities[0]['code'])
		self.content.loadManager.load(projectname, seqname)

		# bug 2015-03-06 show correct projectdir from db
		self.audioFileView.setRoot(CONFIG.FEATURE+'%s/editorial/sequences/%s/audio/shots' % (projectname,seqname))
		self.xsheetFileView.setRoot(CONFIG.FEATURE+'%s/footage/%s/xsheets/xsheet_%s.dgn' % (projectname,seqname,seqname))
		self.content.toolBar.PROJECTNAME = projectname
		self.content.toolBar.SEQNAME = seqname





class XsheetFileView(QtGui.QTreeView):
	def __init__(self, parent):
		assert parent is not None
		super(XsheetFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)
		self.setContentsMargins(0,10,0,0) # ltrb


	def setRoot(self, path):
		if not os.path.exists(path):
			path = 'G:/hakkebakke/footage'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)


class AudioFileView(QtGui.QTreeView):
	def __init__(self, parenr):
		assert parent is not None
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
	qapp = QtGui.QApplication([])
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
	qapp.exec_()