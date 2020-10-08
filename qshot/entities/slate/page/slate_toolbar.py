import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.icons2 as qicons
import qshot.constants as c
from qshot.loggers2 import getLogger
import qshot.qt.widgets as widgets

class ToolBar(shot_toolbar.ToolBar):
	#page_type = 'Slate'

	__debug = getLogger(__file__+'.ToolBar').debug

	def _addToolBarItemsFirst(self):
		widgets.createCommandButton(self.mainLayout, "QSlate",
									lambda x: self.signal_command.emit('show_qtake2__selected_shot',
																		   {'caller': 'slate toolbar'}),
									qicons.film.camera_negative.QIcon,
									flat=False,
									objectName=self.objectName()+'/showQTakeButton')
		super(ToolBar, self)._addToolBarItemsFirst()