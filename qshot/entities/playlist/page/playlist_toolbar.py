from qshot.qt import Qg, Qc
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.entities.shot.page.shot_toolbar as shot_toolbar

class QuickAddWidget(ClearableLineEdit):
	pass

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'Playlist'