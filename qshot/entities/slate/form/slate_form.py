from qshot.gui.form import entity_form
import slate_form_ui


class Form(entity_form.Form):
	entity_type = 'Slate'
	uiClass = slate_form_ui.Ui_Frame

	_comboColumns = ['animator',
	                 'lighting_camera',
	                 'camera_assistant',
	                 'setup',
	                 'hdri',
	                 'camera',
	                 'lens',
	                 'aperture']

if __name__=='__main__':
	from qshot.qt import QtCore, QtGui, Qt
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()