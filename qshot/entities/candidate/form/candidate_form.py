
from qshot.qt import QtCore, QtGui
from qshot.entities.candidate.form import candidate_form_ui

class Form(QtGui.QScrollArea):
	def __init__(self, parent):
		super(Form, self).__init__(parent)
		self.gui = candidate_form_ui.Ui_ScrollArea()
		self.gui.setupUi(self)

	def load(self, entities):
		pass
