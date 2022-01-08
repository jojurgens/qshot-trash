import os, sys

if __name__=='__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp

import qshot
import qshot.icons2 as qicons
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qtwidgets2 as qtw
import qshot.apps.footage.scan_footage as scan_footage
import qshot.apps.export_versions_to_mov.submit_rv_session as submit_rv_session


class _OutputSettingsWidget(scan_footage._OutputSettingsWidget):
	"""Used by Deadline Rv session exporter - this will become the new
	version of this widget, but we dont wanna break stuff in the meantime
	"""
	def __init__(self, *args, **kwargs):
		scan_footage._OutputSettingsWidget.__init__(self, *args, **kwargs)
		self.outputEditorial.hide()
		self.outputDailies.setChecked(True)
		self._onChecked()
		self.customPath.selectionChanged.connect(
			lambda x: self.outputCustom.setChecked(True))


class SubmitDialog(QtGui.QDialog):
	submitSessionDialogAccepted = QtCore.Signal(dict)
	_exportWhat = 'all'
	_exportHow = 'single'
	_quality = 'h264'
	_runWhere = 'deadline'

	def __init__(self, parent, page):
		QtGui.QDialog.__init__(self, parent)
		self._page = page
		self.setWindowTitle('Mov Export Thingy')
		self.setWindowIcon(qicons.launcher.QuickTime.QIcon)

		with qtw.Widget() as widget:
			with qtw.VBoxLayout(objectName='1') as lay1:
				self.setLayout(lay1)
				qtw.Label('Export:')
				self.rb_all = qtw.RadioButton(self, 'All',
											  checked=self._exportWhat=='all')
				self.rb_sel = qtw.RadioButton(self, 'Selected',
											  checked=self._exportWhat=='selected')
				buttGroup1 = QtGui.QButtonGroup(self)
				buttGroup1.addButton(self.rb_all)
				buttGroup1.addButton(self.rb_sel)

				qtw.Label('Export as:')
				self.rb_single = qtw.RadioButton(self, 'Single Movie',
												 checked=self._exportHow=='single')
				self.rb_individual = qtw.RadioButton(self, 'Individual Movies',
													 checked=self._exportHow=='individual')
				buttGroup2 = QtGui.QButtonGroup(self)
				buttGroup2.addButton(self.rb_single)
				buttGroup2.addButton(self.rb_individual)

				qtw.Label('\nQuality:')
				self.rb_dnxhd = qtw.RadioButton(self, 'DnxHD (large, high quality)',
												checked=self._quality=='dnxhd')
				self.rb_h264 = qtw.RadioButton(self, 'h264 (normal size/quality)',
											   checked=self._quality=='h264')
				qtw.Label('')

				buttGroup3 = QtGui.QButtonGroup(self)
				buttGroup3.addButton(self.rb_dnxhd)
				buttGroup3.addButton(self.rb_h264)

				qtw.Label('\nRun as:')
				#with qtw.HBoxLayout():
				self.rb_local = qtw.RadioButton(self, 'Local Process',
												clicked=self._setRunWhereOption,
												checked=self._runWhere=='local')
				##msg = '\n'.join([
				##	'Warning: Some functionality does',
				##	' not work when running locally -',
				##	' such as encoding DnxHD and EXR color spaces'])
				self.rb_deadline = qtw.RadioButton(self, 'Deadline Job',
												   clicked=self._setRunWhereOption,
												   checked=self._runWhere=='deadline')
				##self.localRunWarning = qtw.Label(self, msg, styleSheet='color:lightgrey')
				##self.localRunWarning.hide()

				buttGroup3 = QtGui.QButtonGroup(self)
				buttGroup3.addButton(self.rb_local)
				buttGroup3.addButton(self.rb_deadline)

				self.outWidget = _OutputSettingsWidget(self, self._page.project,
													   showFilename=True)
				lay1.addWidget(self.outWidget)

				self.bbox = QtGui.QDialogButtonBox(QtGui.QDialogButtonBox.Ok
												   |QtGui.QDialogButtonBox.Cancel)
				lay1.addWidget(self.bbox)

		self.bbox.accepted.connect(self.accept)
		self.bbox.rejected.connect(self.reject)
		self.outWidget.fileNameEdit.setFocus()
		self.rb_single.clicked.connect(self.refresh)
		self.rb_individual.clicked.connect(self.refresh)
		self.refresh()

	def refresh(self):
		values = self.values()
		if values['how']=='individual':
			self.rb_deadline.setChecked(True)

		self.outWidget.fileNameEdit.setDisabled(values['how']=='individual')
		self.outWidget.fileNameLabel.setDisabled(values['how']=='individual')
		self.rb_local.setEnabled(values['how']=='individual')

	def _setRunWhereOption(self):
		if self.rb_local.isChecked():
			self.rb_h264.setChecked(True)
			self.rb_dnxhd.setDisabled(True)
			##self.localRunWarning.show()
		else:
			self.rb_dnxhd.setEnabled(True)
			##self.localRunWarning.hide()

	def values(self, validate=False):
		SubmitDialog._exportWhat = 'all' if self.rb_all.isChecked() else 'selected'
		SubmitDialog._quality    = 'dnxhd' if self.rb_dnxhd.isChecked() else 'h264'
		SubmitDialog._runWhere  = 'local' if self.rb_local.isChecked() else 'deadline'
		SubmitDialog._exportHow  = 'single' if self.rb_single.isChecked() else 'individual'

		values = {
			'what': SubmitDialog._exportWhat,
			'how': SubmitDialog._exportHow,
			'codec': SubmitDialog._quality,
			'run_where': SubmitDialog._runWhere,
			'outputdir': self.outWidget.path(),
			'filename': self.outWidget.fileName()
		}

		if validate:
			values['valid'] = True
			filename = self.outWidget.fileName()
			if not values['filename'] and values['how']=='single':
				QtGui.QMessageBox.warning(self, 'Warning', 'Please enter file name')
				values['valid'] = False
			else:
				outpath = os.path.normpath(values['outputdir']+'/'+values['filename']+'.mov')
				if os.path.exists(outpath):
					reply = QtGui.QMessageBox.question(self, 'File exists',
								  ('A file with this name already exists. Do you want to overwrite it?'),
								  QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)
					if reply==QtGui.QMessageBox.No:
						values['valid'] = False
		return values

	def accept(self):
		values = self.values(validate=True)
		if values.pop('valid'):
			self.submitSessionDialogAccepted.emit(values)
			# self.close() optional?

	def reject(self):
		self.values() # call this so that gui settings are stored (hack)
		QtGui.QDialog.reject(self)

if __name__=='__main__':
	class dadadada:
		project = {'path_root': 'C:/myMovie'}
	app = QtGui.QApplication([])
	from qshot.qt.style import applyStyle
	applyStyle()
	widget = SubmitDialog(None, dadadada)
	widget.show()
	app.exec_()