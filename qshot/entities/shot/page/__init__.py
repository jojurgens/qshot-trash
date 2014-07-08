from qshot.qt import QtCore, QtGui, Qt

def get_values(self):
	comparision = self.gui.combo_comparison.currentText()
	match_how = 'all'
	if self.gui.rb_match_any.isChecked():
		match_how = 'any'

	entries = []
	for name, widget in self.gui.__dict__.items():
		name = name.replace('f_','')
		if isinstance(widget, QtGui.QCheckBox) and widget.isChecked():
			entries.append(([name, comparision, True]))

	if self.gui.f_sm_vfx.text():
		entries.append((['sm_vfx', 'contains', self.gui.f_sm_vfx.text()]))

	if self.gui.f_sm_mattepaint.getValue():
		entries.append(self.gui.f_sm_mattepaint.getCondition())

	conditions = {
        'operator': match_how,
        'conditions': entries
    }
	print conditions
	return conditions