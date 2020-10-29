import qshot
from qshot.qt import QtGui, QtCore
import qshot.qt.qthelpers as qth
import qshot.qt.widgets as widgets
import qshot.icons2 as qicons2
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
from qshot.qt.widgets.misc import createCommandButton

class QuickAddWidget(ClearableLineEdit):
	pass

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'Take'

	def _addToolBarItemsFirst(self):
		import qshot.gui.widgets as widgets
		import qshot.icons2 as qicons
		if self.config_page['projectname']==qshot.KARDEMOMMEBY:
			createCommandButton(self.mainLayout, 'QTake',
							lambda x: self.signal_command.emit('show_qtake2__selected_shot',
																{'caller': 'take toolbar'}),
							qicons.film.camera_negative.QIcon,
							flat=False,
							enabled=False,
							objectName=self.objectName()+'/showQTakeButton')

		self._add_open_dir_button()