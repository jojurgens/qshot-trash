from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
from qshot.loggers import register_logger, get_logname
from qshot.gui.widgets.searchField import SearchField
import qshot.qt.widgets.checkBoxCombo2015 as cb
import qshot.qt.qtwidgets as qtw
from qshot.gui.pages.filterwidgets import Bobby

_LOGNAME = get_logname(__file__)

class ToolBar(tb3.ToolBar):
	page_type = 'Candidate'
	__debug  = register_logger(_LOGNAME+'.ToolBar').debug
	filtersChanged = QtCore.Signal()

	def add_items(self):
		self.label = qtw.Label(self, value='Candidates:  ',
		                       objectname='candidatesLabel',
		                       styleSheet='font-size:20;font-weight:bold',
		                       parentLayout=self.mainLayout)

		searchField = SearchField(self)
		searchField.setDelay(0.3)
		searchField.setPlaceholderText('Search...')
		searchField.setMaximumSize(QtCore.QSize(150, 16777215))
		self.mainLayout.addWidget(searchField)
		self.mainLayout.addWidget(QtGui.QLabel('  '))


		import qshot.entities.candidate.candidate_controller as control
		tags = []
		for entries in control.fetch_tags().values():
			tags.extend(entries)
		tags = sorted(set(tags), key=lambda x: x.lower())

		tagCombo = self.buildFilterCombo("  Tags: ", tags)

		categories = control.fetch_columndata('category')
		self.buildFilterCombo("  Category: ", categories)

		categories = control.fetch_columndata('comment')
		categoryCombo = self.buildFilterCombo("  Comment: ", categories)

		categories = control.fetch_columndata('position')
		positionCombo = self.buildFilterCombo("  Position: ", categories)

		qth.createSpacer(self.mainLayout, 1, 1, True)

		searchField.textEditedUndelayed.connect(lambda *x: self.filtersChanged.emit())
		self.filterWidgets = {'tags': tagCombo,
		                      'category': categoryCombo,
		                      'position': positionCombo,
		                      'search': searchField}
		#    lambda x: self.load(caller='toolBar.flt_search_text'))
		#self.toolBar.flt_search_text.textEditedUndelayed.connect(
		#    lambda x: self.load(caller='toolBar.flt_search_text'))
		for combo in (tagCombo, categoryCombo, positionCombo):
			combo.checkStateChanged.connect(lambda *x: self.filtersChanged.emit())
			combo.finishedEditing.connect(lambda *x: self.filtersChanged.emit())


	def buildFilterCombo(self, label, data):
		combo = cb.CheckBoxCombo(self, None)#, completion=True)
		lineEdit = cb.MyMagicLineEdit(combo)
		combo.setLineEdit(lineEdit)

		data = map(Bobby, data)
		combo.addItems(data)
		combo.view().setMinimumWidth(150)

		self.mainLayout.addWidget(QtGui.QLabel(label))
		self.mainLayout.addWidget(combo)
		return combo

	def getFilters(self):
		import qshot.entities.candidate.form.candidate_form_scratch as scratch
		reload(scratch)
		return scratch.getFilters(self)