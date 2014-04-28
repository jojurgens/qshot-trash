import sys, time
import fnmatch
from qtlib.window2 import MainWindow
import qtlib.icons as qicons
from completerCombo import CompleterCombo, ITEMS

from qshot.qt import QtCore, QtGui
from qshot.qt.QtCore import Qt
from qshot.qt.QtGui import QFormLayout

PROJECTS = ['bagsy_intro', 'coop_handlevogn', 'knerten_03', 'mills_party',
            'pelle2', 'rema_lyricvideo', 'solan', 'stay_app', 'zooTV']


class _ImportThread(QtCore.QThread):
	sg_model = None
	done = QtCore.pyqtSignal(list)

	def run(self):
		if self.sg_model is None:
			tm = time.time()
			import qshot.programs.shotgun_model as sg_model
			self.sg_model = sg_model
			sg_model2.Entity.shotgun # autoconnects to shotgun
			print '_ImportThread: Loaded Shotgun in in %s seconds' % round(time.time()-tm, 3)
			self._sg_model_loaded = True

class ShotgunFetchThread(_ImportThread):
	def __init__(self, parent, entity_type, projectname='', seqname=''):
		super(ShotgunFetchThread, self).__init__(parent)
		self.entity_type = entity_type
		self.projectname = projectname
		self.seqname = seqname

	def run(self):
		super(ShotgunFetchThread, self).run()
		tm = time.time()
		entities = []
		if self.entity_type=='Project':
			entities = self.sg_model.Entity.GET('Project', [['sg_status', 'is', 'Active']])
		elif self.entity_type in ('Asset', 'Sequence'):
			entities = self.sg_model.Entity.GET(self.entity_type,
			                                  [['project', 'is', self.projectname]])
		elif self.entity_type =='Shot':
			entities = self.sg_model.Entity.GET('Shot', [['sg_sequence', 'is', self.seqname]])
		else:
			raise Exception('Unsupported entity type: '+self.entity_type)

		print 'ShotgunFetchThread: Loaded %s %ss in %s seconds' \
		      % (len(entities), self.entity_type.lower(), round(time.time()-tm, 3))
		self.done.emit(entities and entities.data or [])




class EntityCombo(CompleterCombo):
	def __init__(self,  parent=None, load_sg_model=False, waitable=False, **filters):
		self.threads = []
		self._inited = False
		self.filters = filters
		self.entities = None

		if load_sg_model:
			thread = _ImportThread()
			self.threads.append(thread)
			thread.start()
		super(EntityCombo, self).__init__(parent, waitable=waitable)

	def showIcon(self):
		if self.waitable:
			self.lineEdit().showIcon()

	def hideIcon(self):
		if self.waitable:
			self.lineEdit().hideIcon()

	def fetch(self, projectname=None, seqname=None):
		self.showIcon()
		self.lineEdit().setPlaceholderText('Loading...')
		#self.project
		if self.entity_type=='Project':
			self.thread = ShotgunFetchThread(self, 'Project')
		elif self.entity_type=='Shot':
			self.thread = ShotgunFetchThread(self, self.entity_type, projectname, seqname)
		else:
			self.thread = ShotgunFetchThread(self, self.entity_type, projectname)

		self.thread.done.connect(self.onFetched)
		self.thread.start()

	def onFetched(self, entities):
		#self.blockSignals(True)
		if not entities:
			self.lineEdit().setPlaceholderText('No %ss' % self.entity_type)
			return
		names = [e.code for e in entities]
		self.setItems(sorted(names))
		self.entities = dict([(e.code, e.ID) for e in entities])
		#self.blockSignals(False)
		self.hideIcon()
		self.lineEdit().setPlaceholderText(self.entity_type+'s')


class ProjectCombo(EntityCombo):
	entity_type = 'Project'

	def fetch(self, projectname=None, seqname=None):
		'''Fill list manually rather than asking Shotgun. Testing only'''
		self.setItems(['pelle2', 'solan', 'bagsy_intro', 'coop_handlevogn', 'mills_party',
		               'posteifjes', 'rema_lyricvideo', 'stay_app', 'zooTV'])
		self.entities = {'posteifjes': {'type': 'Project', 'id': 386}, 'zooTV': {'type': 'Project', 'id': 105},
		    'coop_handlevogn': {'type': 'Project', 'id': 360}, 'solan': {'type': 'Project', 'id': 213},
		    'mills_party': {'type': 'Project', 'id': 359}, 'bagsy_intro': {'type': 'Project', 'id': 362},
		    'pelle2': {'type': 'Project', 'id': 324}, 'stay_app': {'type': 'Project', 'id': 328},
		    'rema_lyricvideo': {'type': 'Project', 'id': 361}}
		self.lineEdit().setPlaceholderText('Projects (cache)')



class SequenceCombo(EntityCombo):
	entity_type = 'Sequence'
class ShotCombo(EntityCombo):
	entity_type = 'Shot'
class AssetCombo(EntityCombo):
	entity_type = 'Asset'


class Ui_MainWindow(MainWindow):
	windowIcon = qicons.shotgun_logo
	def initSlots(self):
		self.projectCombo.valueChanged.connect(self.onProjectSelected)
		self.sequenceCombo.valueChanged.connect(self.onSeqSelected)

	def onShow(self):
		self.projectCombo.fetch()

	def onProjectSelected(self, name):
		if not self.projectCombo.entities:
			return
		project = self.projectCombo.entities[str(name)]
		self.assetCombo.fetch(project)
		self.sequenceCombo.fetch(project)

	def onSeqSelected(self, name):
		if not self.sequenceCombo.entities:
			return
		project = self.projectCombo.lineEdit().text()
		project = self.projectCombo.entities[str(project)]
		seq = self.sequenceCombo.entities[str(name)]
		self.shotCombo.fetch(project, seq)

	def onSequenceSelected(self, name):
		self.assetCombo.fetch(name)
		self.sequenceCombo.fetch(name)

##	def onShow(self):
##		self.projectCombo.fetch()
##		super(Ui_MainWindow, self).showEvent()

	def setupUi(self, window):
		window = window
		self.centralwidget = QtGui.QWidget(window)

		self.verticalLayout = QtGui.QVBoxLayout(self.centralwidget)

		#self.formLayout = QFormLayout()
		def makeShit(entity_type, combo_class):
			layout = QtGui.QHBoxLayout(self.window)
			label = QtGui.QLabel(self.window)
			label.setText(entity_type)
			label.setMinimumSize(QtCore.QSize(50, 0))
			label.setMaximumSize(QtCore.QSize(50, 524287))
			combo = combo_class()
			layout.addWidget(label)
			layout.addWidget(combo)
			self.verticalLayout.addLayout(layout)
			return combo

		self.projectCombo = makeShit('Project', ProjectCombo)
		self.sequenceCombo = makeShit('Sequence', SequenceCombo)
		self.shotCombo = makeShit('Shot', ShotCombo)
		self.assetCombo = makeShit('Asset', AssetCombo)

		window.setCentralWidget(self.centralwidget)
		window.setWindowTitle('Shotgun Demo')
		window.setFocus()

if __name__ == "__main__":
	Ui_MainWindow.launch()