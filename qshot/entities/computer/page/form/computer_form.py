"""
Create a form design in Qt Designer, where each form widgets is prefixed with
`w_`. Qshot automatically populates the form with values for all widget it can
find that match a key in the data being passed.

To save the form, call Form.get_values(), which collects all input data in any
`w_*` widgets. Then do your own magic with the collected data.
"""
from qshot.qt import QtGui
from qshot.api.cache import GigaCache
from qshot.gui.form import entity_form
import computer_form_ui

class Form(entity_form.Form):
	entity_type = 'Computer'
	uiClass = computer_form_ui.Ui_Form

	_comboColumns = ['location']

	def populateWidgets(self):
		for k in self._comboColumns:
			self.formValues[k] = GigaCache.get_columnvalues(self.entity_type, k)

		# Populate combos with values for corresponding columns in database
		self.widget.fillCombos(self.formValues)

		if hasattr(self.widget.gui, 'w_tagstr'):
			# TagWidget completer is populated separately. Note that this can also be
			# done lazily, so that we only fetch the --
			#det ers to show in the completer
			# once the user enters the tag editor
			self.formValues['tagstr'] = GigaCache.get_columnvalues(self.entity_type, 'tagstr')
			completer = QtGui.QCompleter(self.formValues['tagstr'], self.widget.gui.w_tagstr)
			self.widget.gui.w_tagstr.setCompleter(completer)
			#self._setupCompleters()


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()