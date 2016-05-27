from qshot.qt import QtCore as qc
from qshot.qt import QtGui as qg
import qshot.icons2 as qicons
import config as CONFIG
import qshot.gui.widgets.projectmenu as projectmenu

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


##class SettingsPanelMixin(object):
##	_log = register_logger(_LOGNAME+'.SettingsPanelMixin')
PROJECTBUTTON = False

class ToolbarTop(object):
	_log = register_logger(_LOGNAME+'.ToolbarTop')

	def __init__(self, parent, main, projectname):
		self._log.debug('')
		self.parent = parent
		self.projectname = projectname
		self.main = main

		toolBar = self.toolBar = qg.QToolBar(parent)
		parent.addToolBar(qc.Qt.TopToolBarArea, toolBar)

		self.toolBar.setMovable(False)
		self.toolBar.setFloatable(False)
		self.toolBar.setMaximumHeight(33)

		if PROJECTBUTTON:
			self.projectButton = projectmenu.ProjectMenuButton(toolBar)
		else:
			self.projectButton = QtGui.QPushButton('Select Project')
			self.projectButton.setDisabled(True)
		self.projectButton.setMinimumWidth(150)
		toolBar.addWidget(self.projectButton)

		self.makeIconButton(self.parent, toolBar,
				            'Load XML  ', qicons.filetypes.xml,
				            self.main.loadXml)

		self.selectSequenceCombo()

		label = qg.QLabel(toolBar)
		label.setText('     ')
		self.toolBar.addWidget(label)

		self.toolBar.addSeparator()

		enable = True
		self.happyButtons(enable, toolBar)


	def happyButtons(self, enable, toolBar):
		import cutlist_gui # avoid circular - we dont actually need this
		isinstance(self.main, cutlist_gui.CutListController) # wingIde stoopid
		makeButt = self.makeIconButton
		self.toolBarButtons = {
			'playAll': makeButt(self.parent, toolBar,
		                        'Play\nAll',
		                        qicons.ICONS+'/icons/film/play_darkTheme.png',
		                        lambda x: self.main.cmd_play(False)),

			'playSelected': makeButt(self.parent, toolBar,
		                             'Play\nSelected',
		                             qicons.ICONS+'/icons/film/play_smallArrow_darktheme.png',
		                             lambda x: self.main.cmd_play(True)),

			'playOffset': makeButt(self.parent, toolBar,
		                           'Play with\nOffset',
		                           qicons.ICONS+'/icons/film/play_darkTheme.png',
		                           lambda x: self.main.cmd_play(True, True)),

		    'separator0': self.toolBar.addSeparator(),

		    'mayaCreate': makeButt(self.parent, toolBar,
		                           'Create\nCameras  ',
		                           CONFIG.icons3+'/logos/Maya_2010_App_Icon_48.png',
		                           self.main.cmd_createShots),

		    'separator1': self.toolBar.addSeparator(),
			'renameShots': makeButt(self.parent, toolBar,
				               'Rename\nShots  ',
		                       CONFIG.icons3 + '/icons/rename__bulkrenameutility.png',
				               self.main.cmd_rename_shots, iconHeight=32),

##			'publish': makeButt(self.parent, toolBar,
##				               'Publish  ',
##				               CONFIG.icons3+'/icons/publish.png',
##				               self.main.cmd_publish, iconHeight=32),
		}

	def selectSequenceCombo(self):
		self.selectSequence_label = qg.QLabel(self.toolBar)
		self.selectSequence_label.setText('  Sequence: ')
		self.toolBar.addWidget(self.selectSequence_label)

		self.seqCombo = qg.QComboBox(self.toolBar)
		self.seqCombo.setMinimumContentsLength(8)
		self.seqCombo.setMaxVisibleItems(50)

		#self.seqCombo.setStyleSheet('QComboBox QAbstractItemView::item {font: 6pt "MS Shell Dlg 2";;')

		comboView = qg.QListView()
		self.seqCombo.setView(qg.QListView())

		butt_prev = qg.QPushButton(self.toolBar)
		butt_next = qg.QPushButton(self.toolBar)
		butt_prev.setText('<')
		butt_next.setText('>')
		butt_prev.setMaximumHeight(20)
		butt_next.setMaximumHeight(20)
		butt_prev.setMaximumWidth(20)
		butt_next.setMaximumWidth(20)

		self.toolBar.addWidget(self.seqCombo)
		self.toolBar.addWidget(butt_prev)
		self.toolBar.addWidget(butt_next)

		butt_prev.clicked.connect(self.selectPrevSeq)
		butt_next.clicked.connect(self.selectNextSeq)
		self.seqCombo.currentIndexChanged.connect(self.onSelectSequence)

	def fillSequenceCombo(self, selectSeq, sequences):
		self._log.info('')
		self.sequences = sequences[:]
		self.seqName = selectSeq
		self.seqCombo.clear()
		for q in sequences:
			self.seqCombo.addItem(q)
		self.setSequenceComboValue(selectSeq)

	def selectPrevSeq(self, *x):
		self._log.debug('')
		currIdx = self.seqCombo.currentIndex()
		self.seqCombo.setCurrentIndex(currIdx-1)

	def selectNextSeq(self, *x):
		self._log.debug('')
		currIdx = self.seqCombo.currentIndex()
		self.seqCombo.setCurrentIndex(currIdx+1)

	def setSequenceComboValue(self, seqName):
		self._log.debug('')
		currentSeqIndex = 0
		for i, q in enumerate(self.sequences):
			if q==seqName:
				currentSeqIndex = i

		self.seqCombo.blockSignals(True)
		self.seqCombo.setCurrentIndex(currentSeqIndex)
		self.seqCombo.blockSignals(False)


	def makeIconButton(self, parent, layout, text, iconPath, slot=None,
		               flat=True, iconWidth=16, iconHeight=16, enabled=True):
		button = qg.QPushButton(parent)
		button.setText(text)
		button.setIcon(qg.QIcon(iconPath))
		button.setIconSize(qc.QSize(iconWidth, iconHeight))
		button.setFlat(flat)
		layout.addWidget(button)
		if slot:
			button.clicked[bool].connect(slot)
		if not enabled:
			button.setDisabled(True)
		return button

	def onSelectProject(self, x):
		self._log.debug('')
		#if i==0: # TEMP HACK
		self.projectname = str(self.projectCombo.currentText())
		seqs = self.main.projectShit.getSequences(self.projectname)
		xml = 'n:/%s/edit/xml/%s.xml' % (self.projectname, seqs[x+1])

		self.main.clear()


	def onSelectSequence(self, x): # signal
		'''Fired by ``self.seqCombo.currentIndexChanged``'''
		self._log.debug('')
		if x == 0:
			self.main.clear()
		else:
			#xml = 'n:/%s/edit/xml/%s.xml' % (self.projectname, self.sequences[x])
			import cutlist_gui
			xml_dir = CONFIG.xml_dir % self.projectname
			xml = '%s/%s.xml' % (xml_dir, self.sequences[x])
			self.main.loadXml(xml) # signal

	def filterMenuButton(self, parent, toolBar):
		filterLabel = qg.QLabel(parent)
		filterLabel.setText('   Filters:   ')
		self.toolBar.addWidget(filterLabel)

		def makeWidgetMenu():
			menu = widgetMenu.WidgetMenu(parent, width=50)
			self.toolBar.addWidget(menu)
			icon = CONFIG.icons4 + '/filter.png'

			def addItem(title, icon, callback, main=False):
				menuWidget = widgetMenu.AuimdWidget(menu, title, icon, callback, main)
				menu.newWidget(menuWidget)
				return menuWidget

			w1 = addItem('Show All', icon, self.main.showAll)
			addItem('Duplicate Shot Names', icon, self.main.filterDuplicateNames)
			addItem('Unique Shot Names', icon, self.main.filterUniqueNames)
			menu.selectWidget(w1)
			menu.setDisabled(True)
			self.widgetMenu = menu

		makeWidgetMenu()

QtGui = qg
class ProgressBarWin(QtGui.QDialog):
	def __init__(self, parent=None, app=None):
		super(ProgressBarWin, self).__init__(parent)
		self.app = qg.QApplication.instance()

		self.text = QtGui.QLabel('Starting')

		self.progressbar = QtGui.QProgressBar()
		self.progressbar.setMinimum(1)
		self.progressbar.setMaximum(100)

		mainLayout = QtGui.QVBoxLayout()
		mainLayout.addWidget(self.progressbar)
		mainLayout.addWidget(self.text)#, 1, 0)

		self.setLayout(mainLayout)
		self.setWindowTitle("Processing")
		self.show()
		self.app.processEvents()

	def update(self, text, progress=10):
		self.text.setText(text)
		self.progressbar.setValue(progress)
		print progress, text
		self.app.processEvents()


class ProgressDialog(object):
	def __init__(self, parent=None, app=None):
		#super(ProgressBarWin, self).__init__(parent)
		self.app = qg.QApplication.instance()

		progress = QtGui.QProgressDialog("Processing", "Cancel", 0, 100, parent)
		progress.setWindowModality(QtCore.Qt.WindowModal)
		progress.setAutoReset(True)
		progress.setAutoClose(True)
		progress.setMinimum(0)
		progress.setMaximum(0)
		#progress.setCancelButton(0)
		progress.resize(200, 100)
		progress.setWindowTitle('Doing bunch of stuff')
		progress.show()
		self.app.processEvents()
		self.pbar = progress

	def hide(self):
		self.pbar.hide()

	def show(self):
		self.pbar.show()

	def update(self, text, progress=10):
		#self.pbar.setValue(progress)
		self.pbar.setLabelText(text)
		print progress, text
		self.app.processEvents()
