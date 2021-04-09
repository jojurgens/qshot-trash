import os, sys

if __name__=='__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw


class SubmitDialog(QtGui.QDialog):
	submitButtonClicked = QtCore.Signal(str, str)

	_exportWhat = 'all'
	_quality = 'dnxhd'

	def __init__(self, parent):
		QtGui.QDialog.__init__(self, parent)

		with qtw.Widget() as widget:
			with qtw.VBoxLayout(objectName='1') as lay1:
				self.setLayout(lay1)
				qtw.Label('Export:')
				self.rb_all = qtw.RadioButton(self, 'All',
											  checked=self._exportWhat=='all')
				self.rb_sel = qtw.RadioButton(self, 'Selected',
											  checked=self._exportWhat=='selected')
				qtw.Label('\nQuality:')
				self.rb_dnxhd = qtw.RadioButton(self, 'DnxHD (large, high quality)',
												checked=self._quality=='dnx')
				self.rb_h264 = qtw.RadioButton(self, 'h264 (normal size/quality)',
											   checked=self._quality=='h264')
				qtw.Label('')

				buttGroup1 = QtGui.QButtonGroup(self)
				buttGroup1.addButton(self.rb_all)
				buttGroup1.addButton(self.rb_sel)

				buttGroup1 = QtGui.QButtonGroup(self)
				buttGroup1.addButton(self.rb_dnxhd)
				buttGroup1.addButton(self.rb_h264)

				self.bbox = QtGui.QDialogButtonBox(QtGui.QDialogButtonBox.Ok
												   |QtGui.QDialogButtonBox.Cancel)
				lay1.addWidget(self.bbox)

		self.bbox.accepted.connect(self.accept)
		self.bbox.rejected.connect(self.reject)

	def values(self, key, value):
		SubmitDialog._exportWhat = 'all' if self.rb_all.isChecked() else 'selected'
		SubmitDialog._quality    = 'dnxhd' if self.rb_dnxhd.isChecked() else 'h264'
		return SubmitDialog._exportWhat, SubmitDialog._quality

	def accept(self):
		values = self.values()
		self.submitButtonClicked.emit(*values)
		self.close()

	def reject(self):
		self.values()
		self.close()

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = SubmitDialog(None)
	widget.show()
	app.exec_()