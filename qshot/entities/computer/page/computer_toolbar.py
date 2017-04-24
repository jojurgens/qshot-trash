import qshot
from qshot.qt import QtCore, QtGui, Qt
from qshot.entities.shot.page.shot_toolbar import *
import qshot.entities.cut.page as cut_page
from qshot.qt.widgets.lineEdit import ClearableLineEdit
#import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.lib.debug as debug

if qshot.QGRID1:
	import qshot.qgrid.menus as qgrid_menus
	import qshot.qgrid.toolbar as qgrid_toolbar
else:
	import qshot.qgrid2.menus as qgrid_menus
	import qshot.qgrid2.toolbar as qgrid_toolbar

_LOGNAME = get_logname(__file__)
qb_hostState_str = {
            0 : 'none',
            1 : 'active',
            2 : 'panic',
            257 : 'down',
    }

class ToolBar(ToolBar):
	page_type = 'C'

	__debug = register_logger(_LOGNAME+'.ToolBar').debug


	def add_items_first(self):
		pass

	def add_items(self):
		self.__debug('')
		layout = self.mainLayout#self.layout()
		layout.setContentsMargins(0,0,0,0)

		self._syncButton = QtGui.QPushButton("Sync SpiceWorks", self)
		self._syncButton.clicked.connect(self._sync)
		layout.addWidget(self._syncButton)

		self._qubeOnly = QtGui.QCheckBox("Qube Machines Only", self)
		self._qubeOnly.clicked.connect(self.signal_reload_grid)
		layout.addWidget(self._qubeOnly)

		if 'qshot-dev' in __file__:
			debug.build_reload_button(self, layout)
			debug.build_wing_button(self, layout)

		if not qshot.QGRID1:
			qgrid_toolbar._advancedGroupingButtons(self)

		self.add_spacer(1,1,True)

	def _sync(self):
		QtGui.QMessageBox.information(self, 'Boom Dah Boom',
		                              'This gonna take about a minute',
		                              QtGui.QMessageBox.Ok)
		import qshot.programs.spiceworks.spiceworks_read     as spiceworks_read
		import qshot.programs.spiceworks.spiceworks_to_qshot as spiceworks_to_qshot
		spiceworks_read.main()
		spiceworks_to_qshot.main()
		self.page.reloadGrid()
		print 'Spiceworks sync done'