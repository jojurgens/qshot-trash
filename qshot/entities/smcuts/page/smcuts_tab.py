import os, sys
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.entity_tabs
import qshot.gui.widgets as qswidgets
import _qshot_core as core
import qshot.application
from qshot._config._default_projects import default_projects as _default_projects



class SmCutsTab(qshot.gui.pages.entity_tabs.EntityTab):
	_widget_namex = 'SmCutsTab'

	def __init__(self, parent, config_page, _WIDGETNAMEX2='', MEGA=None):
		self._WIDGETNAMEX = _WIDGETNAMEX2 or parent._WIDGETNAMEX + '/SmCutsTab'
		self.APP = MEGA

		#import qshot.entities.asset.page.linked_assets_toolbar as module
		super(SmCutsTab, self).__init__(parent, 'SmCuts', config_page,
		                                initialView='gridView',
		                                MEGA = MEGA)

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

	def load(self, projectname, seqname):
		self.content.load(projectname, seqname)
		# bug 2015-03-06 show correct projectdir from db
		self.audioFileView.setRoot(CONFIG.FEATURE+'%s/editorial/sequences/%s/audio/shots' % (projectname,seqname))
		self.xsheetFileView.setRoot(CONFIG.FEATURE+'%s/footage/%s/xsheets/xsheet_%s.dgn' % (projectname,seqname,seqname))
		self.content.toolBar.PROJECTNAME = projectname
		self.content.toolBar.SEQNAME = seqname

	def _cleanup(self):
		"""Hide some gui stuff when running in new standalone mode. This is called by app"""
		self.fileTab.removeTab(1)
		tb = self.content.toolBar
		tb.buttons['create_xsheets'].setVisible(False)
		tb.buttons['open_xsheetdir'].setVisible(False)


class SideBar(QtGui.QWidget):
	projectSelected = QtCore.Signal(object)
	sequenceSelected = QtCore.Signal(list)
	def __init__(self, parent, app):
		super(SideBar, self).__init__(parent)
		self.APP = app
		lay = QtGui.QVBoxLayout(self)

		from qshot._config._default_projects import default_projects
		self.seqlist = qswidgets.ProjectMenu_SeqList(self, default_projects['olsenbanden_2016'])
		self.seqlist.projectSelected.connect(
		    lambda x: self.projectSelected.emit(x))
		self.seqlist.sequenceSelected.connect(
		    lambda x: self.sequenceSelected.emit(x))
##		import qshot.gui.widgets.projectmenu as prjmenu
##		self.projectButton = prjmenu.ProjectMenuButton(self)
##		self.projectButton.setMinimumWidth(150)
##		self.projectButton.setText('Select Project')
##		self.projectButton.setProject(_default_projects['hakkebakke'])
		lay.addWidget(self.seqlist)

##		import qshot.gui.pages.sidebar_seqlist as seqlist
##		widget = seqlist.SeqListWidget(None, config_page={'projectname': 'hakkebakke',
##		                                                  'page_type':'Sequence'})
##		lay.addWidget(widget)




class XsheetFileView(QtGui.QTreeView):
	def __init__(self, parent=None):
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

class QWavWindow(QtGui.QMainWindow):
	def __init__(self, parent=None, app=None):
		super(QWavWindow, self).__init__(parent)
		self.setWindowTitle('QWaw')
		self.APP = app

		widget = QtGui.QWidget(self)
		self.setCentralWidget(widget)
		lay = QtGui.QHBoxLayout(widget)
		self.sidebar = SideBar(self, self.APP)
		self.sidebar.setMaximumWidth(250)
		self.sidebar.sequenceSelected.connect(
		    lambda x: self.load('', x[0]))
		lay.addWidget(self.sidebar)

		#self.APP.window = self

		from qshot.gui.main_config import Config
		self.config_global = Config(self, APP=self.APP)

		self.page_config = {'app_id': self.APP.__id__,
		                    'auto_load': True,
		                    'classes2': {},
		                    'config_global': self.config_global,
		                    'project': _default_projects['olsenbanden_2016'],
		                    'projectname': u'olsenbanden_2016',
		                    'viewLayout_box': False,
		                    'viewLayout_card': False}
		self.gui = SmCutsTab(None, self.page_config, 'qwav', MEGA=self.APP)
		self.gui._cleanup()
		lay.addWidget(self.gui)
		self.gui.APP = self.APP # hack

	def load(self, project, sequence):
		if not project:
			project = self.sidebar.seqlist.projectButton.project()
		self.gui.load(project['code'], sequence['code']) # ugly, fix later



class QWav(qshot.application.QshotApp):
	__id__ = ('qScripts','QWav_%s%s' \
	          % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	def build_gui(self):
		self.window = QWavWindow(None, self)
		self.window.resize(1100, 600)


if __name__=='__main__':
	splashscreen  = core.show_splashscreen('qshot_conform.jpg')
	app = QWav([])
	app.exec_(splashscreen=splashscreen)
##	window = QWavWindow()
##	darkscheme.applyScheme(window)
##	window.resize(1100, 600)
##	window.show()
##	splashscreen.hide()
##	window.gui.load('hakkebakke', 'q003.0')
##	qapp.exec_()