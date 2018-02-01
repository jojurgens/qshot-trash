import os
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
from qshot.loggers import register_logger, get_logname
import qshot.qt.widgets.lineEdit2 as lineEdit2
import qshot.qt.widgets.checkBoxCombo2015 as cb
import qshot.qt.qtwidgets as qtw
from qshot.gui.pages.filterwidgets import Bobby
from qshot.api.cache import GigaCache
_LOGNAME = get_logname(__file__)

DOUBLE_HEIGHT = True


class ToolBar(tb3.ToolBar):
	page_type = 'Candidate'
	__debug  = register_logger(_LOGNAME+'.ToolBar').debug
	filtersChanged = QtCore.Signal()

	def add_items(self):
		self.titleLabel = qtw.Label(self, value='Candidates  ',
		                            objectname='candidatesLabel',)
##		                       styleSheet='font-size:20;font-weight:bold',
##		                       parentLayout=self.mainLayout)

		self.titleLabel.setStyleSheet('font-size:15px;font-weight:bold')
##		font = QtGui.QFont("Arial", 13, QtGui.QFont.Bold)
##		self.titleLabel.setFont(font)
##		#if DOUBLE_HEIGHT:
##		#	#self.titleLabel.setContentsMargins(6,35,6,6)


		self.textSearch = lineEdit2.FunkyLineEdit(self, delay=0.3)
		self.textSearch.setPlaceholderText('Search...')
		self.textSearch.setMaximumSize(QtCore.QSize(150, 16777215))
		self.textSearch.textEditedUndelayed.connect(lambda *x: self.filtersChanged.emit())
		self.textSearch.textEditDone.connect(lambda *x: self.filtersChanged.emit())

		if DOUBLE_HEIGHT:
			wrapWidgetInWidget(self, [self.titleLabel, self.textSearch], self.mainLayout)
			widget = QtGui.QWidget(self)
			#widget.setStyleSheet('background-color:green')
			lay = QtGui.QVBoxLayout(widget)
			widget.setLayout(lay)
			lay.setContentsMargins(0,0,0,0)
			widget.setContentsMargins(0,0,0,0)
			widget.setMaximumHeight(48)
			#qth.createSpacer(lay, 0, 30, False)
			spacer = QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Fixed)
			lay.addItem(spacer)
			self.mainLayout.addWidget(widget)

##		if DOUBLE_HEIGHT:
##			lay.addWidget(self.textSearch)
##		else:
##			self.mainLayout.addWidget(self.textSearch)
##			self.mainLayout.addWidget(QtGui.QLabel('  '))
		self.filterWidgets = {'search': self.textSearch}

		for colname in ('tagstr', 'category', 'position', 'nationality'):
			label = 'Tags' if colname=='tagstr' else colname.capitalize()
			data = GigaCache.get_columnvalues('Candidate', colname)
			combo = self.buildFilterCombo("  %s: " % label, data)
			combo.checkStateChanged.connect(lambda *x: self.filtersChanged.emit())
			combo.finishedEditing.connect(lambda *x: self.filtersChanged.emit())
			self.filterWidgets[colname] = combo

		self.showHidden = QtGui.QCheckBox('Show Hidden')
		self.filterWidgets['show_hidden'] = self.showHidden
		self.showHidden.clicked.connect(lambda *x: self.filtersChanged.emit())
		wrapWidgetInWidget(self, [QtGui.QLabel(''), self.showHidden], self.mainLayout)
##		self.mainLayout.addWidget(self.showHidden)

		self.googButton = qtw.FlatHoverButt2(self, '',
		                                     icon=qicons.logos.google_blue.QIcon,
		                                     clicked=self.launchGoogle,
		                                     objectName='googButton',
		                                     tip='Load Google page')
		self.googButton.hide()

##		self.syncButton = qtw.FlatHoverButt2(self, '',
##		                                     icon=qicons.actions.sync.QIcon,
##		                                     clicked=self.syncGoogle,
##		                                     objectName='googButton',
##		                                     tip='Sync with Google (requires a few extra Python modules - talk to Jo if it doesnt work')

		##wrapWidgetInWidget(self, [QtGui.QLabel(''), self.googButton], self.mainLayout)
		##wrapWidgetInWidget(self, [QtGui.QLabel(''), self.syncButton], self.mainLayout)
		qth.createSpacer(self.mainLayout, 1, 1, True)

	def launchGoogle(self):
		os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" https://docs.google.com/spreadsheets/d/1e6v1xaG_z-qwuxvhde9y4FfXvNmwOVKqJM0yfEN0ZR4/edit#gid=0')

	# Need Qshot 3 b30 for this to work
	##def syncGoogle(self):
	##	# Need Qshot 3 b30 for this to work
	##	if not os.path.exists(r"C:\qvisten_pipeline\Miniconda64\python.exe"):
	##		QtGui.QMessageBox.warning(self, 'Python Warning',
	##		                          'This requires a few extra Python modules to be installed - talk to Jo',
	##		                          QtGui.QMessageBox.Ok)
	##		return
	##	pyfile = qshot.ROOT + r'\entities\candidate\scripts\import_candidates.py'
	##	from qshot import Path
	##	Path().tempfile(suffix='.bat').write(r'%s %s' % (qshot.PYTHON, pyfile)).startfile()

	def buildFilterCombo(self, label, data):
		#if DOUBLE_HEIGHT:
		#	widget = QtGui.QWidget(self)
		#	lay = QtGui.QVBoxLayout(widget)
		#	widget.setLayout(lay)
		#	lay.setContentsMargins(0,0,0,0)
		#	widget.setContentsMargins(10,0,0,0)
		#	widget.setMaximumHeight(45)
		#	#widget.setStyleSheet('background-color:green')

		combo = cb.CheckBoxCombo(self, None)#, completion=True)
		lineEdit = cb.MyMagicLineEdit(combo)
		combo.setLineEdit(lineEdit)

		data = map(Bobby, data)
		combo.addItems(data)
		combo.view().setMinimumWidth(150)

		if DOUBLE_HEIGHT:
			wrapWidgetInWidget(self, [QtGui.QLabel(label), combo], self.mainLayout)
			#lay.addWidget(QtGui.QLabel(label))
			#lay.addWidget(combo)
			#self.mainLayout.addWidget(widget)
		else:
			self.mainLayout.addWidget(QtGui.QLabel(label))
			self.mainLayout.addWidget(combo)
		return combo

	def getFilters(self):
		import qshot.entities.candidate.form.candidate_form_scratch as scratch
		reload(scratch)
		return scratch.getFilters(self)




def wrapWidgetInWidget(parent, children, parentLayout):
	widget = QtGui.QWidget(parent)
	lay = QtGui.QVBoxLayout(widget)
	for c in children:
		lay.addWidget(c)
	widget.setLayout(lay)
	lay.setContentsMargins(0,0,0,0)
	widget.setContentsMargins(10,0,0,0)
	widget.setMaximumHeight(45)
	parentLayout.addWidget(widget)