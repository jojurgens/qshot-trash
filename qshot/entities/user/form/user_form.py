from qshot.gui.form import entity_form
from . import user_form_ui


class Form(entity_form.Form):
	entity_type = 'User'
	_uiClass = user_form_ui.Ui_Form

	_comboColumns = ['location']

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()