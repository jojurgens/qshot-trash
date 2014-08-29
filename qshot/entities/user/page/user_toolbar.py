from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
from qshot.loggers import register_logger, get_logname
from qshot.gui.widgetss.searchField import SearchField
_LOGNAME = get_logname(__file__)

class ToolBar(tb3.ToolBar):
	page_type = 'User'
	__debug  = register_logger(_LOGNAME+'.ToolBar').debug

	def add_items(self):
		self._add_create_button(True)

		self.label = QtGui.QLabel(self)
		self.label.setToolTip('debug:23212')
		self.label.setPixmap(QtGui.QPixmap(str("S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/actions/search.png")))
		self.mainLayout.addWidget(self.label)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.flt_search_text = SearchField(self)
		self.flt_search_text.setDelay(0.1)
		self.flt_search_text.setPlaceholderText('Search...')
		self.flt_search_text.setMinimumSize(QtCore.QSize(200, 0))
		self.flt_search_text.setMaximumSize(QtCore.QSize(200, 16777215))
		self.mainLayout.addWidget(self.flt_search_text)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.flt_active_only = QtGui.QCheckBox(self)
		self.flt_active_only.setChecked(True)
		self.flt_active_only.setText('Active Only')
		self.mainLayout.addWidget(self.flt_active_only)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.flt_long_gone = QtGui.QCheckBox(self)
		self.flt_long_gone.setText('Include Long Gone')
		self.mainLayout.addWidget(self.flt_long_gone)

		self.location_all = QtGui.QRadioButton('All')
		self.location_oslo = QtGui.QRadioButton('Oslo')
		self.location_grini = QtGui.QRadioButton('Grini')
		self.location_all.setChecked(True)
		l = QtGui.QLabel('    Location:  ')
		l.setStyleSheet('color: rgb(200,200,200)')
		self.mainLayout.addWidget(l)
		self.mainLayout.addWidget(self.location_all)
		self.mainLayout.addWidget(self.location_oslo)
		self.mainLayout.addWidget(self.location_grini)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		qth.createSpacer(self.mainLayout, 1, 1, True)