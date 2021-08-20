from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
from qshot import loggers
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit

class ToolBar(tb3.ToolBar):
	page_type = 'User'
	_log  = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
##		self.label = QtGui.QLabel(self)
##		self.label.setPixmap(qicons.actions.search.QPixmap)
##		self.mainLayout.addWidget(self.label)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.flt_search_text = FunkyLineEdit(self)
		self.flt_search_text.setPlaceholderText('Search...')
		self.flt_search_text.setMaximumSize(QtCore.QSize(150, 16777215))
		self.mainLayout.addWidget(self.flt_search_text)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.flt_active_only = QtGui.QCheckBox(self)
		self.flt_active_only.setChecked(True)
		self.flt_active_only.setText('Active Only')
		self.mainLayout.addWidget(self.flt_active_only)
		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.flt_long_gone = QtGui.QCheckBox(self)
		self.flt_long_gone.setText('Include Long Gone')
		self.flt_long_gone.setDisabled(True)
		self.flt_active_only.clicked[bool].connect(self._updateLongGoneCheckBox)
		self.mainLayout.addWidget(self.flt_long_gone)

		self.flt_assign_tasks = QtGui.QCheckBox(self)
		self.flt_assign_tasks.setText('Task Users')
		self.mainLayout.addWidget(self.flt_assign_tasks)

		butt = QtGui.QPushButton(' Import from Qore ')
		butt.clicked.connect(self._syncUsers)
		self.mainLayout.addWidget(butt)

		##self.location_all = QtGui.QRadioButton('All')
		##self.location_oslo = QtGui.QRadioButton('Oslo')
		##self.location_grini = QtGui.QRadioButton('Grini')
		##self.location_animando = QtGui.QRadioButton('Animando')
		##self.location_all.setChecked(True)
		##l = QtGui.QLabel('    Location:  ')
		##l.setStyleSheet('color: rgb(200,200,200)')
		##self.mainLayout.addWidget(l)
		##self.mainLayout.addWidget(self.location_all)
		##self.mainLayout.addWidget(self.location_oslo)
		##self.mainLayout.addWidget(self.location_grini)
		##self.mainLayout.addWidget(self.location_animando)

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		qth.createSpacer(self.mainLayout, 1, 1, True)

	def _updateLongGoneCheckBox(self, state):
		self.flt_long_gone.setEnabled(not state)

	def _syncUsers(self):
		import qshot.actions.run_script as acrun
		acrun.sync_fm_users()