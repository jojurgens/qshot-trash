import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.entities.version.page.version_cell as version_cell
from qshot.gui.form import entity_form as entity_form
from . import taskgroup_form_ui as ui

class FormWidget(entity_form.FormWidget):
	_titleColumn = 'code'

class Form(entity_form.Form):
	entity_type = 'TaskGroup'
	_formWidgetClass = FormWidget
	_uiClass = ui.Ui_Form



if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()