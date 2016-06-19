from qshot.qt import QtGui, QtCore, Qt

def execute_command(self, args):
	project = self.project()
	sequence = self.sequence()
	shots = self.shots()
	if not sequence:
		QtGui.QMessageBox.warning(self, "No, can't do",
			                      'No sequence selected',
			                      QtGui.QMessageBox.Ok)
