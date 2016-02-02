from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit import ClearableLineEdit
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Config'
	filters_changed = QtCore.Signal(dict)

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn

	def add_items(self):
		lay = self.mainLayout

##		lab = QtGui.QLabel("WorkFiles")
##		lab.setStyleSheet('font-weight:bold')
##		lay.addWidget(lab)

		self.searchLine = ClearableLineEdit()
		self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('')
		self.searchLine.setMaximumWidth(220)
		self.searchLine.textEditedDelayed.connect(self._emitChanged)
		self.searchLine.setEnabled(False)
		#lay.addWidget(self.searchLine)

		#lay.addWidget(QtGui.QLabel('   Show: '))
		self.combo = QtGui.QComboBox(self)
		for code, label in (['latest_workFiles', 'Latest WorkFiles' ],
		                    ['all_workFiles',    'All WorkFiles'    ],
		                    ['all_releases',     'All Releases'     ],
		                    ['latest_releases',  'Latest Releases'  ],
		                    ['public',           'Public'           ]):
			#item = QtGui.QStandardItem(label)
			#item.CODE = code
			self.combo.addItem(label)

		lay.addWidget(self.combo)
		self.combo.currentIndexChanged.connect(lambda *x: self.filters_changed.emit({}))

##		self.radioButtons[1][1].setChecked(True)
##		self.radioButtons[2][1].hide()
##		self.radioButtons[3][1].hide()
##		for name, rb in self.radioButtons:
##			lay.addWidget(rb)
##			rb.clicked.connect(lambda *x: self.filters_changed.emit({}))

	def add_items_first(self):
		pass
	def add_last(self):
		pass

	def getFilters(self):
		return {'loadWhat': self.combo.currentText().lower().replace(' ','_')}

	def _emitChanged(self, *x):
		text = self.searchLine.text()
		columns = self.searchColumnsCombo.currentText().lower()
		if columns == 'all':
			columns = None
		if columns=='project':
			columns = 'projectname'
		filters = {'column': None, 'text': None}
		if text:
			filters = {
			    'column':  columns,
			    'text':     self.searchLine.text()
		}
		self.filters_changed.emit(filters)
