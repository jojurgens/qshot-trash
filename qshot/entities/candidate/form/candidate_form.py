from __future__ import print_function

from functools import partial
from qshot.qt import QtCore
from qshot.gui.form import entity_form
from . import candidate_form_ui


class Form(entity_form.Form):
	entity_type = 'Candidate'
	uiClass = candidate_form_ui.Ui_Frame

	_comboColumns = ['job_ad',
	                 'category',
	                 'nationality',
	                 'interest',
	                 'position',
	                 'how_find']

	def __init__(self, *args, **kwargs):
		entity_form.Form.__init__(self, *args, **kwargs)
		self.widget.launchWebPage.connect(self.launch_webpage)

	def launch_webpage(self, column):
		url = self.current_entity[column]
		password = self.current_entity['showreel_password']
		if column=='url_showreel':
			if password:
				clipboard = QtGui.QApplication.clipboard()
				clipboard.setText(password)

		if not url:
			QtGui.QMessageBox.information(self.widget, 'Eh...', 'I need a url to do that, you know',
			                              QtGui.QMessageBox.Ok)
			return

		print(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" "%s"' % url)
		os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s' % url)


class FormWidget(entity_form.FormWidget):
	launchWebPage = QtCore.Signal(str)

	def __init__(self, *args, **kwargs):
		entity_form.FormWidget.__init__(self, *args, **kwargs)

		# Qt Designer doesn't set layout properly on , so child widgets may not be
		# bound to the edges of the parent widget correctly. We can't be sure what
		# the name of the top layout is when regenerating the ui file in the
		# future, so should find a better solution to this (maybe look for the
		# layout that has the expected children)

		# edit: First this worked and now it doesn't. Damnit. Have to put a QSpacer
		# at the end, which adds some ugly extra space under the last widget
		self.setLayout(self.gui.verticalLayout_12)
		self.gui.scrollAreaWidgetContents.setLayout(self.gui.verticalLayout_6)

		##self.gui.b_create.clcked.connect(self._connectWidgetsToSave)
		for b in ('url_showreel','url_cv','imdb','selfie'):
			getattr(self.gui, 'b_'+b).clicked.connect(partial(self.launchWebPage.emit, b))


		self.gui.interview_dateEdit.dateChanged.connect(
	        lambda x: self.gui.w_interview.setValue(x, blockSignals=False))
		self.gui.interview_dateEdit.setMaximumWidth(17)
		self.gui.w_interview.setHighlightingEnabled(False)

##		def setDate(date):
##			date = date.toPyDate().strftime(_STRFTIME)
##			self.gui.w_interview.setValue(date)
##			self.emitChanged()

Form._formWidgetClass = FormWidget


if __name__=='__main__':
	entity_form._demo(Form)

