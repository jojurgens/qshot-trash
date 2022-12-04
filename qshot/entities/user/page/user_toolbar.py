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

		spacerItem1 = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding,

										QtGui.QSizePolicy.Minimum)
		qth.createSpacer(self.mainLayout, 1, 1, True)

	def _updateLongGoneCheckBox(self, state):
		self.flt_long_gone.setEnabled(not state)

	def _syncUsers(self):
		import qshot.actions.run_script as acrun
		acrun.sync_fm_users()