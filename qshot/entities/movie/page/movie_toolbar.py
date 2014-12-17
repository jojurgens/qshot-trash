from qshot.entities.shot.page.shot_toolbar import *
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Movie'

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn


	def add_items_first(self):
		pass

	def add_items(self):
		pass
##		label = QtGui.QLabel('Beta')
##		label.setStyleSheet('color:red;font-size:18px')
##		self.mainLayout.addWidget(label)