from qshot.qt import QtGui
import qshot.entities.task.page.ui.happy_task_test_ui as ui

class DetailsTab(QtGui.QWidget):

	def __init__(self, parent, *args, **kwargs):
		super(DetailsTab, self).__init__(parent)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(self)
