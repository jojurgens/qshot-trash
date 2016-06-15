from qshot.qt import QtCore, QtGui
import qshot.icons2 as qicons
import config as CONFIG
import qshot.gui.widgets.projectmenu as projectmenu

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


##class SettingsPanelMixin(object):
##	_log = register_logger(_LOGNAME+'.SettingsPanelMixin')
PROJECTBUTTON = True

class ToolbarTop(QtGui.QToolBar):
	_log = register_logger(_LOGNAME+'.ToolbarTop')
	setProject = QtCore.Signal(object)
	signal_command = QtCore.Signal(str)

	def __init__(self, parent, owner, MEGA):
		super(ToolbarTop, self).__init__(parent)
		self.toolBar = self
		self._log.debug('')
		self.PROJECT = None
		self.APP = MEGA
		self.owner = owner

		self.setMovable(False)
		self.setFloatable(False)
		self.setMaximumHeight(33)

		self.projectButton = projectmenu.ProjectMenuButton(self)
		self.projectButton.changed.connect(lambda *x: self.setProject.emit(*x))
		self.projectButton.setMinimumWidth(150)
		self.addWidget(self.projectButton)

		if 'qshot-dev' in __file__:
			import qshot.lib.debug
			import qshot.qt.qtwidgets as qtw
			self.reloadButton = qshot.lib.debug.build_reload_button(self)
			self.addWidget(self.reloadButton)

			self.wingButton = qshot.lib.debug.build_wing_button(self)
			self.addWidget(self.wingButton)

		self.makeIconButton(self, 'Load XML  ', qicons.filetypes.xml,
				            self.owner.loadXml)

		self.selectSequenceCombo()

		label = QtGui.QLabel(self)
		label.setText('     ')
		self.addWidget(label)

		self.addSeparator()


		self.happyButtons(enable=True)


	def happyButtons(self, enable):
		import cutlist_gui # avoid circular - we dont actually need this
		isinstance(self.owner, cutlist_gui.CutListController) # wingIde stoopid
		makeButt = self.makeIconButton
		self.toolBarButtons = {
			'playAll': makeButt(self, 'Play\nAll',
				                qicons.ICONS+'/icons/film/play_darkTheme.png',
				                lambda x: self.owner.cmd_play(False)),

			'playSelected': makeButt(self, 'Play\nSelected',
				                     qicons.ICONS+'/icons/film/play_smallArrow_darktheme.png',
				                     lambda x: self.owner.cmd_play(True)),

			'playOffset': makeButt(self, 'Play with\nOffset',
				                   qicons.ICONS+'/icons/film/play_darkTheme.png',
				                   lambda x: self.owner.cmd_play(True, True)),

			'separator0': self.addSeparator(),

			'mayaCreate': makeButt(self, 'Create\nCameras  ',
				                   CONFIG.icons3+'/logos/Maya_2010_App_Icon_48.png',
				                   self.owner.cmd_createShots),

			'separator1': self.addSeparator(),
			'renameShots': makeButt(self, 'Rename\nShots  ',
				                    CONFIG.icons3 + '/icons/rename__bulkrenameutility.png',
				                    self.owner.cmd_rename_shots, iconHeight=32),

##			'publish': makeButt(self, 'Publish  ',
##				               CONFIG.icons3+'/icons/publish.png',
##				               self.owner.cmd_publish, iconHeight=32),
		}

	def selectSequenceCombo(self):
		self.selectSequence_label = QtGui.QLabel(self.toolBar)
		self.selectSequence_label.setText('  Sequence: ')
		self.toolBar.addWidget(self.selectSequence_label)

		self.seqCombo = SeqCombo(self.toolBar)
		self.seqCombo.setMinimumContentsLength(8)
		self.seqCombo.setMaxVisibleItems(50)

		#self.seqCombo.setStyleSheet('QComboBox QAbstractItemView::item {font: 6pt "MS Shell Dlg 2";;')

		comboView = QtGui.QListView()
		self.seqCombo.setView(QtGui.QListView())

		butt_prev = QtGui.QPushButton(self.toolBar)
		butt_next = QtGui.QPushButton(self.toolBar)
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
		self.seqCombo.changed.connect(self.onSelectSequence)

##	def fillSequenceCombo(self, sequences, selectSequence=''):
##		self._log.info('')
##		sequences2 = [[x.stem,x] if x else ['',''] for x in sequences]
##		self.sequences = sequences2
##		#self.seqName = selectSequence
##		self.seqCombo.blockSignals(True)
##		self.seqCombo.clear()
##		for (code,path) in sequences2:
##			#item = QtGui.QStandardItem(code)
##			#item.PATH = path
##			self.seqCombo.addItem(code, str(path))
##		self.seqCombo.blockSignals(False)
##		if selectSequence:
##			self.setSequenceComboValue(selectSeq)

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
		for i, (code,path) in enumerate(self.sequences):
			if q==seqName:
				currentSeqIndex = i

		self.seqCombo.blockSignals(True)
		self.seqCombo.setCurrentIndex(currentSeqIndex)
		self.seqCombo.blockSignals(False)


	def makeIconButton(self, parent, text, iconPath, slot=None,
		               flat=True, iconWidth=16, iconHeight=16, enabled=True):
		button = QtGui.QPushButton(self)
		button.setText(text)
		button.setIcon(QtGui.QIcon(iconPath))
		button.setIconSize(QtCore.QSize(iconWidth, iconHeight))
		button.setFlat(flat)
		self.addWidget(button)
		if slot:
			button.clicked[bool].connect(slot)
		if not enabled:
			button.setDisabled(True)
		return button

##	def onSelectProject(self, x):
##		self._log.debug('')
##		#if i==0: # TEMP HACK
##		self.PROJECT['code'] = str(self.projectCombo.currentText())
##		seqs = self.owner.projectShit.getSequences(self.PROJECT['code'])
##		xml = 'n:/%s/edit/xml/%s.xml' % (self.PROJECT['code'], seqs[x+1])
##
##		self.owner.clear()


	def onSelectSequence(self, code, path): # signal
		'''Fired by ``self.seqCombo.currentIndexChanged``'''
		self._log.debug('')
		if not code:
			self.owner.clear()
		else:
			self.owner.loadXml(path)
##			import qshot.projectpaths.projectpaths as prp
##			prp.ProjectPaths(self.PROJECT['code'], self.sequences[x])
##			#xml = 'n:/%s/edit/xml/%s.xml' % (self.PROJECT['code'], self.sequences[x])
##			import cutlist_gui
##			xml_dir = CONFIG.xml_dir % self.PROJECT['code']
##			xml = '%s/%s.xml' % (xml_dir, self.sequences[x])
##			self.owner.loadXml(xml) # signal

	def filterMenuButton(self, parent, toolBar):
		filterLabel = QtGui.QLabel(parent)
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

			w1 = addItem('Show All', icon, self.owner.showAll)
			addItem('Duplicate Shot Names', icon, self.owner.filterDuplicateNames)
			addItem('Unique Shot Names', icon, self.owner.filterUniqueNames)
			menu.selectWidget(w1)
			menu.setDisabled(True)
			self.widgetMenu = menu

		makeWidgetMenu()

QtGui = QtGui
class ProgressBarWin(QtGui.QDialog):
	def __init__(self, parent=None, app=None):
		super(ProgressBarWin, self).__init__(parent)
		self.app = QtGui.QApplication.instance()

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
		self.app = QtGui.QApplication.instance()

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


class SeqCombo(QtGui.QComboBox):
	changed = QtCore.Signal(str, str)

	def __init__(self, parent):
		assert parent is not None
		super(SeqCombo, self).__init__(parent)
		self.currentIndexChanged.connect(self._onChanged)
		self.view().setMinimumWidth(100)


	def fill(self, sequences):
		sequences2 = [[x.stem,x] if x else ['',''] for x in sequences]
		model = self.model()
		self.blockSignals(True)
		self.clear()
		for i, (code, path) in enumerate(sequences2):
			item = QtGui.QStandardItem(code)
			model.appendRow(item)
			self.setItemData(i,path)
		self.blockSignals(False)


	def _onChanged(self, index):
		self.changed.emit(self.currentText(), self.itemData(index))