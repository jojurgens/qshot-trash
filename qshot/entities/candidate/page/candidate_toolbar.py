from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
from qshot.loggers import register_logger, get_logname
from qshot.gui.widgets.searchField import SearchField
import qshot.qt.qtwidgets as qtw

_LOGNAME = get_logname(__file__)

class ToolBar(tb3.ToolBar):
	page_type = 'Candidate'
	__debug  = register_logger(_LOGNAME+'.ToolBar').debug

	def add_items(self):
		self.label = qtw.Label(self, value='Candidates:  ',
		                       objectname='candidatesLabel',
		                       styleSheet='font-size:20;font-weight:bold',
		                       parentLayout=self.mainLayout)

		self.flt_search_text = SearchField(self)
		self.flt_search_text.setDelay(0.1)
		self.flt_search_text.setPlaceholderText('Search...')
		self.flt_search_text.setMaximumSize(QtCore.QSize(150, 16777215))
		self.mainLayout.addWidget(self.flt_search_text)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

##		self.flt_active_only = QtGui.QCheckBox(self)
##		self.flt_active_only.setChecked(True)
##		self.flt_active_only.setText('Hire NOW!')
##		self.mainLayout.addWidget(self.flt_active_only)
##		self.mainLayout.addWidget(QtGui.QLabel('  '))
##
##		self.flt_long_gone = QtGui.QCheckBox(self)
##		self.flt_long_gone.setText('Total Crap')
##		self.mainLayout.addWidget(self.flt_long_gone)
##
##		self.flt_assign_tasks = QtGui.QCheckBox(self)
##		self.flt_assign_tasks.setText('Offer to Animando')
##		self.flt_active_only.hide()
##		self.flt_long_gone.hide()
##		self.flt_assign_tasks.hide()
##		self.mainLayout.addWidget(self.flt_assign_tasks)

		self.location_all = QtGui.QRadioButton('Knitting')
		self.location_all = QtGui.QRadioButton('Juggling')
		self.location_oslo = QtGui.QRadioButton('Yodeling')
		self.location_grini = QtGui.QRadioButton('Anthropology')
		self.location_animando = QtGui.QRadioButton('Violence')
		self.location_all.setChecked(True)
		l = QtGui.QLabel('    Skills :  ')
		l.setStyleSheet('color: rgb(200,200,200)')
		self.mainLayout.addWidget(l)
		self.mainLayout.addWidget(self.location_all)
		self.mainLayout.addWidget(self.location_oslo)
		self.mainLayout.addWidget(self.location_grini)
		self.mainLayout.addWidget(self.location_animando)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		qth.createSpacer(self.mainLayout, 1, 1, True)