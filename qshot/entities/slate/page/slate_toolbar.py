from qshot.entities.shot.page.shot_toolbar import *
import qshot.constants as c
_LOGNAME = getLogName(__file__)

class ToolBar(ToolBar):
	page_type = 'Scene'

	__debug = getLogger(_LOGNAME+'.ToolBar').debug


	def _addAngelsVlcButton(self): # kardemomme temphack
		b = widgets.createCommandButton(self.mainLayout, "QTake 2 beta",
		                                lambda x: self.signal_command.emit('show_qtake2__selected_shot',
																		   {'caller': 'slate toolbar'}),
		                                qicons.film.camera_negative.QIcon,
										flat=False,
		                                objectName=self.objectName()+'/showQTakeButton')