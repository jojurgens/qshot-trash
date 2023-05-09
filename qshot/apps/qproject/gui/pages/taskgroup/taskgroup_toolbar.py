from __future__ import print_function

import os
import qshot
import qshot.qt.qtwidgets as qtw
from qshot import icons2 as qicons
from qshot import loggers2 as loggers
from qshot.gui import toolbar3
import qshot.qt.style as qtstyle

class ToolBar(toolbar3.ToolBar):
	##page_type = 'whatevva'
	##_sync_script = qshot._PYTHON + ' %s/apps/qproject/qore_sync/main.py -sleep 5' % qshot.ROOT
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		qtw.PushButton(
			self, '  Create Activities Beta ',
			styleSheet = qtstyle.STYLESHEET.BUTTON_CSS['blue'],
			clicked = self.doDingDongDang,
			icon = qicons.icons.bug.QIcon,
			parentLayout = self.mainLayout
		)

		l = qtw.Label("  This panel is still in beta. Saving is disabled, unless your name is Arnfinn")
		self.mainLayout.addWidget(l)

	def doDingDongDang(self):
		from qshot.apps.qclock.gui.create_activity_panel.create_activity_panel import make_dialog
		dialog = make_dialog(self, None)
		dialog.show()
		self.dingDong = dialog
	##def sync(self):
	##	cmd = self._sync_script
	##	print(cmd)
	##	os.system('start '+cmd)

