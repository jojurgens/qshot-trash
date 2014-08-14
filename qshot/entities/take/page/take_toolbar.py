from qshot.qt import QtGui
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.entities.shot.page.shot_toolbar as shot_toolbar

class QuickAddWidget(ClearableLineEdit):
	pass

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'Take'

	def add_items(self):
		super(ToolBar, self).add_items()
		self.quick_add_take_lineEdit = QuickAddWidget(self)
		self.quick_add_take_lineEdit.setPlaceholderText('Quick Add...')
		self.quick_add_take_lineEdit.pressedEnter.connect(lambda txt: self.quick_add_take(txt))
		self.mainLayout.addWidget(self.quick_add_take_lineEdit)


	def quick_add_take(self, text):
		self.signal_command.emit('quick_create_take', {'text': text})
		qth.setValue(self.quick_add_take_lineEdit, '', True)

##	def _emit_create(self, *x):
##		self.signal_create.emit()