import sys
import qshot
qshot.QWAV_HACK = True
import _qshot_core as core
import qshot.application
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
from qshot.gui.main_config import Config as GuiConfig
import qshot.config as CONFIG
import qshot.gui.widgets as qswidgets
import qshot.entities.smcuts.page.smcuts_tab as smcuts
from qshot._config._default_projects import default_projects as _default_projects



class QWav(qshot.application.QshotApp):
	__id__ = ('qScripts','QWav_%s%s' \
	          % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	def build_gui(self):
		self.window = QWavWindow(None, self)
		self.window.resize(1100, 600)

	def export_audio(self, project, sequence, shots):
		print 'export_audio', x
		self.setBusyCursor()
		import qshot.programs.dragon.actions as dractions
		dractions.ExportAudio(self)
		self.setCursor(Qt.ArrowCursor)

	def open_audiodir(self, args):
		print 'open_audiodir', x

	def create_xsheets(self, args):
		print 'create_xsheets', x

	def open_xsheet_dir(self, args):
		print 'open_xsheet_dir', x


class QWavWindow(QtGui.QMainWindow):
	def __init__(self, parent=None, app=None):
		super(QWavWindow, self).__init__(parent)
		self.setWindowTitle('QWaw')
		self.setWindowIcon(qicons.qshot.audio_error.QIcon)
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

		self.config_global = GuiConfig(self, APP=self.APP)

		self.page_config = {'app_id': self.APP.__id__,
		                    'auto_load': True,
		                    'classes2': {},
		                    'config_global': self.config_global,
		                    'project': _default_projects['olsenbanden_2016'],
		                    'projectname': u'olsenbanden_2016',
		                    'viewLayout_box': False,
		                    'viewLayout_card': False}

		self.cutlistPanel = smcuts.SmCutsTab(widget, self.page_config, 'qwav', MEGA=self.APP)
		self.cutlistPanel._cleanup()
		self.cutlistPanel.content.widget.signal_command.connect(
		    lambda x: self.execute_command(x))
		lay.addWidget(self.cutlistPanel)
		self.cutlistPanel.APP = self.APP # hack

		# add stuff to original smcuts toolbar gui
		self.cutlist = self.cutlistPanel.content
		import qshot.lib.debug
		wingButton = qshot.lib.debug.build_wing_button(self.cutlist.toolBar)
		self.cutlist.toolBar.addWidget(wingButton)

		reloadButton = qshot.lib.debug.build_reload_button(self.cutlist.toolBar)
		self.cutlist.toolBar.addWidget(reloadButton)

		self.WIDGETS = [widget,lay,wingButton,reloadButton]

	def load(self, project, sequence):
		if not project:
			project = self.sidebar.seqlist.projectButton.project()
		self.cutlistPanel.load(project['code'], sequence['code']) # ugly, fix later

	def execute_command(self, args):
		import qshot.apps.qwav.scratch as scratch
		reload(scratch)
		scratch.execute_command(self, args)

	def project(self):
		return self.sidebar.seqlist.project()

	def sequence(self):
		seqs = self.sidebar.seqlist.seqlist.selected_entities()
		return seqs[0] if seqs else  None

	def shots(self):
		return self.cutlistPanel.content.selectedEntities()


class SideBar(QtGui.QWidget):
	projectSelected = QtCore.Signal(object)
	sequenceSelected = QtCore.Signal(list)
	def __init__(self, parent, app):
		assert parent is not None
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
			path = 'N:/elias/editorial/sequences'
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
	app = QWav([])
	app.exec_()