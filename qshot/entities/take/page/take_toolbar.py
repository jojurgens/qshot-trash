from qshot.qt import QtGui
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


##	def _emit_create(self, *x):
##		self.signal_create.emit()