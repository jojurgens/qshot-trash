import qshot
from qshot.entities.shot.page.shot_toolbar import *
q = QtGui
import qshot.entities.cut.page as cut_page
from qshot.qt.widgets.lineEdit import ClearableLineEdit
#import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Cut'

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn


	def add_items_first(self):
		pass

	def add_items(self):
		self.__debug('')
		layout = self.mainLayout#self.layout()
		layout.setContentsMargins(0,0,0,0)

		if 'qshot-dev' in __file__:
			import qshot.gui.misc as misc
			reloadButtn = misc.setup_reload_button(self, __file__)
			layout.addWidget(reloadButtn)
		self.add_spacer(1,1,True)