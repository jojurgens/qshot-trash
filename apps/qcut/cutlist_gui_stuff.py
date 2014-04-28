from qshot.qt import QtCore as qc
from qshot.qt import QtGui as qg
import qshot.qt.icons as qicons
import config as CONFIG


class SettingsPanelMixin(object):

	def initSlots(self):
		self.button_rename_shots.clicked.connect(self.cmd_rename_shots)
		self.button_set_image_sequence.clicked.connect(self.cmd_set_image_sequence)
		self.button_set_audio_offset.clicked.connect(self.cmd_set_audio_offset)
		self.action_showCutsAsText.triggered.connect(self.showCutsAsText)
##		self.global_startframe_checkBox.clicked.connect(self.updateView)

		for what in ('disable_local_shit',
				     'offset_global_apply', 'offset_global_value',
				     'offset_apply', 'offset_value',
				     'offset_minimum_apply', 'offset_minimum_value',
				     'offset_start_on_hundred', 'offset_start_on_hundred_plus_one',
				     'imageplanes_create', 'imseq_use_editdir', 'imseq_use_shotdir'):
			widget = getattr(self, 'options__'+what, None)
			if widget:
				if isinstance(widget, (qg.QCheckBox, qg.QRadioButton)):
					widget.clicked.connect(
						lambda value, name=what: self.updateData(name, value))
				else:
					widget.valueChanged.connect(
						lambda value, name=what: self.updateData(name, value))

			#self.sequenceName_lineEdit.editingFinished.connect(self.cmd_setSeqName)


	def getOptions(self):
		if not hasattr(self, 'options__offset_global_apply'):
			# Initial data load; gui doesnt exist yet
			return {}
		options = {
			'offset_global_apply':              self.options__offset_global_apply.isChecked(),
			'offset_global_value':              self.options__offset_global_value.value(),

			'offset_apply':                     self.options__offset_apply.isChecked(),
			'offset_value':                     self.options__offset_value.value(),

			'offset_minimum_apply':             self.options__offset_minimum_apply.isChecked(),
			'offset_minimum_value':             self.options__offset_minimum_value.value(),

			'offset_start_on_hundred':          self.options__offset_start_on_hundred.isChecked(),
			'offset_start_on_hundred_plus_one': self.options__offset_start_on_hundred_plus_one.isChecked(),

			'imageplanes_create':               self.options__imageplanes_create.isChecked(),
			'imseq_use_editdir':                True,#self.options__imseq_use_editdir.isChecked(),
			'imseq_use_shotdir':                False,#self.options__imseq_use_shotdir.isChecked(),

			'seqname_from_edit':                False,#self.options__seqname_from_edit.isChecked(),
			'seqname_from_filename':            True,#self.options__seqname_from_filename.isChecked()
		}
		return options




	def getSeqName(self):
		if not self.CUTLIST:
			return ''
		# listener here
		settings = self.getOptions()
##		seqName = self.CUTLIST.get_seqname(settings['seqname_from_edit'],
##		                                         settings['seqname_from_filename'])
		seqName = self.CUTLIST.get_seqname(False, True)

		# wtf: also SETTING HERE! Move to view
		#self.sequenceName_lineEdit.setText(seqName)

		if hasattr(self.CUTLIST, 'shots_renamed'):
			self.cmd_rename_shots() # slot

		return seqName


class ToolbarTop(object):
	def __init__(self, parent, main, projectname, sequences, seqName):
		self.parent = parent
		self.projectname = projectname
		self.sequences = sequences[:]
		self.seqName = seqName
		self.main = main

		toolBar = self.toolBar = qg.QToolBar(parent)
		parent.addToolBar(qc.Qt.TopToolBarArea, toolBar)

		self.toolBar.setMovable(False)
		self.toolBar.setFloatable(False)
		self.toolBar.setMaximumHeight(33)

		self.makeIconButton(self.parent, toolBar,
				            'Load XML  ', qicons.filetypes.xml,
				            self.main.loadXml)

		#self.selectProjectCombo()
		self.selectSequenceCombo()

		label = qg.QLabel(toolBar)
		label.setText('     ')
		self.toolBar.addWidget(label)

		self.toolBar.addSeparator()

		enable = True
		self.happyButtons(enable, toolBar)
		#self.toolBar.addSeparator()
		#self.filterMenuButton(parent, toolBar)

	def happyButtons(self, enable, toolBar):
		import cutlist_gui # avoid circular - we dont actually need this
		isinstance(self.main, cutlist_gui.CutListController) # wingIde stoopid
##		if 'maya' in sys.execu
##		dark = QtGui.QApplication.instance()
##		lightDark = ['lightTheme','darkTheme']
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

##			'playGaps': makeButt(self.parent, toolBar,
##		                             'Play with\nHead/Tail', CONFIG.icons3+'/icons/film/Play-smallArrow_darkTheme.png',
##		                             lambda x: self.main.cmd_play(True, True)),

##			'exportAll': makeButt(self.parent, toolBar,
##		                          'Export\nShots',
##		                          "S:/pipeline/qScripts/qScripts_current/qscripts/packages/gui/resources/fileicons/quicktime_app_16.png",
##		                          lambda x: self.main.cmd_convert(False)),
##
##			'exportSelected': makeButt(self.parent, toolBar,
##		                          'Export\nSelected',
##		                          "S:/pipeline/qScripts/qScripts_current/qscripts/packages/gui/resources/fileicons/quicktime_app_16.png",
##		                          lambda x: self.main.cmd_convert(True)),
		    'separator0': self.toolBar.addSeparator(),

		    'mayaCreate': makeButt(self.parent, toolBar,
		                           'Create\nCameras  ',
		                           CONFIG.icons3+'/logos/Maya_2010_App_Icon_48.png',
		                           self.main.cmd_createShots),

		    'separator1': self.toolBar.addSeparator(),
##			    'reload': makeButt(self.parent, toolBar,
##			                            'Refresh', CONFIG.icons3+'/icons/gtk_refresh.png',
##			                            self.reload),
			'renameShots': makeButt(self.parent, toolBar,
				               'Rename\nShots  ',
		                       CONFIG.icons3 + '/icons/rename__bulkrenameutility.png',
				               self.main.cmd_rename_shots, iconHeight=32),

			'publish': makeButt(self.parent, toolBar,
				               'Publish  ',
				               CONFIG.icons3+'/icons/publish.png',
				               self.main.cmd_publish, iconHeight=32),

##		    'collectThumbs': makeButt(self.parent, toolBar,
##		                              'Collect\nthumbnails  ', CONFIG.icons+'/ice.png',
##		                              self.collectThumbs),#self.main.createShots),

##			    #'separator2': self.toolBar.addSeparator(),
##			    'saveXml': makeButt(self.parent, toolBar,
##			                            'Save XML', CONFIG.icons3+'/icons/film/FCPX_Icon.png',
##			                            enabled=enable),
##			    'saveCsv': makeButt(self.parent, toolBar,
##			                            'Save CSV  ', CONFIG.icons3+'/fileicons/excel_csv__postcodeaddresslist.png',
##			                            enabled=enable)
		}

	def collectThumbs(self):
		self.toolBarButtons['collectThumbs'].setDisabled(True)
		qg.QApplication.instance().processEvents()
		self.main.cmd_collectThumbs()
		self.toolBarButtons['collectThumbs'].setEnabled(True)

##	def selectProjectCombo(self):
##
####		hora = qg.QVBoxLayout(self.toolBar)
####		#self.toolBar.addWidget(hora)
####
####		self.selectProject_label = qg.QLabel(self.toolBar)
####		self.selectProject_label.setText(' Project: ')
####		hora.addWidget(self.selectProject_label)
##
##		self.selectProject_label = qg.QLabel(self.toolBar)
##		self.selectProject_label.setText(' Project: ')
##		self.toolBar.addWidget(self.selectProject_label)
##
##		self.projectCombo = qg.QComboBox(self.toolBar)
##		#self.projectCombo.setDisabled(True)
##		for prj in ['solan', 'pelle2']:
##			self.projectCombo.addItem(prj)
##		if self.projectname=='pelle2':
##			self.projectCombo.setCurrentIndex(1)
##
##		self.toolBar.addWidget(self.projectCombo)
##
##		self.projectCombo.setDisabled(True)
##		self.projectCombo.currentIndexChanged.connect(self.onSelectProject)

	def selectSequenceCombo(self):
		self.selectSequence_label = qg.QLabel(self.toolBar)
		self.selectSequence_label.setText('  Sequence: ')
		self.toolBar.addWidget(self.selectSequence_label)

		self.seqCombo = qg.QComboBox(self.toolBar)
		self.seqCombo.setMinimumContentsLength(8)
		self.seqCombo.setMaxVisibleItems(50)

		for q in self.sequences:
			self.seqCombo.addItem(q)

		#self.seqCombo.setStyleSheet('QComboBox QAbstractItemView::item {font: 6pt "MS Shell Dlg 2";;')

		comboView = qg.QListView()
		self.seqCombo.setView(qg.QListView())

		self.setSequenceComboValue(self.seqName)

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

	def selectPrevSeq(self, *x):
		currIdx = self.seqCombo.currentIndex()
		self.seqCombo.setCurrentIndex(currIdx-1)

	def selectNextSeq(self, *x):
		currIdx = self.seqCombo.currentIndex()
		self.seqCombo.setCurrentIndex(currIdx+1)

	def setSequenceComboValue(self, seqName):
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
			button[bool].clicked.connect(slot)
		if not enabled:
			button.setDisabled(True)
		return button

	def onSelectProject(self, x):
		#if i==0: # TEMP HACK
		self.projectname = str(self.projectCombo.currentText())
		seqs = self.main.projectShit.getSequences(self.projectname)
		xml = 'n:/%s/edit/xml/%s.xml' % (self.projectname, seqs[x+1])
		#self.parent.loadXml(xml) # signal
# this is fucked up, man
##		self.seqCombo.blockSignals(True)
##		self.seqCombo.clear()
##		#self.seqCombo.setModel(qc.QAbstractItemModel())
##		self.seqCombo.blockSignals(False)
##
##		model = qg.QStandardItemModel()
##		for q in seqs:
##			item = qg.QStandardItem(q)
##			#checked_item = QStandardItem()
##			#checked_item.setData(QVaridant(checked), Qt.CheckStateRole)
##			model.appendRow([item])#, checked_item])
##
##		view = qg.QTreeView()
##		#view.header().hide()
##		#view.setRootIsDecorated(False)
##
##		combo = self.seqCombo#QComboBox()
##		combo.setView(view)
##		combo.setModel(model)
##		#combo.show()

		self.main.clear()

		#for q in seqs:
		#	self.seqCombo.addItem(q)


	def onSelectSequence(self, x): # signal
		'''Fired by ``self.seqCombo.currentIndexChanged``'''
		if x == 0:
			self.main.clear()
		else:
			#xml = 'n:/%s/edit/xml/%s.xml' % (self.projectname, self.sequences[x])
			import cutlist_gui
			xml = '%s/%s.xml' % (CONFIG.xml_dir, self.sequences[x])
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
