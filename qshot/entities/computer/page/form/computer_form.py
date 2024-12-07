"""
Create a form design in Qt Designer, where each form widgets is prefixed with
`w_`. Qshot automatically populates the form with values for all widget it can
find that match a key in the data being passed.

To save the form, call Form.get_values(), which collects all input data in any
`w_*` widgets. Then do your own magic with the collected data.
"""

from qshot.gui.form import entity_form
from . import computer_form_ui

class Form(entity_form.Form):
	entity_type = 'Computer'
	_uiClass = computer_form_ui.Ui_Form

	_comboColumns = ['location']


if __name__=='__main__':
	entity_form._demo(Form)