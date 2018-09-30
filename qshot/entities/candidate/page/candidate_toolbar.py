import os
from qshot.qt import QtCore, QtGui, Qt
from qshot import odict
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
from qshot.loggers import register_logger, get_logname
import qshot.qt.widgets.lineEdit2 as lineEdit2
import qshot.qt.widgets.checkBoxCombo2015 as cb
import qshot.qt.qtwidgets as qtw
import qshot.lib.helpers as h
from qshot.qt.widgets.checkBoxCombo2015 import Bobby
from qshot.api.cache import GigaCache
_LOGNAME = get_logname(__file__)

DOUBLE_HEIGHT = True

class _Widgets(object):
	pass

class ToolBar(tb3.ToolBar):
	page_type = 'Candidate'
	__debug  = register_logger(_LOGNAME+'.ToolBar').debug
	filtersChanged = QtCore.Signal()

	def add_items(self):
		return
		self.widgets = self.w = _Widgets()

		self.w.textSearch = lineEdit2.FunkyLineEdit(self, delay=0.3)
		self.w.textSearch.setPlaceholderText('Search...')
		self.w.textSearch.setMinimumWidth(120)
		self.w.textSearch.setMaximumSize(QtCore.QSize(170, 16777215))
		self.w.textSearch.textEditedUndelayed.connect(lambda *x: self.filtersChanged.emit())
		self.w.textSearch.textEditDone.connect(lambda *x: self.filtersChanged.emit())
		self.mainLayout.addWidget(self.w.textSearch)

		self.filterWidgets = {'search': self.w.textSearch}

		#----------------------------------------------------------------------
		# Show hidden
		self.w.showHidden = QtGui.QCheckBox('Show Hidden')
		self.mainLayout.addWidget(self.w.showHidden)
		self.filterWidgets['show_hidden'] = self.w.showHidden
		self.w.showHidden.clicked.connect(lambda *x: self.filtersChanged.emit())

		#----------------------------------------------------------------------
		# Submitted after
		self.w.submittedCheckBox = QtGui.QCheckBox('Submitted After')
		self.mainLayout.addWidget(self.w.submittedCheckBox)

		previous_monday = h.days_in_week(offset=0)[0]
		date = self.w.submitted = QtGui.QDateEdit(self)
		date.setMinimumSize(QtCore.QSize(88, 0))
		date.setMaximumSize(QtCore.QSize(88, 16777215))
		date.setDate(QtCore.QDate(previous_monday))
		date.setCalendarPopup(True)
		date.setEnabled(False)
		self.filterWidgets['submitted'] = self.w.submitted

		self.w.submittedCheckBox.clicked.connect(lambda x: self.w.submitted.setEnabled(x))
		self.w.submittedCheckBox.clicked.connect(lambda *x: self.filtersChanged.emit())
		date.dateChanged.connect(lambda *x: self.filtersChanged.emit())
		wrapWidgetInWidget(self, [self.w.submittedCheckBox, self.w.submitted], self.mainLayout)

		#----------------------------------------------------------------------
		# Chrome button
		self.w.webButton = qtw.FlatHoverButt2(self, '',
		                                     icon=qicons.apps.chrome.QIcon,
		                                     clicked=self.launchWebPage,
		                                     objectName='WebButton',
		                                     tip='Load Web Form page')
		wrapWidgetInWidget(self, [QtGui.QLabel(''), self.w.showHidden], self.mainLayout)
		wrapWidgetInWidget(self, [QtGui.QLabel(''), self.w.webButton], self.mainLayout)

		qth.createSpacer(self.mainLayout, 1, 1, True)

	def launchWebPage(self):
		os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" https://www.qvistenanimation.no/wp-login.php?redirect_to=https%3A%2F%2Fwww.qvistenanimation.no%2Fwp-admin%2Fadmin.php%3Fpage%3Dgf_export%26sucuriscan_lastlogin%3D1&reauth=1')

	def getFilters(self):
		import qshot.entities.candidate.form.candidate_form_scratch as scratch
		reload(scratch)
		return scratch.getFilters(self)

class __OldToolBar(ToolBar):

	def add_items(self):
		self.widgets = self.w = _Widgets()
		self.w.titleLabel = qtw.Label(self, value='Candidates  ',
		                            objectname = 'candidatesLabel',
		                            stylesheet = 'font-size:15px;font-weight:bold')


		self.w.textSearch = lineEdit2.FunkyLineEdit(self, delay=0.3)
		self.w.textSearch.setPlaceholderText('Search...')
		self.w.textSearch.setMinimumWidth(120)
		self.w.textSearch.setMaximumSize(QtCore.QSize(170, 16777215))
		self.w.textSearch.textEditedUndelayed.connect(lambda *x: self.filtersChanged.emit())
		self.w.textSearch.textEditDone.connect(lambda *x: self.filtersChanged.emit())

		if DOUBLE_HEIGHT:
			wrapWidgetInWidget(self, [self.w.titleLabel, self.w.textSearch], self.mainLayout)
			widget = QtGui.QWidget(self)
			lay = QtGui.QVBoxLayout(widget)
			widget.setLayout(lay)
			lay.setContentsMargins(0,0,0,0)
			widget.setContentsMargins(0,0,0,0)
			widget.setMaximumHeight(48)
			spacer = QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Fixed)
			lay.addItem(spacer)
			self.mainLayout.addWidget(widget)

		self.filterWidgets = {'search': self.w.textSearch}

		#----------------------------------------------------------------------
		# Filter combos
		for colname in ('tagstr', 'interest', 'position', 'nationality'):
			label = 'Tags' if colname=='tagstr' else colname.capitalize()
			data = GigaCache.get_columnvalues('Candidate', colname)
			combo = self.buildFilterCombo("  %s: " % label, data)
			combo.checkStateChanged.connect(lambda *x: self.filtersChanged.emit())
			combo.finishedEditing.connect(lambda *x: self.filtersChanged.emit())
			self.filterWidgets[colname] = combo
			setattr(self.w, colname, combo)

		#----------------------------------------------------------------------
		# Show hidden
		self.w.showHidden = QtGui.QCheckBox('Show Hidden')
		self.filterWidgets['show_hidden'] = self.w.showHidden
		self.w.showHidden.clicked.connect(lambda *x: self.filtersChanged.emit())

		#----------------------------------------------------------------------
		# Submitted after
		self.w.submittedCheckBox = QtGui.QCheckBox('Submitted After')

		previous_monday = h.days_in_week(offset=0)[0]
		date = self.w.submitted = QtGui.QDateEdit(self)
		date.setMinimumSize(QtCore.QSize(88, 0))
		date.setMaximumSize(QtCore.QSize(88, 16777215))
		date.setDate(QtCore.QDate(previous_monday))
		date.setCalendarPopup(True)
		date.setEnabled(False)
		self.filterWidgets['submitted'] = self.w.submitted

		self.w.submittedCheckBox.clicked.connect(lambda x: self.w.submitted.setEnabled(x))
		self.w.submittedCheckBox.clicked.connect(lambda *x: self.filtersChanged.emit())
		date.dateChanged.connect(lambda *x: self.filtersChanged.emit())
		wrapWidgetInWidget(self, [self.w.submittedCheckBox, self.w.submitted], self.mainLayout)

		#----------------------------------------------------------------------
		# Chrome button
		self.w.webButton = qtw.FlatHoverButt2(self, '',
		                                     icon=qicons.apps.chrome.QIcon,
		                                     clicked=self.launchWebPage,
		                                     objectName='WebButton',
		                                     tip='Load Web Form page')
		wrapWidgetInWidget(self, [QtGui.QLabel(''), self.w.showHidden], self.mainLayout)
		wrapWidgetInWidget(self, [QtGui.QLabel(''), self.w.webButton], self.mainLayout)

##		self.syncButton = qtw.FlatHoverButt2(self, '',
##		                                     icon=qicons.actions.sync.QIcon,
##		                                     clicked=self.syncGoogle,
##		                                     objectName='googButton',
##		                                     tip='Sync with Google (requires a few extra Python modules - talk to Jo if it doesnt work')

		##wrapWidgetInWidget(self, [QtGui.QLabel(''), self.googButton], self.mainLayout)
		##wrapWidgetInWidget(self, [QtGui.QLabel(''), self.syncButton], self.mainLayout)
		qth.createSpacer(self.mainLayout, 1, 1, True)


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
	##	Path().tempfile(suffix='.bat').write(r'%s %s' % (qshot._PYTHON, pyfile)).startfile()

	def buildFilterCombo(self, label, data):
		combo = cb.CheckBoxCombo(self, None)#, completion=True)
		lineEdit = lineEdit2.FunkyLineEdit(combo)
		combo.setLineEdit(lineEdit)

		data = map(Bobby, data)
		combo.addItems(data)
		combo.view().setMinimumWidth(150)
		wrapWidgetInWidget(self, [QtGui.QLabel(label), combo], self.mainLayout)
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