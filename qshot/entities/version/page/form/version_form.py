from qshot.gui.form import entity_form
import qshot.entities.version.page.version_metadata as versionmeta

from . import version_form_ui
from qshot.qsix import unicode

class Form(entity_form.Form):
	entity_type = 'Version'
	_uiClass = version_form_ui.Ui_Form

class FormWidget(entity_form.FormWidget):
	_titleColumn = 'code'

	def _getValue(self, name, values):
		if name=='_metadata':
			value = versionmeta.dataSetter_versionMetaData(0, 0, 0, values)
			value = value['display']
		elif name=='path':
			value = unicode(values.get('path_proxy', '')
							or values.get('path_fullres', '')
							or values.get('path_movie', ''))
		else:
			value = values.get(name)
		return name, value

Form._formWidgetClass = FormWidget

if __name__=='__main__':
	from qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()